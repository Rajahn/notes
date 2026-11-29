import numpy as np, math
from scipy import integrate, stats
from vsim import sim
mu=np.array([0.9,0.8,0.7])
# TS posterior example
post=[(10,2),(11,3),(6,4)]
def pbest(j):
    others=[k for k in range(3) if k!=j]
    f=lambda x: stats.beta.pdf(x,*post[j])*np.prod([stats.beta.cdf(x,*post[k]) for k in others])
    return integrate.quad(f,0,1)[0]
pb=[pbest(j) for j in range(3)]; print('TS P(best)',pb,sum(pb))
print('post means',[a/(a+b) for a,b in post])
rng=np.random.default_rng(0); th=np.column_stack([rng.beta(a,b,10**6) for a,b in post]); print('MC',np.bincount(th.argmax(1))/1e6)
# UCB indices at t=30
for (s,n) in [(9,10),(10,12),(5,8)]:
    print('ucb idx', s/n, math.sqrt(2*math.log(30)/n), s/n+math.sqrt(2*math.log(30)/n))
# negative bias exact
for m in [0.5,0.8,0.9]: print('play-while-win E mean',m,m*(1+m)/2, 'bias',-m*(1-m)/2)
# UCB sample mean bias, T=10000
for pol in ['ucb','ts','greedy']:
    reg,N,_=sim(pol,10000,4000,seed=7)
    # need S: recompute via sim returning? approximate using alternative
