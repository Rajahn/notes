import itertools, numpy as np
F = ['a','b','q','p','u','r']
def prob(x, shift=False):
    a,b,q,p,u,r = x
    pr = (0.8 if a else 0.2)*(0.4 if b else 0.6)
    if shift: pq = 0.4
    else: pq = 0.85 if b else 0.1
    pr *= pq if q else 1-pq
    pr *= 0.15 if p else 0.85
    pr *= 0.5
    pr *= 0.5
    return pr
def teacher(x):
    a,b,q,p,u,r = x
    if not a: return 'O'
    s = 2*b + 1.5*p + 1.0*q + 0.8*u - 0.9*r
    return 'S' if s >= 1.8 else 'B'
def truth(x):  # dict of Pr(Y=k|x)
    a,b,q,p,u,r = x
    if not a: return {'O':1.0}
    ps = 0.85 if b else (0.8 if p else 0.1)
    return {'S':ps,'B':1-ps}
cells = list(itertools.product([0,1],repeat=6))
P = {x:prob(x) for x in cells}; P2 = {x:prob(x,True) for x in cells}
assert abs(sum(P.values())-1)<1e-12 and abs(sum(P2.values())-1)<1e-12
T = {x:teacher(x) for x in cells}
def refacc(g):
    return sum(P[x]*truth(x).get(g(x),0) for x in cells)
def fid(g, D, cond=lambda x: True):
    tot = sum(D[x] for x in cells if cond(x))
    return sum(D[x] for x in cells if cond(x) and g(x)==T[x])/tot
print('teacher ref acc', refacc(lambda x:T[x]))
bayes = lambda x: 'O' if not x[0] else ('S' if x[1] or x[3] else 'B')
print('bayes ref acc', refacc(bayes), 'fid of bayes rule', fid(bayes,P))
print('Pr teacher S', sum(P[x] for x in cells if T[x]=='S'))
rng = np.random.default_rng(20)
def sample(n, D):
    keys = cells; pr = np.array([D[x] for x in keys])
    idx = rng.choice(len(keys), size=n, p=pr)
    return [keys[i] for i in idx]
train = sample(1000, P); test = sample(2000, P)
# best-first greedy tree
from collections import Counter
def gini(lbls):
    c = Counter(lbls); n=len(lbls)
    return 1-sum((v/n)**2 for v in c.values()) if n else 0
def major(lbls):
    c=Counter(lbls); 
    return max(sorted(c), key=lambda k:c[k]) if lbls else 'B'
class Leaf:
    def __init__(s, pts, path): s.pts=pts; s.path=path; s.lab=major([T[x] for x in pts])
def best_split(leaf):
    lb=[T[x] for x in leaf.pts]; n=len(lb); g0=gini(lb); best=None
    used = {j for j,_ in leaf.path}
    for j in range(6):
        if j in used: continue
        L=[T[x] for x in leaf.pts if x[j]==0]; R=[T[x] for x in leaf.pts if x[j]==1]
        if not L or not R: continue
        gain = n*g0 - len(L)*gini(L) - len(R)*gini(R)
        if best is None or gain>best[0]+1e-12: best=(gain,j)
    return best
leaves=[Leaf(train,())]
def predictor(leaves):
    def g(x):
        for lf in leaves:
            if all(x[j]==v for j,v in lf.path): return lf.lab
    return g
rows=[]
while True:
    g=predictor(leaves)
    k=len(leaves)
    est = np.mean([g(x)==T[x] for x in test])
    rows.append((k, fid(g,P), est, fid(g,P2), fid(g,P,lambda x:x[5]==1), fid(g,P,lambda x:x[5]==0), fid(g,P,lambda x:T[x]=='S'), refacc(g), [ (lf.path,lf.lab) for lf in leaves]))
    cands=[(best_split(lf),i) for i,lf in enumerate(leaves)]
    cands=[(c,i) for c,i in cands if c and c[0]>1e-9]
    if not cands: break
    (gain,j),i=max(cands,key=lambda t:t[0][0])
    lf=leaves.pop(i)
    leaves.insert(i, Leaf([x for x in lf.pts if x[j]==1], lf.path+((j,1),)))
    leaves.insert(i, Leaf([x for x in lf.pts if x[j]==0], lf.path+((j,0),)))
for r in rows:
    print(r[0], ' '.join(f'{v:.4f}' for v in r[1:8]))
for r in rows[:8]:
    print(r[0], [( ''.join(F[j]+str(v) for j,v in p),l) for p,l in r[8]])
