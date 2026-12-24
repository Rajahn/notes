"""Prototype of a three-owner program. Synthetic vocabulary only.
  policy   (people)  : clauses, facts, mechanisms, registered sources and their families, which inputs are priors
  reading  (agent)   : effects, features, how each fact is read (integer score per source), what to ask next
  ledger   (service) : release state per mechanism, bound to a content hash
Compiles to the existing v5-author/1 dialect."""
import hashlib, json, re

REF = re.compile(r'\b(inputs|params|effects|features|decisions|facts|readings|mechanisms|plan)\.([A-Za-z_]\w*)')
STATES = ['shadow', 'assist', 'auto']
READING_KEYS = {'effects', 'features', 'params', 'readings', 'plan', 'late'}

class Rejected(ValueError): pass

def refs(x):
    out = set()
    if isinstance(x, str):
        if x.startswith('='): out |= set(REF.findall(x))
    elif isinstance(x, dict):
        for v in x.values(): out |= refs(v)
    elif isinstance(x, list):
        for v in x: out |= refs(v)
    return out

def canon(x): return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'))

def base_of(effect):
    r = effect.get('binding', {}).get('request', {})
    b = r.get('body') if isinstance(r.get('body'), dict) else {}
    return f"{r.get('url')}|{b.get('model', '')}"

def origins(policy, reading, bad):
    """Families every name depends on; 'prior' is contagious. The agent never declares a family itself."""
    fam = {}
    for n, d in policy['inputs'].items(): fam['inputs', n] = {'prior'} if d.get('flow') == 'prior' else {d['family']}
    for n in reading.get('params', {}): fam['params', n] = set()
    own = {}
    for n, d in reading.get('effects', {}).items():
        f = policy.get('bases', {}).get(base_of(d))
        if f is None: bad.append(f'effects.{n}: source is not registered')
        own['effects', n] = {f or 'unregistered'}
    items = [(s, n, d) for s in ('effects', 'features') for n, d in reading.get(s, {}).items()]
    for s, n, d in items: fam[s, n] = set(own.get((s, n), set()))
    for _ in range(len(items) + 1):
        for s, n, d in items:
            for r in refs(d): fam[s, n] |= fam.get(r, set())
    return fam

def check(policy, reading):
    bad = []
    for k in sorted(set(reading) - READING_KEYS): bad.append(f'{k}: only people may change this section')
    fam = origins(policy, reading, bad)
    for kind in ('facts', 'mechanisms'):
        for n, d in policy[kind].items():
            if d.get('clause') not in policy['clauses']: bad.append(f'{kind}.{n}: no written clause')
    for n, m in policy['mechanisms'].items():
        if not m['all']: bad.append(f'mechanisms.{n}: no required fact')
        for f in m['all'] + m.get('none', []):
            if f not in policy['facts']: bad.append(f'mechanisms.{n}: {f} is not a fact')
    for n, r in reading.get('readings', {}).items():
        if n not in policy['facts']: bad.append(f'readings.{n}: people have not defined this fact'); continue
        for k in sorted(set(r) - {'accept', 'reject', 'for', 'against'}): bad.append(f'readings.{n}.{k}: not a reading setting')
        for side in ('for', 'against'):
            seen = {}
            for i, s in enumerate(r.get(side, [])):
                at, src = f'readings.{n}.{side}[{i}]', set()
                for sec, x in sorted(refs(s['reads'])):
                    if sec in ('plan', 'mechanisms', 'decisions', 'facts', 'readings'): bad.append(f'{at}: must not read {sec}.{x}')
                    src |= fam.get((sec, x), set())
                if 'prior' in src: bad.append(f'{at}: a prior reaches the verdict')
                if not src: bad.append(f'{at}: rests on no source at all')
                if len(src - {'prior'}) > 1: bad.append(f'{at}: mixes {sorted(src)} into one vote')
                sc = s['score']
                if len(sc) != len(s['reads']) + 1 or sc[0] != 0 or sc != sorted(sc): bad.append(f'{at}: score must be 0 first and never decrease')
                f = next(iter(src - {'prior'}), '?')
                if f in seen: bad.append(f'{at}: family {f} votes twice')
                seen[f] = max(sc)
                if side == 'for' and max(sc) >= r['accept'] and not policy['facts'][n].get('single_source'):
                    bad.append(f'{at}: {f} alone can establish the fact')
    if bad: raise Rejected('; '.join(dict.fromkeys(bad)))
    return fam

def cone(policy, reading, mech):
    """Hash of everything one mechanism's verdict depends on."""
    m = policy['mechanisms'][mech]; seen = {}
    todo = []
    for f in m['all'] + m.get('none', []):
        r = reading['readings'].get(f); seen[f'fact.{f}'] = [policy['facts'][f], r]; todo += list(refs(r))
    while todo:
        s, n = todo.pop()
        if f'{s}.{n}' in seen: continue
        d = policy['inputs'][n] if s == 'inputs' else reading[s][n]
        seen[f'{s}.{n}'] = d; todo += list(refs(d))
    return hashlib.sha256(canon([m, seen]).encode()).hexdigest()

