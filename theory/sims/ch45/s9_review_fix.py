# 审读修订（C-45-01—C-45-07）新增数字的核对：102 次总分查询恢复标签、误差预算第四项、参考一致率基准、重跑不一致率、盲审下的相关错误
import math, numpy as np
from scipy.stats import beta, norm
def U(k,n,a): return 1-a**(1/n) if k==0 else beta.ppf(1-a,k+1,n-k)
# C-45-01: label recovery via 101 total-score queries
rng=np.random.default_rng(0)
n=100; Y=rng.integers(0,2,n)
K0=Y.sum()
rec=[]
for i in range(n):
    pred=np.zeros(n,int); pred[i]=1
    Ki=(pred!=Y).sum(); assert Ki==K0+1-2*Y[i]
    rec.append((K0+1-Ki)//2)
assert (np.array(rec)==Y).all(); print('recovered all labels with',1+n,'queries')
for a,name in [(0.05/(102*102),'d/(jk)'),(0.05/(3*102*102),'d/(3jk)'),(0.05/(3*102),'d/(3j)')]:
    print(name, a, 'U(0,100)=',U(0,100,a))
# C-45-02: budget terms
d=0.05
t=[U(120,1000,d/3),U(6,300,d/3),U(3,400,d/3)]
print('three terms',t,sum(t))
print('observed', 120/1000,6/300,3/400, 'margins',[x-y for x,y in zip(t,[.12,.02,.0075])])
t4=[U(120,1000,d/4),U(6,300,d/4),U(3,400,d/4)]
print('delta/4 terms',t4,sum(t4))
for k,m in [(0,200),(1,200),(2,300),(0,100),(1,100)]:
    print('audit',k,m,U(k,m,d/4), 'total', sum(t4)+U(k,m,d/4))
print('ex45.9', U(24,1200,d/3), t[0]+U(24,1200,d/3)+t[2])
# C-45-03
print('agree',1-0.07,'acc',1-0.14,'after fix agree',1.0,'acc',0.93)
# C-45-04: example
pA,pB=0.88,0.89
print('rerun disagreement A',2*pA*(1-pA))
Pp=(1-pA)*pB; Pm=pA*(1-pB); mu=Pp-Pm; var=Pp+Pm-mu**2
for n in [20000,10000,40000]:
    se=math.sqrt(var/n); print(n,'mean',mu,'sd',math.sqrt(var),'se',se,'z',mu/se)
# C-45-05: correlated errors despite blind review
amb=0.1; ew=0.6; clr=0.9; es=0.05
A=1-(amb*ew+clr*es); ar=1-amb*ew
agree=amb*(ew*ew+(1-ew)*(1-ew))+clr*(1-es)
print('A',A,'a_r',ar,'agree',agree,'diff',agree-A,'formula',(1-ar)*(1-2*A),'formula agree',A+(1-ar)*(1-2*A))
print('both wrong',amb*ew*ew,'P(h wrong)*P(r wrong)',(1-A)*(1-ar))
# C-45-07 example: top class 90%
