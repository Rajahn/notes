import numpy as np, json, sys
from sim import *
R = int(sys.argv[1])
out = {}
for lam in [0, 0.5, 1.0]:
    for eps in [0.0, 0.05, 0.15]:
        for n in [50, 200, 800]:
            seed = 7 + int(1000*lam)*100000 + int(100*eps)*1000 + n
            res, lv, br = run_point(lam, eps, n, R, seed, learners=('G','O'))
            d = res['G'] - res['O']
            out[f'{lam},{eps},{n}'] = dict(bayes=float(br), G=res['G'].tolist(), O=res['O'].tolist())
            print(lam, eps, n, br, res['G'].mean(), res['O'].mean(), d.mean(), d.std(ddof=1), flush=True)
json.dump(out, open(f'grid2_R{R}.json','w'))
