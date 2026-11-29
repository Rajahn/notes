import numpy as np, itertools, math
rng=np.random.default_rng(1)
# 命题 47.7 check: f = sum f_j + I, range(I)<=w ; gap of any block-coordinate local opt <= M w
worst=0
for trial in range(3000):
    M=rng.integers(2,4); sizes=rng.integers(2,4,M)
    fj=[rng.normal(0,1,s) for s in sizes]; w=rng.uniform(0.1,2)
    grid=list(itertools.product(*[range(s) for s in sizes]))
    I={g:rng.uniform(0,w) for g in grid}
    f={g:sum(fj[j][g[j]] for j in range(M))+I[g] for g in grid}
    fmin=min(f.values())
    for g in grid:
        loc=all(f[g]<=f[g[:j]+(a,)+g[j+1:]] for j in range(M) for a in range(sizes[j]))
        if loc: worst=max(worst,(f[g]-fmin)/(M*w))
print("max gap/(Mw)",worst)
# tight example M=3: f=-a*sum + w*1[0<|theta|<M]
M=3;w=1;a=1
f={g:-a*sum(g)+(w if 0<sum(g)<M else 0) for g in itertools.product([0,1],repeat=M)}
print("tight ex",f[(0,0,0)]-min(f.values()), [f[(0,0,0)]<=f[tuple(1 if i==j else 0 for i in range(M))] for j in range(M)])
# 命题 47.1 PAC-Bayes numbers: n=2000, C=1, delta=0.05
n=2000; d=0.05
def occ(B): return math.sqrt((B+math.log(1/d))/(2*n))
qbits=30; rulebits=25; k=3
Bdet=k*qbits*math.log(2)+k*math.log(2)+rulebits*math.log(2)
KLq=4.0
Brand=k*KLq+k*math.log(2)+rulebits*math.log(2)
print("Bdet",Bdet,"margin",occ(Bdet))
print("Brand",Brand,"margin(opt lambda)",occ(Brand))
lam=math.sqrt(8*n*(Brand+math.log(1/d)))
print("lambda",lam,"pb margin at Brand",(Brand+math.log(1/d))/lam+lam/(8*n), "at Bdet with same lambda",(Bdet+math.log(1/d))/lam+lam/(8*n))
# 命题 47.8 judge disagreement numbers
pD=0.10; eD=0.25; nu=0.10
print("bound disagreement",2*pD*eD,"bound via 45.9",2*nu)
# gold on D only: to estimate Delta = pD*(1-2*a) where a=Pr(hA wrong|D)?? sd with m gold cases in D
for m in [100,400]:
    # Delta/pD = Pr(hB wrong|D)-Pr(hA wrong|D) = 2u-1, u=Pr(hB wrong|D); var of estimate of 2u-1 ~ 4u(1-u)/m
    u=0.6; sd=pD*2*math.sqrt(u*(1-u)/m); print("m",m,"Delta",pD*(2*u-1),"sd",sd)
# compare: gold on random cases, paired diff sd: diff in {-1,0,1}, nonzero only on D
for m in [1000,4000]:
    u=0.6; mean=pD*(2*u-1); ex2=pD; sd=math.sqrt((ex2-mean**2)/m); print("random gold m",m,"sd",sd)
