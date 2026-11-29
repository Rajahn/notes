import numpy as np
from sim import *
NOU = [0,2,3,4,5]
L = {'G-u': lambda c,b: greedy_tree(c,b,0,NOU), 'O-u': lambda c,b: optimal_tree(c,b,0,NOU),
     'G': lambda c,b: greedy_tree(c,b), 'O': lambda c,b: optimal_tree(c,b)}
for lam, eps, n in [(1.0,0.05,200),(0.5,0.05,200),(0.0,0.05,200),(1.0,0.0,200)]:
    wS,wB = joint(lam,eps); rng = np.random.default_rng(4242)
    R=5000; res={k:np.zeros(R) for k in L}
    for r in range(R):
        cS,cB = sample_counts(rng,n,lam,eps)
        for k,f in L.items(): res[k][r]=risk(predict(f(cS,cB)),wS,wB)
    m={k:v.mean() for k,v in res.items()}; se={k:v.std(ddof=1)/np.sqrt(R) for k,v in res.items()}
    f00,f10,f01,f11 = m['G-u'],m['O-u'],m['G'],m['O']   # (search, u)
    print(lam,eps,n,'bayes',bayes_risk(wS,wB), {k:round(v,4) for k,v in m.items()}, {k:round(v,4) for k,v in se.items()})
    G = f00-f11; I = (f00-f10)-(f01-f11)  # in 'gain' units (cost reduction)
    # gains: g(x)=f00-f(x)
    g10,g01,g11 = f00-f10, f00-f01, f00-f11
    loo_search = g11-g01; loo_u = g11-g10
    add_search = g10; add_u = g01
    print(' total',round(g11,4),'add',round(add_search,4),round(add_u,4),'loo',round(loo_search,4),round(loo_u,4),'shap',round((add_search+loo_search)/2,4),round((add_u+loo_u)/2,4),'I',round(g11-g10-g01,4))
