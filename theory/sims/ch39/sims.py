import numpy as np, math
mu=np.array([0.9,0.8,0.7]); K=3; T=10000
D=mu.max()-mu
rng=np.random.default_rng(39)
def run(policy,R=1000,T=T,seed=0,**kw):
    rng=np.random.default_rng(seed)
    regs=[];Ns=[]
    for r in range(R):
        N=np.zeros(K);S=np.zeros(K)
        # reward table
        tab=(rng.random((K,T))<mu[:,None]).astype(float)
        for t in range(T):
            i=policy(t,N,S,rng,**kw)
            S[i]+=tab[i,int(N[i])];N[i]+=1
        regs.append((N*D).sum());Ns.append(N.copy())
    return np.mean(regs),np.std(regs),np.mean(Ns,0),np.array(regs),np.array(Ns)
def greedy(t,N,S,rng):
    if t<K: return t
    m=S/N; best=np.flatnonzero(m==m.max()); return rng.choice(best)
def egreedy(t,N,S,rng,eps=0.1):
    if t<K: return t
    if rng.random()<eps: return rng.integers(K)
    m=S/N; best=np.flatnonzero(m==m.max()); return rng.choice(best)
def ucb1(t,N,S,rng):
    if t<K: return t
    idx=S/N+np.sqrt(2*math.log(t)/N); best=np.flatnonzero(idx==idx.max()); return rng.choice(best)
def ts(t,N,S,rng):
    th=rng.beta(1+S,1+N-S); return int(np.argmax(th))
def etc(t,N,S,rng,m=100):
    if t<m*K: return t%K
    mm=S/N; best=np.flatnonzero(mm==mm.max()); return best[0] if len(best)==1 else rng.choice(best)
import sys
which=sys.argv[1]
R=int(sys.argv[2]) if len(sys.argv)>2 else 500
if which=='greedy':
    a,s,n,regs,Ns=run(greedy,R=R)
    print('greedy',a,s,n, 'frac regret>500',(regs>500).mean(), 'frac N0<T/2',(Ns[:,0]<T/2).mean())
if which=='eg':
    for e in [0.01,0.05,0.1,0.2]:
        a,s,n,_,_=run(egreedy,R=R,eps=e); print('eps',e,a,s,n,'theory lin part',e*T/K*D.sum())
if which=='ucb':
    a,s,n,_,_=run(ucb1,R=R); print('ucb1',a,s,n)
if which=='ts':
    a,s,n,_,_=run(ts,R=R); print('ts',a,s,n)
if which=='etc':
    for m in [20,50,100,200,400]:
        a,s,n,regs,_=run(etc,R=R,m=m); print('etc m',m,a,s,n)
