from fractions import Fraction as F
from math import comb, exp
print("== 18.4 thresholds")
def deltas(pS1,pS0,cSB,cBS=1):
    D1 = pS1*cSB - (1-pS1)*cBS   # read 0 (->B) vs read1 (->S) when b=1
    D0 = pS0*cBS - (1-pS0)*cSB   # read 1 (->S) vs read 0 when b=0 : E[c(Y,S)-c(Y,B)|b=0]
    return D1,D0
for cSB in [1,3,5]:
    D1,D0=deltas(0.85,0.15,cSB)
    t=D0/(D0+D1) if D0>0 else None
    for d in [0.2,0.3]:
        crit=D0*D1/(D0+D1) if D0>0 else None
        ty=max(1-d/D0,t) if D0>0 else None
        tn=min(d/D1,t) if D0>0 else None
        print(cSB,"D1",round(D1,4),"D0",round(D0,4),"t*",t and round(t,4),"d",d,"crit",crit and round(crit,4),"tyes",ty and round(ty,4),"tno",tn and round(tn,4))
print("Delta0 zero at cSB=",0.85/0.15)
# deterministic simplification
print("det:",deltas(1,0,3))
# 8-case proportions with rule jia
D1,D0=deltas(2/3,1/3,3); print("8case",D1,D0)
print("== 200 cases")
groups=[(0.1,0.15,60,9),(0.3,0.35,40,14),(0.5,0.50,20,10),(0.7,0.60,30,18),(0.9,0.76,50,38)]
D1,D0=2.4,0.4
def cost(useq, ty, tn, d, tiebreak='read'):
    tot=0; man=0; detail=[]
    for raw,cal,n,r in groups:
        q = raw if useq=='raw' else cal
        if q>=ty: c=(n-r)*D0; act='1'
        elif q<=tn: c=r*D1; act='0'
        else: c=n*d; act='?'; man+=n
        tot+=c; detail.append((q,act,round(c,2)))
    return round(tot,3), round(tot/200,4), man, detail
print("binary t*=1/7 cal", cost('cal',1/7,1/7-1e-9,0))
print("binary t*=1/7 raw", cost('raw',1/7,1/7-1e-9,0))
for d in [0.2,0.3]:
    ty=1-d/D0; tn=d/D1
    print("d",d,ty,tn,"cal",cost('cal',ty,tn,d),"raw",cost('raw',ty,tn,d))
# best action per group cal d=0.3
for raw,cal,n,r in groups:
    print(cal, "read1",(n-r)*D0,"read0",r*D1,"unk",n*0.3,"unk0.2",n*0.2)
# default threshold 0.5 binary on raw and on 0.25 (ch7 val)
print("binary 0.5 raw", cost('raw',0.5,0.5-1e-9,0))
print("binary 0.25 raw", cost('raw',0.25,0.25-1e-9,0))
print("implied ratio for tau 0.5:",(1-0.5)/0.5, "for 1/7:", (1-1/7)/(1/7))
