def deltas(pS1,pS0,cSB,cBS=1):
    D1 = pS1*cSB - (1-pS1)*cBS
    D0 = (1-pS0)*cBS - pS0*cSB
    return D1,D0
for cSB in [1,3,5]:
    D1,D0=deltas(0.85,0.15,cSB)
    t=D0/(D0+D1)
    crit=D0*D1/(D0+D1)
    for d in [0.2,0.3]:
        ty=max(1-d/D0,t); tn=min(d/D1,t)
        print(cSB,"D1",round(D1,4),"D0",round(D0,4),"t*",round(t,4),"crit",round(crit,4),"d",d,"tyes",round(ty,4),"tno",round(tn,4))
print("cSB at D0=0:",0.85/0.15)
print("det",deltas(1,0,3))
print("8case",deltas(2/3,1/3,3))
# perfect reading inherent cost
print("inherent", 0.5*0.15*1+0.5*0.15*3)
