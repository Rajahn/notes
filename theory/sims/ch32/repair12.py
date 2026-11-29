import sys
sys.path.insert(0, '.')
from common import *
import repair_lib as R

def mk(a, b, p, u): return {'a': a, 'b': b, 'p': p, 'u': u}
rep = [mk(0,0,0,0), mk(0,1,0,0), mk(0,0,1,0),
       mk(1,0,0,1), mk(1,1,0,1),
       mk(1,0,1,0), mk(1,0,1,0),
       mk(1,1,0,0), mk(1,1,0,0), mk(1,1,0,0),
       mk(1,0,0,0), mk(1,0,0,0)]
ys = [predict(SPEC, x) for x in rep]
print('labels', ys, 'h0 errors', R.errors(H0, rep, ys))
P = R.patches(H0)
pl = [(t, r) for t, r in P if R.errors(r, rep, ys) == 0]
print('k=', len(P), 'plausible', len(pl))
for t, r in pl:
    rk = risk(r)
    # which combos wrong
    wrong = [x for x in combos() if predict(r, x) != predict(SPEC, x)]
    print(t, round(rk, 4), R.show(r), '| wrong combos:', [''.join(str(x[f]) for f in FACTS) for x in wrong])
