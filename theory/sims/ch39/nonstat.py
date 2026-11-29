import numpy as np, math
K=3;T=10000;R=1000
def mu_t(t): return np.array([0.9,0.8,0.7]) if t<5000 else np.array([0.6,0.8,0.7])
def run(pol,seed=5,stationary=False):
    rng=np.random.default_rng(seed); rows=np.arange(R)
    N=np.zeros((R,K));S=np.zeros((R,K));Lhat=np.zeros((R,K)); tot=np.zeros(R); NA2=np.zeros(R)
    eta=math.sqrt(2*math.log(K)/(T*K))
    for t in range(T):
        mu=np.array([0.9,0.8,0.7]) if stationary else mu_t(t)
        P=None
        if pol=='ucb':
            if t<K: I=np.full(R,t)
            else: I=np.argmax(S/N+np.sqrt(2*math.log(t)/N),1)
        elif pol=='ts': I=np.argmax(rng.beta(1+S,1+N-S),1)
        elif pol=='exp3':
            w=-eta*Lhat; w-=w.max(1,keepdims=True); P=np.exp(w); P/=P.sum(1,keepdims=True)
            u=rng.random(R)[:,None]; I=(P.cumsum(1)<u).sum(1); I=np.minimum(I,K-1)
        x=(rng.random(R)<mu[I]).astype(float)
        S[rows,I]+=x;N[rows,I]+=1;tot+=x
        if t>=5000: NA2+=(I==0)
        if pol=='exp3':
            Lhat[rows,I]+=(1-x)/P[rows,I]
    return tot,NA2
for st in [False,True]:
  for pol in ['ucb','ts','exp3']:
    tot,NA2=run(pol,stationary=st)
    if st: print('stationary',pol,'regret vs A %.1f sd %.1f'%((9000-tot).mean(),(9000-tot).std()))
    else: print(pol,'total %.1f'%tot.mean(),'regret vs best fixed (B=8000) %.1f'%(8000-tot).mean(),'vs dynamic 8500: %.1f'%(8500-tot).mean(),'A pulls after change %.0f'%NA2.mean())
print('eta',math.sqrt(2*math.log(K)/(T*K)),'bound',math.sqrt(2*T*K*math.log(K)))
