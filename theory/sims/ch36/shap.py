from world import J, Pb, Pp, q1, eta
from fractions import Fraction as F
from itertools import product, permutations
N=[0,1,2]; names='bpq'
def marg(T):
    # marginal joint of features in complement
    d={}
    for k,v in J.items():
        key=tuple(k[i] for i in N if i not in T); d[key]=d.get(key,0)+v
    return d
def v_int(f,x,T):
    rest=[i for i in N if i not in T]; s=0
    for key,pr in marg(T).items():
        z=list(x)
        for i,val in zip(rest,key): z[i]=val
        s+=pr*f(*z)
    return s
def v_obs(f,x,T):
    num=sum(v*f(*k) for k,v in J.items() if all(k[i]==x[i] for i in T))
    den=sum(v for k,v in J.items() if all(k[i]==x[i] for i in T))
    return num/den
def do_dist(T,x):
    # world SCM: b,p roots; q|p. do(X_T=x_T)
    d={}
    for b,p,q in product([0,1],repeat=3):
        z=[b,p,q]
        if any(z[i]!=x[i] for i in T): continue
        pr=1
        if 0 not in T: pr*= Pb if b else 1-Pb
        if 1 not in T: pr*= Pp if p else 1-Pp
        if 2 not in T: pr*= q1[p] if q else 1-q1[p]
        d[(b,p,q)]=pr
    return d
def v_do(f,x,T):
    return sum(pr*f(*k) for k,pr in do_dist(T,x).items())
def shap(v,f,x,orders=None):
    orders=orders or list(permutations(N))
    phi=[F(0)]*3
    for o in orders:
        T=[]
        for i in o:
            phi[i]+=v(f,x,T+[i])-v(f,x,T); T=T+[i]
    return [p/len(orders) for p in phi]
geng=lambda b,p,q: 1 if (b or q) else 0
wu=lambda b,p,q: 1 if (b or p) else 0
x=(0,1,1)
asym=[o for o in permutations(N) if o.index(1)<o.index(2)]
for fname,f in [('geng',geng),('wu',wu)]:
    print(fname,'f(x)=',f(*x),'E f=',float(v_int(f,x,[])))
    for vn,v,ords in [('int',v_int,None),('obs',v_obs,None),('asym-obs',v_obs,asym),('causal',v_do,None),('causal-asym',v_do,asym)]:
        ph=shap(v,f,x,ords); print('  ',vn,[str(p) for p in ph],[round(float(p),4) for p in ph], 'sum',float(sum(ph)))
# value tables
for fname,f in [('geng',geng)]:
    from itertools import combinations
    for vn,v in [('int',v_int),('obs',v_obs),('do',v_do)]:
        row=[]
        for r in range(4):
            for T in combinations(N,r):
                row.append((''.join(names[i] for i in T) or '0', round(float(v(f,x,list(T))),4)))
        print(vn,row)
# Heskes direct/indirect for causal symmetric, geng
def direct_indirect(f,x,orders):
    D=[F(0)]*3; I=[F(0)]*3
    for o in orders:
        T=[]
        for i in o:
            # direct: distribution under do(T), but set x_i in f's argument
            dist=do_dist(T,x)
            d=sum(pr*f(*[x[j] if j==i else k[j] for j in N]) for k,pr in dist.items())
            D[i]+=d-v_do(f,x,T); I[i]+=v_do(f,x,T+[i])-d
            T=T+[i]
    n=len(orders); return [float(a/n) for a in D],[float(a/n) for a in I],[str(a/n) for a in D],[str(a/n) for a in I]
print('geng causal direct/indirect',direct_indirect(geng,x,list(permutations(N))))
print('geng causal-asym direct/indirect',direct_indirect(geng,x,asym))
