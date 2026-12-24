# (1) sequential reading per fact with barriers net=+2 / -2 (LR 81 >= 20), exact by gambler's ruin and check by simulation
# (2) common-mode error: fraction c of false facts on which every reading is positive
import random, math
random.seed(7)
a,b=.9,.1
up=1/(1+((1-a)/a)**2); dur=(2*up-2*(1-up))/(2*a-1)
print("per true fact: P(proven)=%.4f mean readings=%.3f"%(up,dur))
for m in (2,3,4,5): print(m,"P(M|all true)=%.4f"%up**m,"P(M|one false)=%.4f"%((1-up)*up**(m-1)),"mean readings <=%.2f"%(m*dur))
def sim(m,truths,N=200000,c=0.0,b_=None):
    M=0;R=0
    for _ in range(N):
        net=[0]*m; stuck=[(not t) and random.random()<c for t in truths]
        while True:
            open_=[i for i in range(m) if net[i]<2]
            if not open_: M+=1;break
            i=min(open_,key=lambda j:net[j]); R+=1
            if truths[i]: pos=random.random()<a
            else: pos=stuck[i] or random.random()<(b if b_ is None else b_)
            net[i]+=1 if pos else -1
            if net[i]<=-2: break
    return M/N,R/N
print("sim m=4 all true",sim(4,[1,1,1,1])," one false",sim(4,[0,1,1,1]))
# common mode: marginal FPR stays .1, share c persistent
for c in (.02,.05,.08):
    b_=(b-c)/(1-c)
    row=[]
    for n in (1,2,3,5,10):
        pt=a**n; pf=c+(1-c)*b_**n
        row.append("n=%d true LR %.1f (naive %.0f)"%(n,pt/pf,(a/b)**n))
    print("c=%.2f residual FPR %.4f:"%(c,b_),"; ".join(row),"; one-fact false proof rate naive barrier: %.4f"%sim(1,[0],c=c,b_=b_)[0])
