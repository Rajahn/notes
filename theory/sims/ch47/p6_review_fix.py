# 审读修订（C-47-01、C-47-03）：条件预测增益反例 h2(0.1)、PPI 反向读取器反例与 PPI++ 的 lambda*
import math, numpy as np
h2=lambda p: -p*math.log2(p)-(1-p)*math.log2(1-p)
print('Lambda',h2(0.1))
# check Lambda by enumeration: Y=Z~Bern(.5), t=Z, t0 = Z xor Bern(.1)
from itertools import product
P={}
for y,f in product([0,1],[0,1]):
    P[(y,y,y^f)]=0.5*(0.1 if f else 0.9)
def H(vars_):
    D={}
    for k,p in P.items():
        kk=tuple(k[i] for i in vars_); D[kk]=D.get(kk,0)+p
    return -sum(p*math.log2(p) for p in D.values() if p>0)
# I(Y;t|t0)=H(Y,t0)+H(t,t0)-H(Y,t,t0)-H(t0)
print('I',H([0,2])+H([1,2])-H([0,1,2])-H([2]))
# PPI reverse
for n in [200]:
    VZ=0.25; VZT=1.0; VT=0.25
    print('gold var',VZ/n,'PPI N->inf',VZT/n,'ratio',VZT/VZ)
# lambda* in main example
pi,s,f=0.2,0.9,0.05; n,N=200,20000
EZ=pi; ET=pi*s+(1-pi)*f; EZT=pi*s
VZ=EZ*(1-EZ); VT=ET*(1-ET); C=EZT-EZ*ET
VZmT=VZ+VT-2*C
print('VT',VT,'Cov',C,'Var(Z-T)',VZmT)
v1=VT/N+VZmT/n; print('PPI sd',math.sqrt(v1),'equiv gold',VZ/v1)
lam=N/(N+n)*C/VT
vl=(VZ-2*lam*C+lam**2*VT)/n+lam**2*VT/N
print('lambda*',lam,'sd',math.sqrt(vl),'equiv gold',VZ/vl)
# reverse example with lambda*: Cov(Z,1-Z)=-.25, VT=.25 -> lambda*=-N/(N+n)
lam=-N/(N+n); vl=(0.25-2*lam*(-0.25)+lam**2*0.25)/n+lam**2*0.25/N
print('reverse lambda*',lam,'var',vl,'gold',0.25/n)
# exercise 47.5 reader
s,f=0.8,0.1; ET=pi*s+(1-pi)*f; VT=ET*(1-ET); C=pi*s-pi*ET; VZmT=VZ+VT-2*C
v1=VT/N+VZmT/n; lam=N/(N+n)*C/VT; vl=(VZ-2*lam*C+lam**2*VT)/n+lam**2*VT/N
print('ex47.5 VZmT',VZmT,'sd',math.sqrt(v1),'eq',VZ/v1,'lam*',lam,'sd lam',math.sqrt(vl),'eq',VZ/vl)
# C-47-04：干净编辑与自然观察组可区分的反例（U~Bern(.5)，Z=U，A=U）
edited=[(1,0)]  # Z=0 的单元 (U=0) 干净地改成 Z=1，A 不是 Z 的后代，保持 0
natural=[(1,1)] # 自然观察到 Z=1 的单元，A=U=1
print('edited A values',set(a for _,a in edited),'natural Z=1 A values',set(a for _,a in natural))
