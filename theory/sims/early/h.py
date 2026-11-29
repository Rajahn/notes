def run(sens,fpr,pb=0.5,cost=(1,1)):
    # cost=(c(B,S), c(S,B))
    cBS,cSB=cost
    e=0; marg=0
    for b,p in [(1,pb),(0,1-pb)]:
        pS=0.85 if b else 0.15
        r1=sens if b else fpr
        marg+=p*r1
        e+=p*(r1*(1-pS)*cBS+(1-r1)*pS*cSB)
    return e,marg
for name,(s,f) in {'perfect':(1,0),'old':(0.95,0.05),'new':(0.90,0.12),'new2':(0.80,0.20)}.items():
    print(name, run(s,f), run(s,f,cost=(1,3)))
# decision flip rate on anchor set of 400: old vs new reader disagreement if independent errors given b? 
# assume readers' errors independent given true b
sO,fO,sN,fN=0.95,0.05,0.90,0.12
dis=0.5*(sO*(1-sN)+(1-sO)*sN)+0.5*(fO*(1-fN)+(1-fO)*fN)
print("disagree rate",dis, "of 400:",400*dis)
# anchor-set agreement with gold
print("acc old",0.5*sO+0.5*(1-fO),"acc new",0.5*sN+0.5*(1-fN))
# unknown rate control chart
import math
p0=0.03;m=400;s=math.sqrt(p0*(1-p0)/m);print("unk band",p0-3*s,p0+3*s)
