from scipy import stats
import numpy as np
for (a,b) in [(2,3),(13,29),(3,2),(1+12,1+28)]:
    d=stats.beta(a,b); print((a,b),"mean",d.mean(),"CI95",d.ppf(0.025),d.ppf(0.975),"P(>0.25)",1-d.cdf(0.25),"mode",(a-1)/(a+b-2))
# Clopper-Pearson 12/40
k,n=12,40
lo=stats.beta.ppf(0.025,k,n-k+1); hi=stats.beta.ppf(0.975,k+1,n-k); print("CP",lo,hi)
# Wald
p=k/n; se=np.sqrt(p*(1-p)/n); print("Wald",p-1.96*se,p+1.96*se)
# 1 of 3
k,n=1,3
print("CP 1/3",stats.beta.ppf(0.025,k,n-k+1),stats.beta.ppf(0.975,k+1,n-k))
# prior Beta(1,1), group (1,1): 2 of 3 S
d=stats.beta(3,2); print("(1,1) group",d.mean(),d.ppf(0.025),d.ppf(0.975))
# prior Beta(2,6)
for (a0,b0) in [(2,6)]:
  for k,n in [(1,3),(12,40)]:
    d=stats.beta(a0+k,b0+n-k); print("prior",(a0,b0),k,n,d.mean(),d.ppf(0.025),d.ppf(0.975),1-d.cdf(0.25))
