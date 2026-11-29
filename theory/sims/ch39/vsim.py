import numpy as np, math, sys
mu=np.array([0.9,0.8,0.7]);K=3
D=mu.max()-mu
def argmax_rand(v,rng):
    # random tie-breaking per row
    noise=rng.random(v.shape)*1e-9
    return np.argmax(v+noise*(v==v.max(1,keepdims=True)),1)
def sim(policy,T,R,seed=1,checkpoints=(),**kw):
    rng=np.random.default_rng(seed)
    N=np.zeros((R,K));S=np.zeros((R,K)); rows=np.arange(R)
    cps={}
    for t in range(T):
        if t<K and policy not in ('ts',): I=np.full(R,t)
        elif policy=='greedy': I=argmax_rand(S/N,rng)
        elif policy=='eg':
            I=argmax_rand(S/N,rng); ex=rng.random(R)<kw['eps']; I[ex]=rng.integers(K,size=ex.sum())
        elif policy=='ucb': I=argmax_rand(S/N+np.sqrt(2*math.log(t)/N),rng)
        elif policy=='ts': I=np.argmax(rng.beta(1+S,1+N-S),1)
        elif policy=='unif': I=np.full(R,t%K)
        elif policy=='etc':
            m=kw['m']; I=np.full(R,t%K) if t<m*K else argmax_rand(S/N,rng) if t==m*K else I
        x=(rng.random(R)<mu[I]).astype(float)
        S[rows,I]+=x; N[rows,I]+=1
        if t+1 in checkpoints: cps[t+1]=(N*D).sum(1).copy()
    reg=(N*D).sum(1)
    sim.S=S
    return reg,N,cps
if __name__=='__main__':
    pol=sys.argv[1];T=int(sys.argv[2]);R=int(sys.argv[3])
    kw={}
    if len(sys.argv)>4: kw[sys.argv[4]]=float(sys.argv[5]) if sys.argv[4]=='eps' else int(sys.argv[5])
    cp=tuple(x for x in (100,1000,10000,100000) if x<=T)
    reg,N,cps=sim(pol,T,R,checkpoints=cp,**kw)
    print(pol,kw,'T',T,'R',R)
    for c in cp: print('  t',c,'mean regret %.1f sd %.1f'%(cps[c].mean(),cps[c].std()), 'se %.1f'%(cps[c].std()/math.sqrt(R)))
    print('  meanN',N.mean(0),'P(N0<T/2)',(N[:,0]<T/2).mean(), 'q90 regret',np.quantile(reg,0.9),'max',reg.max())
