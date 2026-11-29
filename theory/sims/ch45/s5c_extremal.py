import numpy as np
rng=np.random.default_rng(12);b=0.8;se=0.5;g=0.5
for k in [1,5,20,50,100,300,1000]:
    R=max(20000,2000000//k)
    Q=rng.normal(size=(R,k));L=rng.normal(size=(R,k));J=Q+b*L+se*rng.normal(size=(R,k))
    j=J.argmax(1);i=np.arange(R)
    V=Q-g*np.maximum(0,L)**2
    print(k,R, round(J[i,j].mean(),2), round(Q[i,j].mean(),2), round(L[i,j].mean(),2), round(V[i,j].mean(),2))
