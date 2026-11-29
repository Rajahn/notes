import numpy as np
from s1_winner import ek
b=0.8;se=0.5
sdJ=np.sqrt(1+b*b+se*se); print('sdJ',sdJ,'Q coef',1/sdJ,'L coef',b/sdJ)
for g in [0.5,1.5]:
    print('gamma',g,'V coef',(1-g*b)/sdJ,'share',(1-g*b)/sdJ/sdJ)
for k in [5,20,100]:
    e=ek(k); print(k,'J gain',sdJ*e,'Q',e/sdJ,'L',b*e/sdJ,'V(.5)',(1-.5*b)*e/sdJ,'V(1.5)',(1-1.5*b)*e/sdJ)
rng=np.random.default_rng(11)
R=20000
print('extremal: V=Q-0.3*max(0,L)^2')
for k in [1,2,5,10,20,50,100,300,1000]:
    Q=rng.normal(size=(R,k));L=rng.normal(size=(R,k));J=Q+b*L+se*rng.normal(size=(R,k))
    j=J.argmax(1);i=np.arange(R)
    V=Q-0.3*np.maximum(0,L)**2
    print(k, round(J[i,j].mean(),3), round(Q[i,j].mean(),3), round(L[i,j].mean(),3), round(V[i,j].mean(),3))
