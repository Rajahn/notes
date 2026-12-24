"""Random three-owner programs on the real engine, against a reference that enumerates every completion of missing readings."""
import json, random, sys, time
from rpc import Engine, val
from v6d import *
seed, P, C = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed); e = Engine(); t0 = time.time()
FAMS = ['vlm', 'patch', 'signal', 'page', 'chat', 'buyer', 'clock']
def program(i):
    inputs = {f'{f}{k}': {'type': 'Bool', 'family': f} for f in FAMS for k in range(3)}
    inputs['cluster'] = {'type': 'Integer', 'flow': 'prior'}
    facts = {f'f{k}': {'clause': 'c', 'single_source': rng.random() < .3} for k in range(rng.randint(2, 5))}
    readings = {}
    for n, d in facts.items():
        def srcs(lo, hi):
            out = []
            for f in rng.sample(FAMS, rng.randint(lo, hi)):
                k = rng.randint(1, 3); sc = [0]
                for _ in range(k): sc.append(sc[-1] + rng.choice([0, 1, 1, 2]))
                out.append({'reads': [f'=inputs.{f}{j}' for j in range(k)], 'score': sc})
            return out
        yes, no = srcs(1, 4), srcs(0, 2)
        top = max(max(s['score']) for s in yes)
        readings[n] = {'accept': rng.randint(1, 3) if d['single_source'] else top + 1, 'reject': rng.randint(1, 3), 'for': yes, 'against': no}
    names = list(facts); mech = {}
    for k in range(rng.randint(1, 3)):
        a = rng.sample(names, rng.randint(1, len(names))); rest = [x for x in names if x not in a]
        mech[f'm{k}'] = {'clause': 'c', 'all': a, 'none': rng.sample(rest, rng.randint(0, len(rest)))}
    policy = {'id': f'p{i}', 'clauses': {'c': 'synthetic'}, 'inputs': inputs, 'facts': facts, 'mechanisms': mech}
    reading = {'readings': readings, 'plan': {'ask': {'resolves': rng.sample(names, 1), 'value': {'$if': '=inputs.cluster >= 3', 'then': 100, 'else': -10}}}}
    return policy, reading, {n: {'hash': cone(policy, reading, n), 'state': rng.choice(['auto', 'auto', 'assist'])} for n in mech}
ok = tot = moved = asked = 0; mix = {}; bad = []
for i in range(P):
    policy, reading, ledger = program(i); v5, states = compile_v6(policy, reading, ledger, error_as_unknown=True); cases = []
    names = [n for n in policy['inputs'] if n != 'cluster']
    for _ in range(C):
        p = rng.choice([(.55, .3, .15), (.8, .15, .05), (.25, .65, .1), (.4, .4, .2)])
        cases.append({n: rng.choices([True, False, None], p)[0] for n in names})
    def run(cl):
        body = [{'id': f'c{j}', 'execution': {'typed_inputs': {**{n: val('Bool', x if x is not None else rng.choice([None, 'absent', 'error', 'error'])) for n, x in c.items()}, 'cluster': val('Integer', cl(j))}}} for j, c in enumerate(cases)]
        r = e.call('debugExecuteBatch', dsl=v5, cases=body)
        if 'cases' not in r: print(json.dumps(r, ensure_ascii=False)[:900]); sys.exit(1)
        return [tuple(c['response']['execution']['outputs'][f'output:{k}'].get('value') for k in ('verdict', 'candidate', 'next_action')) for c in r['cases']]
    a, b = run(lambda j: 0), run(lambda j: 9)
    for c, x, y in zip(cases, a, b):
        want = reference(policy, reading, states, c); tot += 1; ok += x[:2] == want; mix[x[0]] = mix.get(x[0], 0) + 1
        moved += x[:2] != y[:2]; asked += x[2] != y[2]
        if x[:2] != want and len(bad) < 3: bad.append((policy['mechanisms'], reading['readings'], c, x, want))
print(f'[tool errors injected] seed {seed}: programs {P}, cases {tot}, engine == reference {ok}, verdicts {mix}, prior swap changed verdict/candidate {moved}, changed next action {asked}, {time.time()-t0:.0f}s')
for b in bad: print(json.dumps(b)[:1200])
