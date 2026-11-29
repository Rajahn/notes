# facts: a (48h内), b (腐烂), p (包装破损渗液), g (有照片)
D = [
 # a b p g y
 (0,1,0,1,'O'),
 (0,0,0,0,'O'),
 (0,1,1,0,'O'),
 (1,1,0,1,'S'),
 (1,1,0,1,'S'),
 (1,1,0,1,'S'),
 (1,1,1,1,'S'),
 (1,0,1,0,'S'),
 (1,0,1,1,'S'),
 (1,1,0,0,'S'),
 (1,1,0,0,'B'),
 (1,1,0,0,'B'),
 (1,0,0,1,'B'),
 (1,0,0,0,'B'),
 (1,0,0,0,'B'),
 (1,0,0,1,'B'),
 (1,0,0,0,'B'),
 (1,0,0,1,'S'),
 (1,0,0,0,'B'),
 (1,0,1,0,'B'),
]
NAMES='abpg'
LITS=[(j,v) for j in range(4) for v in (1,0)]
def litname(l):
    j,v=l; return NAMES[j] if v else '¬'+NAMES[j]
def sat(x,cond): return all(x[j]==v for j,v in cond)
def cname(cond): return '∧'.join(litname(l) for l in cond) if cond else '1'
from itertools import combinations
CANDS=[()]+[(l,) for l in LITS]+[c for c in combinations(LITS,2) if c[0][0]!=c[1][0]]
