from data import *
from itertools import combinations, product
n=len(D)
def h0(x): return 'O' if x[0]==0 else ('S' if x[1] else 'B')
base_err=[i+1 for i,x in enumerate(D) if h0(x)!=x[4]]
print('parent errors',base_err)
L=[(j,v) for j in range(4) for v in (1,0)]
ants=[]
for k in (1,2,3):
    for c in combinations(L,k):
        if len({l[0] for l in c})==k: ants.append(c)
rules=[(a,q) for a in ants for q in 'SBO']
cov={a:[i for i in range(n) if sat(D[i],a)] for a in ants}
def predict(edits,x):
    for a,q in edits:
        if sat(x,a): return q
    return h0(x)
def evaluate(edits):
    return [i+1 for i,x in enumerate(D) if predict(edits,x)!=x[4]]
def search(lam=0.5,P=(),F=(),smin=0,maxr=2):
    best=None; feas=0
    cand=[r for r in rules if len(cov[r[0]])>=smin and any(h0(D[i])!=r[1] for i in cov[r[0]])]
    lists=[()]+[(r,) for r in cand]+[(r1,r2) for r1 in cand for r2 in cand if r1!=r2]
    for e in lists:
        if len(e)>maxr: continue
        ok=True
        for i in P:
            x=D[i-1]
            if (predict(e,x)!=x[4]) and (h0(x)==x[4]): ok=False;break
        if not ok: continue
        for i in F:
            x=D[i-1]
            if predict(e,x)!=x[4]: ok=False;break
        if not ok: continue
        feas+=1
        err=evaluate(e); J=len(err)+lam*len(e)
        if best is None or J<best[0]-1e-9 or (abs(J-best[0])<1e-9 and len(e)<len(best[1])): best=(J,e,err)
    return best,feas,len(lists)
def sh(e): return ' ; '.join(cname(a)+'→'+q for a,q in e) or '(无修改)'
for kw in [dict(),dict(P=(10,)),dict(P=(10,),F=(11,)),dict(smin=3),dict(P=(10,),smin=3)]:
    best,feas,tot=search(**kw)
    print(kw,'feasible',feas,'/',tot, (best[0],sh(best[1]),best[2]) if best else 'INFEASIBLE')
# list all optimal ties for unconstrained
best,_,_=search()
print('---ties unconstrained')
cand=[r for r in rules if any(h0(D[i])!=r[1] for i in cov[r[0]])]
lists=[(r,) for r in cand]+[(r1,r2) for r1 in cand for r2 in cand if r1!=r2]
opt=[(e,evaluate(e)) for e in lists if len(evaluate(e))+0.5*len(e)<=4.0+1e-9]
print(len(opt)); 
for e,err in opt[:20]: print('  ',sh(e),err,[len(cov[a]) for a,q in e])
print('---P=10 ties')
opt=[(e,evaluate(e)) for e in [()]+lists if len(evaluate(e))+0.5*len(e)<=4.5+1e-9 and not any(predict(e,D[9])!=D[9][4] for _ in [0])]
for e,err in opt[:20]: print('  ',sh(e),err,[len(cov[a]) for a,q in e])
