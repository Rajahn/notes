# 36.2-36.4: world with b, p roots, p -> q, Y | b,p (ch27 eta table), in-time cases only
from fractions import Fraction as F
from itertools import product, permutations
Pb=F(1,2); Pp=F(1,6)
q1={1:F(9,10),0:F(6,100)}
eta={(1,0):F(85,100),(1,1):F(95,100),(0,1):F(90,100),(0,0):F(15,100)}
def joint():
    d={}
    for b,p,q in product([0,1],repeat=3):
        pr=(Pb if b else 1-Pb)*(Pp if p else 1-Pp)*(q1[p] if q else 1-q1[p])
        d[(b,p,q)]=pr
    return d
J=joint()
print("P(q=1)",sum(v for k,v in J.items() if k[2]==1))
def PS_given(cond):
    num=sum(v*eta[(k[0],k[1])] for k,v in J.items() if cond(k)); den=sum(v for k,v in J.items() if cond(k))
    return num/den, den
for qq in [0,1]:
    r,_=PS_given(lambda k:k[2]==qq); print("P(S|q=%d)="%qq, float(r))
print("P(p=1|q=1)",float(sum(v for k,v in J.items() if k[1]==1 and k[2]==1)/F(1,5)))
print("P(p=1|q=0)",float(sum(v for k,v in J.items() if k[1]==1 and k[2]==0)/F(4,5)))
# causal effects
ace_p=sum((Pb if b else 1-Pb)*(eta[(b,1)]-eta[(b,0)]) for b in [0,1]); print("ACE p",ace_p,float(ace_p))
# do(q): Y mechanism has no q -> 0
# cost: c(S,B)=3 (true S predicted B), c(B,S)=1
def risk(rule):
    r=0
    for k,v in J.items():
        pred=rule(*k)
        if pred=='S': r+=v*(1-eta[(k[0],k[1])])*1
        else: r+=v*eta[(k[0],k[1])]*3
    return r
wu=lambda b,p,q:'S' if (b or p) else 'B'
geng=lambda b,p,q:'S' if (b or q) else 'B'
print("risk wu",float(risk(wu)),"geng",float(risk(geng)))
# best predictor without p: E[Y_S|b,q]
for b,q in product([0,1],repeat=2):
    r,_=PS_given(lambda k:k[0]==b and k[2]==q); print("eta(b=%d,q=%d)"%(b,q),float(r))
# MR_q(geng): replace q by independent draw from marginal
Pq=F(1,5)
def risk_switch(rule,j):
    r=0
    for k,v in J.items():
        for val in [0,1]:
            pv = (Pq if val else 1-Pq) if j==2 else ((Pp if val else 1-Pp) if j==1 else (Pb if val else 1-Pb))
            kk=list(k); kk[j]=val
            pred=rule(*kk)
            e=eta[(k[0],k[1])]
            r+=v*pv*((1-e) if pred=='S' else 3*e)
    return r
for name,rule in [('wu',wu),('geng',geng)]:
    for j,nm in enumerate('bpq'):
        print(name,'MR_'+nm, float(risk_switch(rule,j)/risk(rule)))
# observational difference in S given q
