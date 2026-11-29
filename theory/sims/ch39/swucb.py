import numpy as np, math
K=3;T=10000;R=1000;tau=1000
rng=np.random.default_rng(5); rows=np.arange(R)
N=np.zeros((R,K));S=np.zeros((R,K));HI=np.zeros((R,T),int);HX=np.zeros((R,T));tot=np.zeros(R);NA2=np.zeros(R)
for t in range(T):
    mu=np.array([0.9,0.8,0.7]) if t<5000 else np.array([0.6,0.8,0.7])
    if (N==0).any():
        I=np.argmin(N,1)
    else:
        I=np.argmax(S/N+np.sqrt(2*math.log(min(t,tau))/N),1)
    x=(rng.random(R)<mu[I]).astype(float)
    S[rows,I]+=x;N[rows,I]+=1;HI[:,t]=I;HX[:,t]=x;tot+=x
    if t>=5000: NA2+=(I==0)
    if t>=tau:
        j=HI[:,t-tau]; S[rows,j]-=HX[:,t-tau]; N[rows,j]-=1
print('swucb total %.1f'%tot.mean(),'vs dynamic %.1f'%(8500-tot).mean(),'vs B %.1f'%(8000-tot).mean(),'A after %.0f'%NA2.mean())
