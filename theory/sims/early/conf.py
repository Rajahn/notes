import numpy as np, math
p=[0.95,0.92,0.90,0.88,0.85,0.83,0.80,0.78,0.75,0.72,0.70,0.66,0.62,0.60,0.55,0.50,0.42,0.35,0.20]
s=sorted(round(1-x,2) for x in p); n=len(s); print(n,s)
for a in [0.1,0.2,0.05]:
    k=math.ceil((n+1)*(1-a)); q=s[k-1] if k<=n else float('inf'); print("alpha",a,"k",k,"q",q, "coverage exact (no ties)",k/(n+1))
tests={'A':(0.80,0.15,0.05),'B':(0.55,0.40,0.05),'C':(0.05,0.10,0.85),'D':(0.34,0.33,0.33)}
for a,q in [(0.1,0.65),(0.2,0.50)]:
    for t,pr in tests.items():
        C=[lab for lab,pp in zip('SBO',pr) if 1-pp<=q+1e-12]; print(a,t,C)
# simulation check of coverage
rng=np.random.default_rng(0); covs=[]
for rep in range(20000):
    v=rng.random(20)  # continuous scores exchangeable
    q=np.sort(v[:19])[17]; covs.append(v[19]<=q)
print("sim coverage",np.mean(covs),"theory",18/20)
# conditional coverage example
print(0.8*0.975+0.2*0.6)
# CRC miscoverage reduces: condition (n*Rhat + 1)/(n+1) <= alpha
