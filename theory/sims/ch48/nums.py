import numpy as np
from scipy import stats
N=stats.norm
z=N.ppf(0.975)
print('z',z)
# 命题 48.1 显著性筛选：s=1.8, true Delta
s=1.8
for Delta in [0.5,1.0,1.5,2.0,3.0,4.1]:
    a=z-Delta/s; power=1-N.cdf(a); m=Delta+s*N.pdf(a)/(1-N.cdf(a))
    print(f'Delta={Delta} a={a:.3f} power={power:.3f} E[D|sig]={m:.3f} ratio={m/Delta:.2f}')
# simulate check
rng=np.random.default_rng(1); D=rng.normal(1.5,1.8,2_000_000); sel=D>z*s
print('sim check', sel.mean(), D[sel].mean())
print('P obs 4.1/1.8 z1=',4.1/1.8, 'two-sided p=',2*(1-N.cdf(4.1/1.8)))
# 命题 48.6 复现
for z1 in [1.96, 4.1/1.8, 2.807, 3.29]:
    for r in [1,2,4]:
        plug=N.cdf(np.sqrt(r)*z1-z); pred=N.cdf((z1-z/np.sqrt(r))/np.sqrt(1+1/r))
        print(f'z1={z1:.3f} r={r} plug={plug:.3f} pred={pred:.3f}')
print('p for z1=2.807', 2*(1-N.cdf(2.807)))
# 用 48.1 修正后：若真效应 1.5，复现（同样本量）的功效
print('power at 1.5, same s', 1-N.cdf(z-1.5/1.8))
# 实验：1500 测试
n=1500; D=np.array([3]*30+[1]*20+[-3]*14+[-1]*22+[0]*(1500-86))
m=D.mean(); v=D.var(ddof=1); se=np.sqrt(v/n)
print('mean',m,'var',v,'se',se,'CI',m-z*se,m+z*se, 'z',m/se,'p2',2*(1-N.cdf(m/se)))
print('accuracy diff', (50-36)/1500, 'sign p', 2*stats.binom.cdf(36,86,0.5))
# bootstrap check
rng=np.random.default_rng(2); B=20000
bs=np.array([rng.choice(D,n).mean() for _ in range(B)]); print('boot CI', np.percentile(bs,[2.5,97.5]))
# 置换(符号翻转)检验
flip=rng.choice([-1,1],size=(20000,86)); nz=D[D!=0]
perm=(flip*nz).sum(1)/n; print('sign-flip p', np.mean(np.abs(perm)>=abs(m)-1e-12))
# 样本量规划
sdD=0.54
for Dl in [0.03,0.04]:
    print('plan n', Dl, ((z+N.ppf(0.8))*sdD/Dl)**2)
# pilot sd: if disagreement 6%, D in {+-3,+-1}: E D^2
# DP: Laplace 2/gamma
for g in [0.5,1.0]:
    b=2/g; print('gamma',g,'scale',b,'sd',np.sqrt(2)*b, 'P(|Z|>5)',np.exp(-5/b))
