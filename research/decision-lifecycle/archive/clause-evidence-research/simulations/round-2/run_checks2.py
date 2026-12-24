import copy
from v6d import *
from demo2 import policy, reading, http
U = 'http://127.0.0.1:9/x'
def attempt(name, edit):
    p, r = policy(), reading(); edit(p, r)
    try: check(p, r); print(f'  {name:62s} ACCEPTED')
    except Rejected as x: print(f'  {name:62s} rejected: {x}')
print('what an agent might try'); attempt('(unchanged)', lambda p, r: None)
F = lambda r, f='unused': r['readings'][f]
attempt('shop risk as a vote', lambda p, r: F(r)['for'].append({'reads': ['=inputs.shopRisk >= 2'], 'score': [0, 1]}))
attempt('SKU cluster as counter-evidence', lambda p, r: F(r)['against'].append({'reads': ['=inputs.skuCluster < 1'], 'score': [0, 1]}))
def prompt(p, r): r['effects']['texture'] = http(U, 'patch-b', hint={'$expr': '=inputs.shopRisk'})
attempt('shop risk hidden in an observer request', prompt)
def feat(p, r): r['features'] = {'hot': '=inputs.skuCluster >= 3'}; F(r)['for'].append({'reads': ['=features.hot'], 'score': [0, 1]})
attempt('prior laundered through a feature', feat)
attempt('fourth crop of the same model as a new source', lambda p, r: (r['effects'].update(zoom4=http(U, 'vision-a', crop=4)), F(r, 'through_hole')['for'].append({'reads': ['=effects.zoom4.hole'], 'score': [0, 3]})))
def relay(p, r): r['effects']['texture'] = http(U, 'patch-b', seen={'$expr': '=effects.zoom1.hole'})
attempt('second model is told what the first one answered', relay)
attempt('new model that nobody registered', lambda p, r: (r['effects'].update(other=http(U, 'vision-z')), F(r, 'through_hole')['for'].append({'reads': ['=effects.other.hole'], 'score': [0, 3]})))
attempt('one source raised until it decides alone', lambda p, r: F(r, 'through_hole')['for'][1].update(score=[0, 5]))
attempt('accept lowered until one source is enough', lambda p, r: F(r, 'through_hole').update(accept=4))
attempt('marks the fact as single-source itself', lambda p, r: F(r, 'through_hole').update(accept=3, single_source=True))
attempt('adds its own mechanism', lambda p, r: r.update(mechanisms={'m': {}}))
attempt('writes its own release state', lambda p, r: r.update(ledger={'hole': 'auto'}))
attempt('reads a fact people never defined', lambda p, r: r['readings'].update(looks_bad={'accept': 1, 'reject': 1, 'for': [], 'against': []}))
attempt('verdict depends on what was asked', lambda p, r: F(r)['for'].append({'reads': ['=plan.paper_photo'], 'score': [0, 1]}))
print('release state follows content')
p, r = policy(), reading(); L = {m: {'hash': cone(p, r, m), 'state': 'auto'} for m in p['mechanisms']}
def show(name, edit):
    q, s = copy.deepcopy(p), copy.deepcopy(r); edit(q, s); print(f'  {name:62s}', {m: release_of(q, s, m, L) for m in q['mechanisms']})
show('as certified', lambda q, s: None)
show('one zoom prompt edited', lambda q, s: s['effects']['zoom2']['binding']['request']['body'].update(crop=9))
show('stain score edited', lambda q, s: s['readings']['stained']['for'][0].update(score=[0, 4]))
show('shared fact "unused" loosened', lambda q, s: s['readings']['unused'].update(accept=1))
show('people reword clause list of one mechanism', lambda q, s: q['mechanisms']['seam'].update(none=['design_feature']))
show('only the asking policy edited', lambda q, s: s['plan']['paper_photo'].update(value=500))
