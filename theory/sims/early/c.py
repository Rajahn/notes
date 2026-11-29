import numpy as np
from math import sqrt
pS,pB=0.4,0.6
tpr,fpr=0.8,0.15   # P(f=S|Y=S), P(f=S|Y=B)
C=np.array([[tpr*pS, fpr*pB],[ (1-tpr)*pS, (1-fpr)*pB]])
print("C",C, "P(f=S) train", C[0].sum())
qS=0.6
mu=np.array([tpr*qS+fpr*(1-qS), (1-tpr)*qS+(1-fpr)*(1-qS)])
print("mu_Q",mu)
w=np.linalg.solve(C,mu); print("w",w,"q",w*np.array([pS,pB]))
for obs in [0.52,0.54,0.56]:
    w=np.linalg.solve(C,np.array([obs,1-obs])); print(obs,"w",w,"q",w*np.array([pS,pB]), (obs-fpr)/(tpr-fpr))
# sd of observed rate with m=500 unlabeled
m=500; sd=sqrt(0.54*0.46/m); print("sd mu",sd,"sd q",sd/(tpr-fpr))
print("svals",np.linalg.svd(C)[1])
# posterior adjust in cell (1,0): eta_S=1/3
wS,wB=qS/pS,(1-qS)/pB
for eta in [1/3,2/3,0.15,0.85,0.25]:
    a=wS*eta; b=wB*(1-eta); print("eta",eta,"->",a/(a+b))
# risk of rule f under P and Q (0-1)
print("err P", pS*(1-tpr)+pB*fpr, "err Q", qS*(1-tpr)+(1-qS)*fpr)
# weighted risk via w on labeled train: E_P[w(Y) c] 
print("IW", pS*wS*(1-tpr)+pB*wB*fpr)
# cost-sensitive: c(S,B)=3 c(B,S)=1 
print("cost P", pS*(1-tpr)*3+pB*fpr*1, "cost Q", qS*(1-tpr)*3+(1-qS)*fpr)
