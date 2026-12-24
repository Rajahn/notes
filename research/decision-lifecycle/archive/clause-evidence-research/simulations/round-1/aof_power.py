"""Adjudicate-on-fire certification: pool size and review load needed. Assumed rates, exact Poisson simulation.
Bets use utilities reweighted from the pool mix to the natural mix; optional stopping allowed."""
import numpy as np, math
rng=np.random.default_rng(11); nat=np.array([.27,.43,.30]); U=np.array([1.,-20.,-2.])
def power(rates,pool,rho,alpha,reps=3000,piU=.20,frac=.95):
    mix=np.array([rho,1-rho-piU,piU]); w=nat/mix; u=U*w; lam=frac/abs(u.min()); g=np.log1p(lam*u)
    r=mix*np.array(rates); tot=r.sum(); nf=rng.poisson(pool*tot,reps); m=max(1,nf.max())
    lab=rng.choice(3,(reps,m),p=r/tot); path=np.cumsum(g[lab],1); idx=np.arange(m)[None]<nf[:,None]
    hit=(np.where(idx,path,-9e9)>=math.log(1/alpha)); ok=hit.any(1); stop=np.where(ok,hit.argmax(1)+1,nf)
    return ok.mean(), stop.mean()
th=lambda q:(nat*np.array(q))[1]/(nat*np.array(q)).sum()
print('clean TPs needed in the pool with no N/U: ', {(rho,a): math.ceil(math.log(1/a)/math.log1p(.95*(nat[0]/rho)/(20*nat[1]/(.8-rho)))) for rho in (.07,.13,.20,.27) for a in (.05,.10)})
for name,q in [('sparse family 4%/0/.05%',(.04,0,.0005)),('sparse family 4%/.02%/.1%',(.04,.0002,.001)),('ROI rule 10%/.05%/.2%',(.10,.0005,.002)),
               ('exact break-even 4%/.126%/0',(.04,.27*.04/20/.43,0)),('v6.1-like .6%/.3%/.3%',(.006,.003,.003)),('hole channel 5%/4%/.5%',(.05,.04,.005))]:
    print('%-28s N share %5.1f%%'%(name,100*th(q)),' '.join('pool %5d: admit %.2f reviews %3.0f |'%((p,)+power(q,p,.13,.05)) for p in (2500,5000,8000)))

print('--- current shield: survival of a rule under kill-on-hit with 100 packets, 13% hidden M')
for name,q in [('clean 10% rule',(.10,.0005,.002)),('overfit rule .6/.3/.3%',(.006,.003,.003)),('B2-size policy 35%',(.35,.001,.005))]:
    print('%-26s N share %5.1f%%  survives %.2f'%(name,100*th(q),math.exp(-100*(np.array([.13,.67,.20])*np.array(q)).sum())))