def release_of(policy, reading, mech, ledger):
    c = (ledger or {}).get(mech)
    return c['state'] if c and c['hash'] == cone(policy, reading, mech) else 'shadow'

def joined(op, items): return items[0] if len(items) == 1 else '(' + f' {op} '.join(items) + ')'

def stage(policy, reading, ledger, out, soft):
    """Costly observers wait until the cheap ones leave a mechanism that uses them undecided.
    The same lo/hi bounds are taken with the late readings missing, so a decision reached early cannot change."""
    E = out['effects'] = dict(out['effects']); late = set(reading['late'])
    def deep(x, seen=()):
        r = {n for s, n in refs(x) if s == 'effects'}
        for n in r - set(seen): r |= deep(reading['effects'][n], (*seen, n))
        return r
    def side(fact, name, sources):
        total = {'lo': [], 'hi': []}
        for i, s in enumerate(sources):
            for bound, missing in (('lo', False), ('hi', True)):
                key = f'early_{fact}_{name}{i}_{bound}'
                E[key + '_n'] = {'$count': [{'x': missing if deep(r) & late else soft(r, missing)} for r in s['reads']], 'as': 'r', 'where': '=r.x'}
                steps = [(k, v) for k, v in enumerate(s['score']) if k and v > s['score'][k-1]]
                E[key] = {'$first': [{'when': f'=effects.{key}_n >= {k}', 'then': v} for k, v in reversed(steps)], 'otherwise': 0} if steps else 0
                total[bound].append(f'effects.{key}')
        return {b: ' + '.join(v) if v else '0' for b, v in total.items()}
    for n in policy['facts']:
        r = reading['readings'].get(n)
        if r is None: E[f'early_{n}'] = {'$expr': {'$unknown': 'no_reading', 'type': 'Bool'}, 'type': 'Bool'}; continue
        yes, no, a, z = side(n, 'for', r['for']), side(n, 'against', r.get('against', [])), r['accept'], r['reject']
        E[f'early_{n}'] = {'$expr': {'$first': [{'when': f"={yes['lo']} >= {a} and {no['hi']} < {z}", 'then': True}, {'when': f"={no['lo']} >= {z} and {yes['hi']} < {a}", 'then': False}],
                           'otherwise': {'$unknown': 'undecided', 'type': 'Bool'}}, 'type': 'Bool'}
    users = {e: [] for e in late}; done = []
    for n, m in policy['mechanisms'].items():
        E[f'early_mech_{n}'] = '=' + joined('and', [f'effects.early_{x}' for x in m['all']] + [f'not effects.early_{x}' for x in m.get('none', [])])
        E[f'fires_{n}'] = {'$default': f'=effects.early_mech_{n}', 'if_unknown': False, 'if_absent': False}
        E[f'fails_{n}'] = {'$default': f'=not effects.early_mech_{n}', 'if_unknown': False, 'if_absent': False}
        E[f'open_{n}'] = f'=not effects.fires_{n} and not effects.fails_{n}'
        if release_of(policy, reading, n, ledger) == 'auto': done.append(f'not effects.fires_{n}')
        for f in m['all'] + m.get('none', []):
            for e in deep(reading['readings'].get(f, {})) & late: users[e] += [f'effects.open_{n}'] if f'effects.open_{n}' not in users[e] else []
    for e, ms in users.items():
        if not ms: continue
        E[f'go_{e}'] = {'$if': '=' + joined('and', done + [joined('or', ms)]), 'then': 'go', 'else': {'$unknown': 'not_needed', 'type': 'Text'}}
        x = json.loads(json.dumps(E[e])); x['binding']['request']['body']['stage'] = {'$expr': f'=effects.go_{e}'}; E[e] = x

