"""Write a synthetic table directory from the rank4 world and check the command against the numpy ranking."""
import json, sys, time, re
from pathlib import Path
import numpy as np
src = Path(__file__).with_name('rank4.py').read_text().split('res = {}')[0]
sys.argv = ['x'] + sys.argv[1:]; out = Path(sys.argv.pop())
exec(src)
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from cli.iteration import borderline
WORD = {0: None, 1: 'yes', 2: 'no', 3: 'mixed'}
tops, ref_tops = [], []
for r in range(runs):
    truth, z, st, first = world(n); ref = np.where(rng.random(n) < NOISE, ~truth, truth)
    prim = np.array([(first[:, c, 0] == 1).all(1) for c in CL]).any(0)
    d = out / ('run%d' % r); d.mkdir(parents=True)
    rows = []
    for i in range(n):
        cells = {}
        for k in range(K):
            for s in range(S):
                v = st[i, k, s]      # a mixed source is written as two disagreeing repeats
                cells['effects.f%d_s%d' % (k, s)] = '[unknown]' if v == 0 else v in (1, 3)
                cells['effects.f%d_s%d_again' % (k, s)] = '[missing]' if v in (0, 1) else False
        rows.append({'case': 'case-%04d' % i, 'group': 'case-%04d' % i, 'expected': 'M' if ref[i] else 'N', 'actual': 'M' if prim[i] else 'U', 'status': 'resolved', 'cells': cells})
    (d / 'table.jsonl').write_text('\n'.join(json.dumps(x) for x in rows)); (d / 'summary.json').write_text(json.dumps({'schema': 'analysis-observation-table/1', 'objective': {'output': 'verdict', 'positive': ['M'], 'costs': {'M': {'U': 1, 'N': 1}, 'N': {'M': 20, 'U': 0}, 'U': {'M': 2, 'N': 0}}}}))
    decl = {'schema': 'analysis-clause-facts/1', 'clauses': {'c%d' % j: ['f%d' % k for k in c] for j, c in enumerate(CL)},
            'facts': {'f%d' % k: {'question': 'fact %d?' % k, 'readings': [{'column': 'effects.f%d_s%d%s' % (k, s, a), 'source': 's%d' % s} for s in range(S) for a in ('', '_again')]} for k in range(K)}}
    (d / 'facts.json').write_text(json.dumps(decl)); t = time.time()
    rep = borderline.run(d, d / 'facts.json', d / 'out'); dt = time.time() - t
    key = [json.loads(x) for x in (d / 'out/key.jsonl').read_text().splitlines()]; idx = [int(k['case'][5:]) for k in key]
    tops.append([truth[idx[:20]].mean(), truth[idx[:60]].mean(), truth[idx[:100]].mean(), dt, max(m['rounds'] for m in rep.get('models', [{'rounds': 0}]))])
print('command: strongest 20/60/100 truly M', np.round(np.mean(tops, 0)[:3], 3), 'seconds per run %.1f' % np.mean(tops, 0)[3])
print({k: rep[k] for k in ('cases', 'ranked', 'picked', 'left_out', 'unread_facts', 'test')})
print(json.dumps(rep['by_existing_reference'][:4], ensure_ascii=False)); print(json.dumps(rep['facts']['f0'], ensure_ascii=False)); print([c['code'] + ':' + c.get('fact', '') for c in rep['cautions']])
