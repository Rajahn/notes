"""LUCB with Hoeffding radius and with KL radius (same union-bound level L_u = ln(4K u^2/delta))."""
import math, random, sys
random.seed(42)
mu=[0.90,0.80,0.75,0.70,0.60]; K=5; delta=0.05
def L(u): return math.log(4*K*u*u/delta)
def hoef(s,u):
    m=s/u; r=math.sqrt(L(u)/(2*u)); return m-r, m+r
def kl(p,q):
    p=min(max(p,1e-12),1-1e-12); q=min(max(q,1e-12),1-1e-12)
    return p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
def klb(s,u):
    m=s/u; lev=L(u)/u
    lo,hi=m,1.0
    for _ in range(40):
        md=(lo+hi)/2
        if kl(m,md)>lev: hi=md
        else: lo=md
    up=lo
    lo,hi=0.0,m
    for _ in range(40):
        md=(lo+hi)/2
        if kl(m,md)>lev: lo=md
        else: hi=md
    return hi, up
def run(bound):
    s=[1.0 if random.random()<p else 0.0 for p in mu]; u=[1]*K
    while True:
        m=[s[i]/u[i] for i in range(K)]
        h=max(range(K), key=lambda i:m[i])
        b=[bound(s[i],u[i]) for i in range(K)]
        l=max((i for i in range(K) if i!=h), key=lambda i:b[i][1])
        if b[h][0]>b[l][1]: return h,u
        for i in (h,l):
            s[i]+= 1.0 if random.random()<mu[i] else 0.0; u[i]+=1
name=sys.argv[1]; R=int(sys.argv[2])
bound={'hoef':hoef,'kl':klb}[name]
tot=[];err=0;per=[0]*K
for _ in range(R):
    w,u=run(bound); tot.append(sum(u)); err+=(w!=0); per=[a+b for a,b in zip(per,u)]
tot.sort()
print(name,"mean",sum(tot)/R,"median",tot[R//2],"p10",tot[R//10],"p90",tot[9*R//10],"err",err/R,"per",[round(x/R) for x in per])
