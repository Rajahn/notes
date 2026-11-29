import json, math
exec(open('emfun.py').read())
D=json.load(open('B.json'))
pi,al,be,h=em(D,3)
best=sum(max(s,c-s) for p,c,s in D); print("best per pattern",best)
# cost decisions
for thr in [0.5,0.25]:
    cost=0; nS=0
    for p,c,s in D:
        q=post(p,pi,al)
        if q>thr: cost+= (c-s)*1; nS+=c
        else: cost+= s*3
    print("thr",thr,"cost",cost,cost/1000,"predS",nS)
# oracle per pattern cost
cost=sum(min((c-s)*1, s*3) for p,c,s in D); print("best cost",cost)
for p,c,s in D:
    q=post(p,pi,al); print(p,c,s,round(q,3),round(s/c,3), "S" if q>0.25 else "B")
# MV hard labels cost (ties->B)
cost=0
for p,c,s in D:
    sm=sum(p)
    cost += (c-s) if sm>0 else s*3
print("MV ties B cost",cost)
# Clopper-Pearson for 5/5 and 7/10
from scipy.stats import beta
for k,nn in [(5,5),(7,10),(3,4),(6,8),(8,10),(2,3)]:
    lo=beta.ppf(0.025,k,nn-k+1) if k>0 else 0; hi=beta.ppf(0.975,k+1,nn-k) if k<nn else 1
    print(k,nn,round(lo,3),round(hi,3))
