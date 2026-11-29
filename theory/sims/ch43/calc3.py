from math import log, sqrt, perm, factorial
from fractions import Fraction as F
# feedback bits, corollary 5.2: margin sqrt((K ln V + ln(2K/delta))/(2n))
def margin(K,V,n,delta=0.05):
    return sqrt((K*log(V)+log(2*K/delta))/(2*n))
# OPRO-like: T=50 steps, 8 candidates/step, n=100 dev, scores at 1/n
print("OPRO-like n=100:",margin(400,101,100))
print("OPRO-like n=1000:",margin(400,1001,1000))
# accept-only: per step V=9 answers (which of 8 accepted or none), K=50
print("accept-only n=1000:",margin(50,9,1000))
print("accept-only n=5000:",margin(50,9,5000))
print("nonadaptive 400 fixed n=1000:",sqrt(log(2*400/0.05)/2000))
print("bits OPRO n=100:",400*log(101,2))
# leakage world
pb=F(1,2); pp=F(1,6)
eta={(1,0):F(85,100),(1,1):F(85,100),(0,1):F(9,10),(0,0):F(0)}
def c(y,yh):
    if y==yh: return 0
    if y=='S' and yh=='B': return 3
    return 1
cells={}
for b in (0,1):
    for p in (0,1):
        cells[(b,p)]=(pb if b else 1-pb)*(pp if p else 1-pp)
def risk(reader, rule):
    R=0
    for (b,p),w in cells.items():
        bh=reader(b,p)
        yh=rule(bh,p)
        e=eta[(b,p)]
        R+=w*(e*c('S',yh)+(1-e)*c('B',yh))
    return R
jia=lambda bh,p: 'S' if bh else 'B'
wu=lambda bh,p: 'S' if (bh or p) else 'B'
print("PrS|b=0:", sum(cells[(0,p)]*eta[(0,p)] for p in (0,1))/F(1,2))
print("PrS|b=1:", sum(cells[(1,p)]*eta[(1,p)] for p in (0,1))/F(1,2))
print("PrS:", sum(cells[k]*eta[k] for k in cells))
print("jia true b:",risk(lambda b,p:b,jia))
print("jia b|p reader:",risk(lambda b,p:b|p,jia), float(risk(lambda b,p:b|p,jia)))
print("wu true facts:",risk(lambda b,p:b,wu))
# Bayes on b only
for b in (0,1):
    e=sum(cells[(b,p)]*eta[(b,p)] for p in (0,1))/F(1,2)
    print(b,{yh:e*c('S',yh)+(1-e)*c('B',yh) for yh in 'SB'})
# Bayes on (b,p)
RB=0
for k,w in cells.items():
    e=eta[k]; RB+=w*min(e*c('S',yh)+(1-e)*c('B',yh) for yh in 'SBO')
print("Bayes (b,p):",RB)
print("misread prob:",cells[(0,1)], "predicted excess by 18.5:", cells[(0,1)]*F(2,5))
# Delta0 under b-only world
e0=F(15,100); print("Delta0:", e0*(0-3)+(1-e0)*1, "Delta1:", F(85,100)*3-F(15,100))
# reader R2: says 1 on all S and on fraction f of B such that P(bh=1)=7/12
PS=F(1,2); f=(F(7,12)-PS)/(1-PS); print("R2 fraction of B read as 1:",f)
# R2 agreement with b: P(bh != b)
# S cases: b=1 S: 1/2*0.85=0.425 -> bh=1 agree ; b=0,p=1,S: 1/12*0.9=0.075 -> bh=1 disagree
# B cases: b=1 B: 0.075 -> bh=1 w.p. f agree else disagree ; b=0 B: 1/12*0.1 + 5/12 = 0.425 -> bh=1 w.p. f disagree
dis = F(75,1000) + F(75,1000)*(1-f) + F(425,1000)*f
print("R2 disagreement with b:",dis,float(dis))
# 8 cases
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
rjia=lambda a,b:'O' if not a else ('S' if b else 'B')
print("jia cost true:",F(sum(c(y,rjia(a,b)) for a,b,y in cases),8))
leaked=[(a,(0 if i==2 else 1 if i==5 else b),y) for i,(a,b,y) in enumerate(cases)]
print("jia cost leaked:",F(sum(c(y,rjia(a,b)) for a,b,y in leaked),8))
# composed hypothesis space bound
n=500;d=0.05
for V in [1,200,5000]:
    H=81*V
    print("V=%d margin %.4f"%(V,sqrt(log(H/d)/(2*n))))
print(perm(40,4), factorial(4), perm(40,8))
