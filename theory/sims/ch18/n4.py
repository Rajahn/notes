print("== kappa, readers A/B")
pb=0.5; D1,D0=2.4,0.4
for name,sens,spec in [("A",0.96,0.94),("B",0.94,0.96)]:
    po=pb*sens+(1-pb)*spec
    r1=pb*sens+(1-pb)*(1-spec)
    pe=pb*r1+(1-pb)*(1-r1)
    k=(po-pe)/(1-pe)
    reg=pb*(1-sens)*D1+(1-pb)*(1-spec)*D0
    print(name,"po",po,"read1",r1,"pe",pe,"kappa",round(k,4),"regret",round(reg,4),"total",round(0.30+reg,4))
print("== three-valued confusion")
d=0.3
M1={'1':0.88,'0':0.04,'?':0.08}; M0={'1':0.06,'0':0.86,'?':0.08}
reg=pb*(M1['0']*D1+M1['?']*d)+(1-pb)*(M0['1']*D0+M0['?']*d)
print("regret",reg,"total",0.30+reg,"manual rate",pb*M1['?']+(1-pb)*M0['?'])
# verdict error rate (0-1) under this: compute P(verdict wrong) where manual gives correct reading then rule
pS1,pS0=0.85,0.15
# verdict when reading 1 -> S, 0 -> B
def werr(read,b):
    pS = pS1 if b==1 else pS0
    return (1-pS) if read=='1' else pS
err=0
for b,M,p in [(1,M1,pb),(0,M0,pb)]:
    for r,pr in M.items():
        rr = r if r!='?' else str(b)
        err+=p*pr*werr(rr,b)
print("verdict 0-1 error", err, "perfect", pb*(1-pS1)+pb*pS0)
print("== mixing")
lam=0.6; print(lam*0.95+(1-lam)*0.80)
# what fraction of identical inputs get different verdicts: P(old read != new read) = 0.23 (ch6, independent errors)
print("== ordering")
cb,cp=1,5; Pb1=0.5; Pp1=1/6
print("b then p", cb+(1-Pb1)*cp, "p then b", cp+(1-Pp1)*cb, "ratios", cb/Pb1, cp/Pp1)
# with a first: P(a=1)=6/8
pa=6/8
print("total expected with a first", pa*(cb+(1-Pb1)*cp), "read all", cb+cp)
print("== value of read for p in (1,0) group")
pp=1/3
no_read=min((1-pp)*1, pp*3); print("no read", no_read)
sens,spec=0.9,0.95
r1=pp*sens+(1-pp)*(1-spec); post1=pp*sens/r1; post0=pp*(1-sens)/(1-r1)
c1=min((1-post1)*1, post1*3); c0=min((1-post0)*1, post0*3)
exp_c=r1*c1+(1-r1)*c0
print("P(read1)",r1,"post1",post1,"post0",post0,"c1",c1,"c0",c0,"exp",exp_c,"value",no_read-exp_c)
print("perfect value", no_read-0)
# latency
print("latency seq", 1.5+0.5*1.5)
# anchor costs
print(400*6*0.01, 50000*6*0.01)
