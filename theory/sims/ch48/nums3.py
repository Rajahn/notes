# 审读修订（C-48-01—C-48-05）：配对均值与区间、符号翻转在不对称代价下的反例、零世界风险、MDE 与功效
import numpy as np, math, itertools
from scipy.stats import norm, binomtest
D=np.array([3]*30+[1]*20+[-3]*14+[-1]*22+[0]*(1500-86),float)
m=D.mean(); sd=D.std(ddof=1); se=sd/math.sqrt(1500)
print('mean',m,'sd',sd,'se',se,'CI',m-1.96*se,m+1.96*se,'p',2*(1-norm.cdf(m/se)))
# sign flip Monte Carlo
rng=np.random.default_rng(1)
nz=D[D!=0]; obs=nz.sum(); R=200000
sims=(rng.choice([-1,1],(R,len(nz)))*np.abs(nz)).sum(1)
print('signflip p two-sided',np.mean(np.abs(sims)>=abs(obs)-1e-9))
print('mcnemar',binomtest(50,86,0.5).pvalue)
# counterexample asymmetric mean zero
print('P(all -1)',(3/4)**6,'signflip p',2/64)
# exact rejection prob of two-sided sign flip at .05 with n=6 iid D in {+3 w.p.1/4,-1 w.p.3/4}
rej=0
for k in range(7):  # number of +3
    vals=[3]*k+[-1]*(6-k); obs=sum(vals)
    cnt=0
    for s in itertools.product([-1,1],repeat=6):
        if abs(sum(a*b for a,b in zip(s,vals)))>=abs(obs)-1e-9: cnt+=1
    p=cnt/64
    prob=math.comb(6,k)*(1/4)**k*(3/4)**(6-k)
    if p<=0.05: rej+=prob
    print(k,obs,p,prob)
print('total rejection prob',rej)
# C-48-03 risks
for pS in [0.5,0.25]:
    print('P(S)',pS,'always S risk',(1-pS)*1,'always B risk',pS*3)
# MDE and power
s=0.54/math.sqrt(1500); print('se',s,'MDE',2.8*s)
for dlt in [0.04,0.03,0.02]: print(dlt,'power',1-norm.cdf(1.96-dlt/s))
