import itertools, math
try:
    from scipy.optimize import linprog
    r=linprog([1,1,1],A_ub=[[-1,-1,0],[0,-1,-1],[-1,0,-1]],b_ub=[-1,-1,-1],bounds=[(0,1)]*3)
    print('LP',r.fun,r.x)
    d=linprog([-1,-1,-1],A_ub=[[1,0,1],[1,1,0],[0,1,1]],b_ub=[1,1,1],bounds=[(0,None)]*3)
    print('dual',-d.fun,d.x)
except Exception as e: print('noscipy',e)
best=min(sum(x) for x in itertools.product([0,1],repeat=3) if x[0]+x[1]>=1 and x[1]+x[2]>=1 and x[0]+x[2]>=1)
print('IP',best)
# XOR greedy
data=[(u,v,'S' if u!=v else 'B') for u in (0,1) for v in (0,1) for _ in range(2)]
def ent(ls):
    from collections import Counter
    c=Counter(ls);n=len(ls)
    return -sum(k/n*math.log2(k/n) for k in c.values())
def err(ls):
    from collections import Counter
    return len(ls)-max(Counter(ls).values())
root=[d[2] for d in data]
print('root',ent(root),err(root))
for j in (0,1):
    ch=[[d[2] for d in data if d[j]==v] for v in (0,1)]
    print(j,[ent(x) for x in ch],[err(x) for x in ch])
