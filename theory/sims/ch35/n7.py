import numpy as np
from scipy.stats import binom
from scipy.optimize import brentq
# IV
n=1000
types={'AT':(0.1,0.20,0.20),'C':(0.6,0.15,0.10),'NT':(0.3,0.06,0.06)}  # share, Y0, Y1
yz1=sum(s*(y1 if t in('AT','C') else y0) for t,(s,y0,y1) in types.items())
yz0=sum(s*(y1 if t=='AT' else y0) for t,(s,y0,y1) in types.items())
d1=0.7; d0=0.1
print("Y|Z=1",yz1,"Y|Z=0",yz0,"ITT",yz1-yz0,"Wald",(yz1-yz0)/(d1-d0))
# as treated
apD1=n*0.1*0.2+n*0.6*0.10+n*0.1*0.2; nD1=n*0.7+n*0.1
apD0=n*0.3*0.06+n*0.6*0.15+n*0.3*0.06; nD0=n*0.3+n*0.9
print("as-treated",apD1/nD1,apD0/nD0,apD1/nD1-apD0/nD0, apD1,nD1,apD0,nD0)
# Rosenbaum
D=40;t=28
for G in [1,1.5,2,2.5,3]:
    p=G/(1+G); print("Gamma",G,"p+",round(p,4),"pval upper",binom.sf(t-1,D,p))
f=lambda G: binom.sf(t-1,D,G/(1+G))-0.05
Gs=brentq(f,1,3); print("Gamma*",Gs)
# fine grid
for G in np.arange(1.3,1.6,0.05): print(round(G,2), binom.sf(t-1,D,G/(1+G)))
# E-value one line example: RR=2
RR=2; print("E-value RR=2", RR+np.sqrt(RR*(RR-1)))
