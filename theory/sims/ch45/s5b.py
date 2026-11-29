import numpy as np
rng=np.random.default_rng(11);b=0.8;se=0.5;R=20000
for g in [0.5,0.6]:
  print('gamma',g)
  for k in [1,2,5,10,20,50,100,300,1000]:
    Q=rng.normal(size=(R,k));L=rng.normal(size=(R,k));J=Q+b*L+se*rng.normal(size=(R,k))
    j=J.argmax(1);i=np.arange(R)
    V=Q-g*np.maximum(0,L)**2
    print(k, round(J[i,j].mean(),2), round(Q[i,j].mean(),2), round(L[i,j].mean(),2), round(V[i,j].mean(),2))