def compile_v6(policy, reading, ledger, error_as_unknown=False):
    check(policy, reading)
    out = {'authoring': 'v5-author/1', 'dsl': '5', 'id': policy['id'],
           'inputs': {n: d['type'] for n, d in policy['inputs'].items()},
           'params': reading.get('params', {}), 'effects': reading.get('effects', {}),
           'features': dict(reading.get('features', {})), 'decisions': {},
           'types': {'Verdict': {'Enum': ['M', 'N', 'U']}}, 'outputs': {}}
    F = out['features']
    def soft(x, missing):
        if error_as_unknown: x = {'$default': x, 'if_error': missing}
        return {'$default': x, 'if_absent': missing, 'if_unknown': missing}
    def side(fact, name, sources):
        """lo counts a missing reading as no, hi as yes; scores never decrease, so lo and hi bound the truth."""
        total = {'lo': [], 'hi': []}
        for i, s in enumerate(sources):
            for bound, missing in (('lo', False), ('hi', True)):
                yes = f'{fact}_{name}{i}_{bound}'
                F[yes + '_n'] = {'$count': [{'x': soft(r, missing)} for r in s['reads']], 'as': 'r', 'where': '=r.x'}
                steps = [(k, v) for k, v in enumerate(s['score']) if k and v > s['score'][k-1]]
                F[yes] = {'$first': [{'when': f'=features.{yes}_n >= {k}', 'then': v} for k, v in reversed(steps)], 'otherwise': 0} if steps else 0
                total[bound].append(f'features.{yes}')
        return {b: ' + '.join(v) if v else '0' for b, v in total.items()}
    for n in policy['facts']:
        r = reading['readings'].get(n)
        if r is None:
            F[f'fact_{n}'] = {'$expr': {'$unknown': f'no_reading:{n}', 'type': 'Bool'}, 'type': 'Bool'}; continue
        yes, no = side(n, 'for', r['for']), side(n, 'against', r.get('against', []))
        a, z = r['accept'], r['reject']
        F[f'fact_{n}'] = {'$expr': {'$first': [
            {'when': f"={yes['lo']} >= {a} and {no['hi']} < {z}", 'then': True},
            {'when': f"={no['lo']} >= {z} and {yes['hi']} < {a}", 'then': False}],
            'otherwise': {'$unknown': f'undecided:{n}', 'type': 'Bool'}}, 'type': 'Bool'}
    states = {}
    if reading.get('late'): stage(policy, reading, ledger, out, soft)
    for n, m in policy['mechanisms'].items():
        F[f'mech_{n}'] = '=' + joined('and', [f'features.fact_{x}' for x in m['all']] + [f'not features.fact_{x}' for x in m.get('none', [])])
        states[n] = release_of(policy, reading, n, ledger)
    every = joined('or', [f'features.mech_{n}' for n in states])
    auto = [f'features.mech_{n}' for n, s in states.items() if s == 'auto']
    rows = ([{'when': '=' + joined('or', auto), 'then': 'M'}] if auto else []) + [{'when': f'=not {every}', 'then': 'N'}]
    D = out['decisions']
    D['verdict'] = {'$expr': {'$default': {'$first': rows, 'otherwise': 'U'}, 'if_unknown': 'U'}, 'type': 'Verdict'}
    trial = [{'when': {'$default': f'=features.mech_{n}', 'if_unknown': False, 'if_absent': False}, 'then': n} for n, s in states.items() if s != 'auto']
    D['candidate'] = {'$first': trial, 'otherwise': 'none'} if trial else 'none'
    acts = reading.get('plan', {})
    for a, p in acts.items():
        ready = []
        for n, m in policy['mechanisms'].items():
            if not set(m['all']) & set(p['resolves']): continue
            need = [f'features.fact_{x}' for x in m['all'] if x not in p['resolves']] + [f'not features.fact_{x}' for x in m.get('none', []) if x not in p['resolves']]
            for x in set(m['all']) & set(p['resolves']):
                F.setdefault(f'refuted_{x}', {'$default': f'=not features.fact_{x}', 'if_unknown': False, 'if_absent': False}); need.append(f'not features.refuted_{x}')
            ready.append(joined('and', sorted(need)))
        F[f'ready_{a}'] = {'$default': '=' + joined('or', ready), 'if_unknown': False, 'if_absent': False} if ready else False
        F[f'value_{a}'] = {'$if': f"=decisions.verdict == 'U' and features.ready_{a}", 'then': p['value'], 'else': 0}
    D['next_action'] = {'$first': [{'when': '=' + ' and '.join([f'features.value_{a} > 0'] + [f'features.value_{a} >= features.value_{b}' for b in acts if b != a]), 'then': a}
                                   for a in acts], 'otherwise': 'stop'} if acts else 'stop'
    out['outputs'] = {'verdict': {'type': 'Verdict', 'value': '=decisions.verdict'}, 'candidate': {'type': 'Text', 'value': '=decisions.candidate'},
                      'next_action': {'type': 'Text', 'value': '=decisions.next_action'}}
    for k in ('params', 'effects'):
        if not out[k]: del out[k]
    return out, states

# ---- independent reference semantics: enumerate every completion of the missing readings ----
def reference(policy, reading, states, v):
    from itertools import product
    def fact(n):
        r = reading['readings'].get(n)
        if r is None: return None
        names = sorted({x.split('.')[-1] for sd in ('for', 'against') for s in r.get(sd, []) for x in s['reads']})
        gaps = [x for x in names if v[x] is None]; seen = set()
        for fill in product((False, True), repeat=len(gaps)):
            w = {**v, **dict(zip(gaps, fill))}
            pts = [sum(s['score'][sum(w[x.split('.')[-1]] for x in s['reads'])] for s in r.get(sd, [])) for sd in ('for', 'against')]
            yes, no = pts[0] >= r['accept'], pts[1] >= r['reject']
            seen.add(True if yes and not no else False if no and not yes else None)
        return seen.pop() if len(seen) == 1 else None
    f = {n: fact(n) for n in policy['facts']}
    neg = lambda x: None if x is None else not x
    conj = lambda xs: False if False in xs else (None if None in xs else True)
    m = {n: conj([f[x] for x in d['all']] + [neg(f[x]) for x in d.get('none', [])]) for n, d in policy['mechanisms'].items()}
    verdict = 'M' if any(m[n] is True for n in m if states[n] == 'auto') else 'N' if all(x is False for x in m.values()) else 'U'
    return verdict, next((n for n in m if states[n] != 'auto' and m[n] is True), 'none')
