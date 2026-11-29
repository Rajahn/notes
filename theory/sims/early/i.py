import numpy as np, itertools
from math import comb, sqrt, log
# ex 6.4
w_s=0.3/0.1; w_f=0.7/0.9
sw=900*w_f+100*w_s; sw2=900*w_f**2+100*w_s**2; print("ex4",w_s,w_f,sw,sw2,sw**2/sw2)
# ex 6.6 3-class BBSE
p=np.array([0.4,0.45,0.15])   # S,B,O
Cc=np.array([[0.80,0.15,0.05],[0.15,0.80,0.05],[0.05,0.05,0.90]])  # P(f=i|y=j), columns sum 1
print(Cc.sum(0))
C=Cc*p  # joint
print("C joint\n",C, C.sum(0), C.sum(1))
q=np.array([0.55,0.30,0.15])
mu=Cc@q; print("mu",mu)
w=np.linalg.solve(C,mu); print("w",w,"q",w*p)
print("naive mu vs q", mu, q)
# ex 6.7
wS,wB=1.5,2/3; eta=2/3; print("adj",wS*eta/(wS*eta+wB*(1-eta)))
# ex 6.9: group weights
groups=['S1','S0','B1','B0']
rules={'U':[0,1,1,0],'b':[.15,.15,.15,.15],'BSSS':[0,.15,1,.15],'BBBS':[.15,1,.15,0]}
for m in [0.05,0.1,0.15,0.2,0.3]:
    qg=np.array([(1-m)/2,m/2,m/2,(1-m)/2])
    print(m,{k:round(float(qg@np.array(v)),4) for k,v in rules.items()})
# hoeffding two-sided 200
print("hoeff",sqrt(log(2/0.05)/(2*200)))
# perm test with 400 deploy
N,K,n=600,60+168,400
def pmf(k): return comb(K,k)*comb(N-K,n-k)/comb(N,n)
obs=168/400-60/200
tot=sum(pmf(k) for k in range(0,n+1) if k<=K and n-k<=N-K and abs(k/400-(K-k)/200)>=abs(obs)-1e-12)
print("perm 400 two-sided",tot)
