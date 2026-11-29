import itertools
from functools import lru_cache
cases=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
Y='SBO'
def c(y,yh):
    if y==yh: return 0
    if (y,yh)==('S','B'): return 3
    return 1
def c01(y,yh): return int(y!=yh)
def coll(feats,cost=c,idx=None):
    idx = range(8) if idx is None else idx
    groups={}
    for i in idx:
        key=tuple(cases[i][f] for f in feats)
        groups.setdefault(key,[]).append(cases[i][3])
    return sum(min(sum(cost(y,l) for y in g) for l in Y) for g in groups.values())
names='abp'
for r in range(4):
    for T in itertools.combinations(range(3),r):
        print(''.join(names[t] for t in T), coll(T), coll(T,c01))
# constants
for l in Y: print('const',l,sum(c(x[3],l) for x in cases))
# all functions of (a,b): count & optimum
best=None;cnt=0
for g in itertools.product(Y,repeat=4):
    m={(1,1):g[0],(1,0):g[1],(0,1):g[2],(0,0):g[3]}
    v=sum(c(x[3],m[(x[0],x[1])]) for x in cases); cnt+=1
    if best is None or v<best[0]: best=(v,g)
    if v==3: print('opt',g)
print(cnt,best)
# rule jia cost
jia=lambda x: 'O' if x[0]==0 else ('S' if x[1]==1 else 'B')
print('jia', sum(c(x[3],jia(x)) for x in cases))
