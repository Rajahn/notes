from functools import lru_cache
cases=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
def c(y,yh): return 0 if y==yh else (3 if (y,yh)==('S','B') else 1)
def nd(P):
    P=set(P); return tuple(sorted(p for p in P if not any(q!=p and q[0]<=p[0] and q[1]<=p[1] for q in P)))
@lru_cache(None)
def F(s,d):
    leaf=min(sum(c(cases[i][3],k) for i in s) for k in 'SBO')
    P=[(leaf,1)]
    if d>0:
        for j in range(3):
            s0=tuple(i for i in s if cases[i][j]==0); s1=tuple(i for i in s if cases[i][j]==1)
            if not s0 or not s1: continue
            for u in F(s0,d-1):
                for v in F(s1,d-1): P.append((u[0]+v[0],u[1]+v[1]))
    return nd(P)
full=tuple(range(8))
for d in [1,2,3]: print(d,F(full,d))
print('a=0',F((6,7),2),'a=1',F((0,1,2,3,4,5),2))
print('{4,5,6}',F((3,4,5),1),'{1,2,3}',F((0,1,2),1))
# sizes of combined candidate list at root d=3
