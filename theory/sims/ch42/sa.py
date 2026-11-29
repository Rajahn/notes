import pickle, math, random, heapq
from local import neigh, name, T, vals, opt
# barrier depth of each local min: minimax path to strictly lower state
def depth_of(s):
    best={s:vals[s]}; pq=[(vals[s],name(s),s)]
    while pq:
        h,_,u=heapq.heappop(pq)
        if vals[u]<vals[s]-1e-9: return round(h-vals[s],6)
        for v in neigh(u):
            hv=max(h,vals[v])
            if v not in best or hv<best[v]-1e-12:
                best[v]=hv; heapq.heappush(pq,(hv,name(v),v))
    return None
yi=(0,'L','L')
print('depth yi',depth_of(yi))
for t in T:
    d=depth_of(t)
    if d is not None and all(vals[u]>=vals[t] for u in neigh(t)): print(name(t),vals[t],d)
# SA runs
def sa(start,steps,T0,T1,rng):
    x=start
    for k in range(steps):
        Tm=T0*(T1/T0)**(k/(steps-1))
        N=sorted(neigh(x),key=name); y=rng.choice(N)
        Ny=len(neigh(y))
        a=min(1,math.exp(-(vals[y]-vals[x])/Tm)*len(N)/Ny)
        if rng.random()<a: x=y
    return x
rng=random.Random(42)
for steps in [50,200]:
    hits=sum(vals[sa(yi,steps,1.0,0.05,rng)]==opt for _ in range(2000))
    print('SA from yi steps',steps,hits/2000)
# SA tracking best-so-far
def sa_best(start,steps,T0,T1,rng):
    x=start;b=x
    for k in range(steps):
        Tm=T0*(T1/T0)**(k/(steps-1))
        N=sorted(neigh(x),key=name); y=rng.choice(N)
        a=min(1,math.exp(-(vals[y]-vals[x])/Tm)*len(N)/len(neigh(y)))
        if rng.random()<a: x=y
        if vals[x]<vals[b]: b=x
    return b
rng=random.Random(7)
for steps in [50,200]:
    hits=sum(vals[sa_best(yi,steps,1.0,0.05,rng)]==opt for _ in range(2000))
    print('SA best-so-far from yi steps',steps,hits/2000)
