import numpy as np, s2, time
# 1) split conformal by screening == direct threshold rule == BH on conformal p-values
bad=0; ns=[]
for s in range(60):
    rng=np.random.default_rng([1,s]); n=[600,1000,2000][s%3]
    sh=rng.uniform(.7,.95); X,y=s2.draw(rng,n,sh); Xn,yn=s2.draw(rng,1000,sh)
    k=n//2; w=s2.fit(X[:k],y[:k],10.)
    sc=X[k:]@w; sn=Xn@w; neg=np.sort(sc[y[k:]==0])
    p=(1+(len(neg)-np.searchsorted(neg,sn,side='left')))/(n-k+1)
    o=np.argsort(p,kind='stable'); m=1000
    ok=np.flatnonzero(p[o]<=s2.ALPHA*np.arange(1,m+1)/m)
    sel=np.zeros(m,bool)
    if len(ok): sel[p<=p[o[ok[-1]]]]=True
    r1=s2.result(sel,yn); r2=s2.screen(X,y,k,Xn,yn,10.,None)[0]
    bad+= r1!=r2; ns.append(r1[2])
print('BH vs screening mismatches',bad,'of 60; mean selected',np.mean(ns))
# 2) ridge fit: gradient at optimum and comparison with plain gradient descent objective
rng=np.random.default_rng(3); X,y=s2.draw(rng,600,.7); w=s2.fit(X,y,10.)
D=np.full(41,10.); D[-1]=1e-6
print('max |grad| at optimum', np.abs(X.T@(1/(1+np.exp(-X@w))-y)+D*w).max())
# 3) Bayes-optimal rule for reference: best attainable recall with 1/21 share
for sh in (.5,.6,.7,.8,.95):
    X,y=s2.draw(rng,400000,sh); sc=X[:,:8].sum(1); k,c=s2.n_sel(sc,y); print('shift',sh,'oracle recall at share 1/21: %.3f'%(y[sc>=c].sum()/y.sum()),'selected share %.3f'%(k/len(y)))
