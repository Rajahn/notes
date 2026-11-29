exec(open('part2.py').read())
from fractions import Fraction as F
lam_units=1  # one error per leaf (lambda=1/24)
obj=[E[f]+lam_units*leaves(t) for t,f in zip(T,tf)]
omin=min(obj); print("obj min",omin)
for eps in (0,1,2):
    sel=[(t,f) for t,f,o in zip(T,tf,obj) if o<=omin+eps]
    fs=Counter(f for t,f in sel)
    print("leafpen eps",eps,"trees",len(sel),"funcs",len(fs),{''.join(k):v for k,v in fs.items()})
# lambda half error per leaf
obj2=[2*E[f]+leaves(t) for t,f in zip(T,tf)]  # units of half errors
om=min(obj2); print('half-lambda min',om/2)
for eps in (0,1,2):
    sel=[(t,f) for t,f,o in zip(T,tf,obj2) if o<=om+2*eps]
    fs=Counter(f for t,f in sel)
    print(" half eps",eps,"trees",len(sel),"funcs",len(fs))
# multiplicity on training data relative to h0 = b|p
h0=named['b|p']
def pred_vec(f): return [f_eval(f,x) for x,y in data]
P0=pred_vec(h0)
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    amb=sum(any(pred_vec(f)[i]!=P0[i] for f in R) for i in range(n))
    disc=max(sum(a!=b for a,b in zip(pred_vec(f),P0)) for f in R)
    # on 8 cells
    ambc=[x for x in X if any(f_eval(f,x)!=f_eval(h0,x) for f in R)]
    discc=max(sum(f_eval(f,x)!=f_eval(h0,x) for x in X) for f in R)
    agree=[x for x in X if len(set(f_eval(f,x) for f in R))==1]
    cov=sum(1 for x,y in data if x in agree); errs=sum(1 for x,y in data if x in agree and f_eval(h0,x)!=y)
    print(f"eps={eps}: amb={amb}/24 disc={disc}/24 ; cells amb={len(ambc)} {ambc} disc_cells={discc}; agree cells {agree} coverage {cov}/24 errors {errs}")
# baseline with ERM default h0=b|p; also check other baselines at eps=2
for k in ['b|p','b|q','b|p|q','b|(p&q)']:
    h=named[k]; R=[f for f in funcs if E[f]<=emin+2]
    Pv=pred_vec(h)
    amb=sum(any(pred_vec(f)[i]!=Pv[i] for f in R) for i in range(n)); disc=max(sum(a!=b for a,b in zip(pred_vec(f),Pv)) for f in R)
    print(k,amb,disc)
# monotone count
def monotone(f):
    for x in X:
        for j in range(3):
            if x[j]==0:
                y=list(x); y[j]=1; y=tuple(y)
                if f_eval(f,x)=='S' and f_eval(f,y)=='B': return False
    return True
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    mono=[''.join(f) for f in R if monotone(f)]
    noq=[''.join(f) for f in R if all(f_eval(f,(b,p,0))==f_eval(f,(b,p,1)) for b in (0,1) for p in (0,1))]
    print("eps",eps,"monotone",len(mono),"no-q",len(noq),noq)
print('total monotone funcs', sum(monotone(f) for f in funcs))
