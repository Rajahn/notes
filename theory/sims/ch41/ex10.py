from fractions import Fraction as F
import itertools
# hypotheses (b,p) with prior; Y=S if b or p else B; costs c(S,B)=3,c(B,S)=1
PB=F(1,2); PP0=F(1,6); PP1=F(0)  # p only when b=0 (as in ch1 data)
H={(1,0):PB,(0,1):(1-PB)*PP0,(0,0):(1-PB)*(1-PP0)}
Y=lambda h:'S' if (h[0] or h[1]) else 'B'
def bayes(hs):
    t=sum(H[h] for h in hs); pS=sum(H[h] for h in hs if Y(h)=='S')/t
    return min(1-pS,3*pS)
def V(hs,avail,costs,human):
    best=bayes(hs); act='stop'
    t=sum(H[h] for h in hs)
    if human is not None and human<best: best,act=human,'human'
    for j in avail:
        c=costs[j]
        for v in (0,1):
            part=[h for h in hs if h[j]==v]
            if part: c+=sum(H[h] for h in part)/t*V(part,[k for k in avail if k!=j],costs,human)[0]
        if c<best: best,act=c,'read'+'bp'[j]
    return best,act
for costs,human in [({0:F(1,20),1:F(1,5)},F(3,10)),({0:F(1,20),1:F(1,5)},None),({0:F(3,10),1:F(1,5)},F(3,10))]:
    hs=list(H)
    print(costs,human,V(hs,[0,1],costs,human), "bayes now",bayes(hs))
    # after b=0
    print(" after b=0", V([(0,1),(0,0)],[1],costs,human), bayes([(0,1),(0,0)]))
