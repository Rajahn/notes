from math import comb, sqrt
from scipy import stats
N=40;n1=20;K=12  # total appeals
t_obs=3
tot=comb(40,20)
pmf={k:comb(K,k)*comb(N-K,n1-k)/tot for k in range(0,13)}
p_low=sum(v for k,v in pmf.items() if k<=t_obs)
print("pmf", {k:round(v,4) for k,v in pmf.items()})
print("one-sided P(X<=3)",p_low)
p2=sum(v for k,v in pmf.items() if v<=pmf[t_obs]+1e-12)
print("two-sided (prob<=obs)",p2, "two-sided doubling", 2*p_low)
print(stats.fisher_exact([[3,17],[9,11]]))
print(stats.fisher_exact([[3,17],[9,11]],alternative='less'))
# number of assignments
print("C(40,20)",tot)
# Neyman
p1=3/20;p0=9/20
s1=p1*(1-p1)*20/19; s0=p0*(1-p0)*20/19
V=s1/20+s0/20; se=sqrt(V)
print("tau",p1-p0,"s1",s1,"s0",s0,"V",V,"se",se,"CI",p1-p0-1.96*se,p1-p0+1.96*se)
# test statistic difference in means equivalence: tau_hat = X/20 - (12-X)/20 = (2X-12)/20
print("tau for X=3:", (2*3-12)/20)
