from itertools import permutations, combinations, product
from fractions import Fraction as F
import math
cases=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
X=[c[:3] for c in cases]
def wu(x):
    a,b,p=x
    if a==0: return 'O'
    return 'S' if (b or p) else 'B'
def f(x): return 1 if wu(x)=='S' else 0
print('train errors', sum(wu(c[:3])!=c[3] for c in cases))
# team example
print('team', 0.1*0.2+0.9*0.9, 0.9*0.9+0.1*0.8)
def v_int(x,T):
    s=0
    for z in X:
        w=tuple(x[i] if i in T else z[i] for i in range(3))
        s+=f(w)
    return F(s,len(X))
def v_cond(x,T):
    m=[z for z in X if all(z[i]==x[i] for i in T)]
    return F(sum(f(z) for z in m),len(m))
def shap(x,v):
    n=3; phi=[F(0)]*3
    for i in range(n):
        others=[j for j in range(n) if j!=i]
        for k in range(n):
            for T in combinations(others,k):
                w=F(math.factorial(k)*math.factorial(n-k-1),math.factorial(n))
                phi[i]+=w*(v(x,set(T)|{i})-v(x,set(T)))
    return phi
for x in [(1,0,1),(1,1,0),(1,0,0),(0,1,0)]:
    for name,v in [('int',v_int),('cond',v_cond)]:
        ph=shap(x,v)
        print(x,name,[str(p) for p in ph],'sum',str(sum(ph)),'v0',str(v(x,set())),'vN',str(v(x,{0,1,2})))
# print v tables for case 6
x=(1,0,1)
for k in range(4):
    for T in combinations(range(3),k):
        print(T,str(v_int(x,set(T))),str(v_cond(x,set(T))))
