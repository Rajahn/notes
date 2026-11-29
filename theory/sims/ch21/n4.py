import math, numpy as np
# stratified
for G in [1,4,8]:
    nn=math.log(G/0.05)/(-math.log(0.99)); print('G',G,'per stratum',nn,math.ceil(nn),'total',G*math.ceil(nn), 'ln(G/delta)',math.log(G/0.05))
# IW azuma
N=4000
for pmin in [1.0,0.5,0.2,0.1]:
    e=(1/pmin)*math.sqrt(math.log(40)/(2*N)); print('pmin',pmin,'eps',e,'min expected queries',N*pmin)
for n in [400,2000]:
    print('random audit two-sided hoeff',n,math.sqrt(math.log(40)/(2*n)))
# equation solving
w=np.array([1.2,-0.8,2.0]); b=-0.5
sig=lambda z:1/(1+np.exp(-z))
X=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],float)
p=sig(X@w+b); print('probs',p)
for dec in [6,4,2]:
    pr=np.round(p,dec); lg=np.log(pr/(1-pr))
    A=np.column_stack([X,np.ones(4)]); sol=np.linalg.solve(A,lg); print(dec,pr,'recovered',sol)
