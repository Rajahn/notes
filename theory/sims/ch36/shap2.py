from shap import *
fstar=lambda b,p,q: eta[(b,p)]
# f' = E[Y|b,q]
def fprime(b,p,q):
    num=sum(v*eta[(k[0],k[1])] for k,v in J.items() if k[0]==b and k[2]==q)
    den=sum(v for k,v in J.items() if k[0]==b and k[2]==q); return num/den
# world value: w(T)=E[Y_S | do(X_T=x_T)] ; Y depends on b,p
def w(f,x,T):
    return sum(pr*eta[(k[0],k[1])] for k,pr in do_dist(T,x).items())
x=(0,1,1)
for fname,f in [('fstar',fstar),('fprime',fprime)]:
    print(fname,'f(x)=',float(f(*x)))
    for vn,v,ords in [('int',v_int,None),('obs',v_obs,None),('causal',v_do,None),('asym-obs',v_obs,asym)]:
        ph=shap(v,f,x,ords); print('  ',vn,[str(p) for p in ph],[round(float(p),4) for p in ph], 'sum',float(sum(ph)))
ph=shap(w,None,x); print('world w',[str(p) for p in ph],[round(float(p),4) for p in ph])
print('E Y',float(w(None,x,[])))
