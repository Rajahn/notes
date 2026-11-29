from math import *
import numpy as np
from scipy import stats
# 4.1 union bound
m=500
for k in [1,20,1000]:
    print('k',k, sqrt(log(k/0.05)/(2*m)))
# selection optimism: 20 candidates true 0.2 on 500 selection cases, independent
rng=np.random.default_rng(0)
mins=rng.binomial(500,0.2,size=(200000,20)).min(axis=1)/500
print('E min', mins.mean(), 'P(min<=0.17)', (mins<=0.17).mean())
# 4.2 holdout 34/400
m=400; e=34; p=e/m
print('phat',p)
print('hoeff two-sided', sqrt(log(2/0.05)/(2*m)), 'one-sided', sqrt(log(1/0.05)/(2*m)))
z=stats.norm.ppf(0.975); print('z',z)
def wilson(e,m,z=1.959964):
    p=e/m; c=(p+z*z/(2*m))/(1+z*z/m); h=z/(1+z*z/m)*sqrt(p*(1-p)/m+z*z/(4*m*m)); return c-h,c+h,c,h
print('wilson',wilson(34,400))
cp=(stats.beta.ppf(0.025,e,m-e+1), stats.beta.ppf(0.975,e+1,m-e)); print('CP',cp)
print('normal', p-z*sqrt(p*(1-p)/m), p+z*sqrt(p*(1-p)/m), z*sqrt(p*(1-p)/m))
# cost: 8 cases cost 3, 26 cost 1
costs=np.array([3]*8+[1]*26+[0]*366); mu=costs.mean(); sd=costs.std(ddof=1)
print('cost mean',mu,'sd',sd,'normal hw', z*sd/sqrt(400), 'hoeff C=3 two-sided', 3*sqrt(log(40)/800))
# test set size
for eps in [0.05,0.03,0.02,0.01]:
    print('eps',eps,'hoeff', log(2/0.05)/(2*eps**2), 'normal p=.1', z*z*0.1*0.9/eps**2, 'p=.5',z*z*0.25/eps**2)
# zero errors
for mm in [100,300,1000]:
    print('zero err',mm, 1-0.05**(1/mm), 3/mm)
