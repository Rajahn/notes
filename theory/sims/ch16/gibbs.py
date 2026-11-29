import numpy as np
def gibbs(L, T=20000, burn=2000, seed=0, a_pi=(1,1), diag=2.0, off=1.0, init=None):
    rng=np.random.default_rng(seed)
    n,m=L.shape
    y=(L.sum(1)*2>m).astype(int) if init is None else init.copy()
    Ys=[];S=[];P=[]
    for t in range(T):
        # pi
        n1=y.sum(); pi1=rng.beta(a_pi[1]+n1,a_pi[0]+n-n1)
        # annotator rows: sens = P(L=1|Y=1) ~ Beta(diag+#(L=1,Y=1), off+#(L=0,Y=1)); spec similarly
        sens=np.array([rng.beta(diag+((L[:,j]==1)&(y==1)).sum(), off+((L[:,j]==0)&(y==1)).sum()) for j in range(m)])
        spec=np.array([rng.beta(diag+((L[:,j]==0)&(y==0)).sum(), off+((L[:,j]==1)&(y==0)).sum()) for j in range(m)])
        # y
        l1=np.full(n,pi1); l0=np.full(n,1-pi1)
        for j in range(m):
            l1=l1*np.where(L[:,j]==1,sens[j],1-sens[j]); l0=l0*np.where(L[:,j]==1,1-spec[j],spec[j])
        pr=l1/(l1+l0)
        y=(rng.random(n)<pr).astype(int)
        if t>=burn: Ys.append(pr); S.append(np.r_[sens,spec,pi1]); P.append(y)
    return np.array(Ys),np.array(S),np.array(P)
if __name__=='__main__':
    from map import designs
    import sys
    L=np.array(designs[sys.argv[1] if len(sys.argv)>1 else 'd2'])
    for seed in [0,1]:
        Ys,S,Yd=gibbs(L,seed=seed)
        print('seed',seed,'P(Y=1) rao-blackwell',np.round(Ys.mean(0),3))
        print('   freq',np.round(Yd.mean(0),3))
        names=['sensA','sensB','sensC','specA','specB','specC','pi']
        for k,nm in enumerate(names):
            print('  ',nm,round(S[:,k].mean(),3),np.round(np.percentile(S[:,k],[2.5,97.5]),3))
