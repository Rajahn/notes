# brute-force HP modified definition (Halpern 2015) and updated (HP 2005) on small boolean models
from itertools import product, combinations
class Model:
    def __init__(s, exo, eqs, order):  # exo: dict var->value (endogenous roots set by context), eqs: var->fn(vals)
        s.exo=exo; s.eqs=eqs; s.order=order
    def solve(s, interv={}):
        v={}
        for x in s.order:
            if x in interv: v[x]=interv[x]
            elif x in s.exo: v[x]=s.exo[x]
            else: v[x]=s.eqs[x](v)
        return v
def subsets(L):
    for r in range(len(L)+1):
        for c in combinations(L,r): yield list(c)
def ac2m(M,X,phi):
    act=M.solve(); others=[v for v in M.order if v not in X]
    for xs in product([0,1],repeat=len(X)):
        if all(xs[i]==act[X[i]] for i in range(len(X))): continue
        for W in subsets(others):
            interv={X[i]:xs[i] for i in range(len(X))}; interv.update({w:act[w] for w in W})
            if not phi(M.solve(interv)): return True,(xs,W)
    return False,None
def cause_modified(M,X,phi):
    act=M.solve()
    if not phi(act): return False
    if not ac2m(M,X,phi)[0]: return False
    for Y in subsets(X):
        if 0<len(Y)<len(X) and ac2m(M,Y,phi)[0]: return False
    return True
def causes(M,phi,cands,maxk=2):
    out=[]
    for r in range(1,maxk+1):
        for X in combinations(cands,r):
            if cause_modified(M,list(X),phi): out.append(X)
    return out
# updated HP 2005 (singletons): AC2(a): partition Z,W; settings x',w with not phi. AC2(b^u): for all W'⊆W, Z'⊆Z-X: [X<-x, W'<-w, Z'<-z*] phi
def cause_updated(M,X,phi):
    act=M.solve()
    if not phi(act): return False
    others=[v for v in M.order if v not in X]
    def ok(X):
        for xs in product([0,1],repeat=len(X)):
            for W in subsets(others):
                for ws in product([0,1],repeat=len(W)):
                    interv={X[i]:xs[i] for i in range(len(X))}; interv.update(dict(zip(W,ws)))
                    if phi(M.solve(interv)): continue
                    Z=[v for v in others if v not in W]
                    good=True
                    for Wp in subsets(W):
                        for Zp in subsets(Z):
                            iv={X[i]:act[X[i]] for i in range(len(X))}; iv.update({w:dict(zip(W,ws))[w] for w in Wp}); iv.update({z:act[z] for z in Zp})
                            if not phi(M.solve(iv)): good=False;break
                        if not good: break
                    if good: return True
        return False
    if not ok(X): return False
    for Y in subsets(X):
        if 0<len(Y)<len(X) and ok(Y): return False
    return True
case={'a':1,'b':1,'p':1}
S=lambda v:v['Y']==1
flat=Model(case,{'Y':lambda v:int(v['a'] and (v['b'] or v['p']))},['a','b','p','Y'])
tree=Model(case,{'N1':lambda v:int(v['a'] and v['b']),'N2':lambda v:int(v['a'] and not v['b'] and v['p']),'Y':lambda v:int(v['N1'] or v['N2'])},['a','b','p','N1','N2','Y'])
# rule ji: if p -> S; elif not a -> O; elif b -> S; else B. leaves over facts directly
lst=Model(case,{'F1':lambda v:int(v['p']),'F3':lambda v:int((not v['p']) and v['a'] and v['b']),'Y':lambda v:int(v['F1'] or v['F3'])},['a','b','p','F1','F3','Y'])
for nm,M in [('flat',flat),('tree',tree),('list',lst)]:
    print(nm,'modified causes:',causes(M,S,['a','b','p'],3), ' updated singletons:',[x for x in 'abp' if cause_updated(M,[x],S)])
    print('  but-for:',[x for x in 'abp' if not S(M.solve({x:1-case[x]}))])
