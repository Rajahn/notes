import numpy as np, math, itertools
# agreement proxy example
rng=np.random.default_rng(2); n=10**6
truth=np.ones(n,bool)
blind=rng.random(n)<0.2
A=rng.random(n)<0.9
B=~blind
C=B & (rng.random(n)<0.875)
acc=[A.mean(),B.mean(),C.mean()]
# readings correct indicator -> agreement iff both correct or both wrong (binary)
ag=lambda x,y: (x==y).mean()
print('acc',acc,'AB',ag(A,B),'AC',ag(A,C),'BC',ag(B,C))
print('mean agreement',(ag(A,B)+ag(A,C))/2,(ag(A,B)+ag(B,C))/2,(ag(A,C)+ag(B,C))/2)
# audit-rate TS simulation
mu=np.array([0.9,0.8,0.7]);K=3;T=10000;R=1000;D=mu.max()-mu
for q in [1.0,0.1]:
    rng=np.random.default_rng(4);rows=np.arange(R)
    N=np.zeros((R,K));S=np.zeros((R,K));Np=np.zeros((R,K))
    for t in range(T):
        I=np.argmax(rng.beta(1+S,1+N-S),1)
        x=(rng.random(R)<mu[I]).astype(float); obs=rng.random(R)<q
        S[rows,I]+=x*obs;N[rows,I]+=obs;Np[rows,I]+=1
    print('q',q,'regret %.1f'%(Np*D).sum(1).mean())
