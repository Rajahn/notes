import numpy as np, math
from math import log2, comb
def H2(p): return 0 if p in (0,1) else -p*log2(p)-(1-p)*log2(1-p)
print("== info ==")
th=[0.1,0.3,0.7,0.9]
print('H(theta)',log2(4))
print('argmax label H', 1.0)
I1=H2(np.mean(th))-np.mean([H2(t) for t in th]); print('I sampled 1',I1)
for n in [1,2,5,10,20,50,100,1000]:
    # I(theta;K) K~Bin(n,theta)
    pk=np.array([[comb(n,k)*t**k*(1-t)**(n-k) for k in range(n+1)] for t in th])
    marg=pk.mean(0)
    HK=-sum(m*log2(m) for m in marg if m>0)
    HKt=np.mean([-sum(x*log2(x) for x in row if x>0) for row in pk])
    print(n, round(HK-HKt,4))
print("== temperature ==")
z=np.array([2.0,1.2,-3.0])
def sm(x): e=np.exp(x-x.max()); return e/e.sum()
for T in [1,2,4,10]: print(T, np.round(sm(z/T),3))
print("entropy bits at T", [round(-sum(p*log2(p) for p in sm(z/T)),3) for T in [1,2,4,10]])
print("== gradient ==")
v=np.array([1.0,1.0,0.0]); K=3
u=(v-v.mean())-(z-z.mean()); print('centered target grad u/K',np.round(u/K,4))
for T in [1,2,5,20,100]:
    g=(sm(v/T)-sm(z/T))/T
    print(T,'grad',np.round(g,5),'T^2 grad',np.round(T*T*g,4))
# numerical check of gradient formula at T=2
T=2.0
def CE(vv): q=sm(z/T); r=sm(vv/T); return -(q*np.log(r)).sum()
eps=1e-6; num=[(CE(v+eps*np.eye(3)[k])-CE(v-eps*np.eye(3)[k]))/(2*eps) for k in range(3)]
print('numeric',np.round(num,6),'formula',np.round((sm(v/T)-sm(z/T))/T,6))
print("hard-label grad at T=1 y=S", np.round(sm(v)-np.array([1,0,0]),4))
print("== label smoothing ==")
eta=np.array([0.8,0.2,0]); eps=0.1
print((1-eps)*eta+eps/3)
c=np.array([[0,3,1],[1,0,1],[1,1,0]])
for e in [0.24]:
    et=np.array([e,1-e,0]); ls=(1-eps)*et+eps/3
    print('true costs S,B,O',np.round(et@c,4),'LS costs',np.round(ls@c,4), 'ls',np.round(ls,4))
# threshold under LS
# S iff r_B + r_O <= 3 r_S + r_O  i.e. r_B <= 3 r_S
# r_S=.9e+1/30, r_B=.9(1-e)+1/30
from fractions import Fraction as F
e=(F(9,10)+F(1,30)-F(3,30))/(F(36,10)); print('LS threshold',e,float(e))
print("== ridge self-distillation ==")
d=np.array([10,1,0.1]); lam=0.2; fs=np.array([3,1,0.]); y=fs+np.array([0.2,-0.2,1.5])
fac=d/(d+lam); print('factors',np.round(fac,4))
print(0, np.round(y,4), round(((y-fs)**2).sum(),4))
for t in range(1,6):
    yt=fac**t*y; print(t,np.round(fac**t,4),np.round(yt,4),round(((yt-fs)**2).sum(),4))
