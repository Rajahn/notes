import math
from math import comb, log, sqrt
# 1 break-even precision for payoff +1 / -20 / -2 and number of clean new M rulings for 95% certification
for loss in (20,2):
    e=1/(1+loss); n=math.ceil(log(0.05)/log(1-e)); print('loss',loss,'break-even error',round(e,4),'clean rulings needed (95%)',n, 'share of 290 M', round(n/290,3))
def cp_upper(k,n,a=0.05):
    lo,hi=0,1
    for _ in range(200):
        m=(lo+hi)/2
        p=sum(comb(n,i)*m**i*(1-m)**(n-i) for i in range(k+1))
        if p>a: lo=m
        else: hi=m
    return lo
for k in (0,1,2,3):
    n=k+1
    while cp_upper(k,n)>1/21: n+=1
    print('false N',k,'needs total new M rulings',n)
# 2 one sided exact sign test: min wins given losses, at alpha
def sign_p(w,l): 
    n=w+l; return sum(comb(n,i) for i in range(w,n+1))/2**n
for a in (0.05,0.05/20,0.05/50,0.05/200):
    out=[]
    for l in (0,2,5,10):
        w=l
        while sign_p(w,l)>a: w+=1
        out.append((l,w,round((w-l)/290*100,1)))
    print('alpha',a,'(losses, wins needed, net recall gain pp on 290 M)',out)
# 3 shrinkage
for v,t in ((.202,.079),(.290,.130),(.147,.112)): print('kept',round(t/v,3),'gap',round(v-t,3))
# 4 MIPRO diff in diff: (train_opt-train_0)-(test_opt-test_0)
d={'ScoNe':(74.6,79.4,57.0,69.1),'HotPotQA':(49.0,46.4,35.4,36.1),'HoVer':(44.7,39.0,30.2,25.3),'HotCond':(28.4,23.3,13.8,6),'Iris':(98.4,88.6,46.4,40.9),'IrisTypo':(69.1,68.7,34.7,32),'Heart':(75.2,74.2,23.3,26.8)}
for k,(a,b,c,e) in d.items(): print(k,'train gain',round(a-c,1),'test gain',round(b-e,1),'diff',round((a-c)-(b-e),1))
# 5 REUSE threshold: delta_{t,p}=alpha*w_t*v_p/(C(t-1,p)*K^(p+1)); min gain ~ sqrt(2 d ln(2/delta)/n)
def reuse(n,d,t,p,K=1,alpha=0.05):
    w=1/(t*(t+1)); v=1/((p+1)*(p+2)); delta=alpha*w*v/(comb(t-1,p)*K**(p+1)); return sqrt(2*d*log(2/delta)/n)
for n in (300,1000):
    print('REUSE n',n,[(t,p,round(100*reuse(n,.10,t,p),1)) for t,p in ((1,0),(10,2),(30,3))])
# 6 best-of-k null for recall on 290 M, paired discordance d
import random
random.seed(1)
def null(n,d,k,B=4000):
    r=[]
    for _ in range(B):
        best=-9
        for _ in range(k):
            m=sum(1 for _ in range(n) if random.random()<d)
            s=sum(1 if random.random()<.5 else -1 for _ in range(m))/n
            best=max(best,s)
        r.append(best*100)
    r.sort(); return round(r[B//2],1),round(r[int(.95*B)],1)
for k in (1,10,20): print('null best of',k,'on n=290, 5% discordant: median, 95th pct (pp)',null(290,.05,k,1500))
# 7 Hoeffding certified margin in TAME style for n=1000
print('OPTIMAS TextGrad minus unoptimised',[round(a-b,2) for a,b in ((20.88,21.21),(56.96,57.46),(41.31,40.73),(24.86,33.80),(35.71,36.67))])
print('OPTIMAS DSPy minus unoptimised',[round(a-b,2) for a,b in ((18.18,21.21),(60.26,57.46),(41.40,40.73),(44.90,33.80),(33.81,36.67))])
