"""Chance that B blind human answers, spread over program x AI cells, prove P>=90% and R>=70%.

Fast version: cell sizes are fixed at their expected values for 1,000 tickets, cell truth rates are
exact, human answers are binomial. 'Prove' = one-sided 95% lower bound (Wilson-type per cell, combined
by simulation from Jeffreys posteriors) above both targets.
"""
import sys, numpy as np
seed=int(sys.argv[1]); rng=np.random.default_rng(seed)
N,prev=1000,.315
def cells(P,R,acc,follow):
    fp=R*prev*(1-P)/P/(1-prev)
    size,rate={},{}
    for pred in (1,0):
        for ai in (1,0):
            a=prev*(R if pred else 1-R); b=(1-prev)*(fp if pred else 1-fp)
            g=lambda t: follow*(ai==pred)+(1-follow)*(acc if ai==t else 1-acc)
            m,n=a*g(1),b*g(0); size[pred,ai]=N*(m+n); rate[pred,ai]=m/(m+n)
    return size,rate
def prob(P,R,acc,follow,B,reps=400,draws=2000):
    size,rate=cells(P,R,acc,follow); keys=list(size)
    guess={(1,1):.93,(1,0):.6,(0,1):.5,(0,0):.08}
    w=np.array([size[k]*np.sqrt(guess[k]*(1-guess[k])) for k in keys]); m=np.maximum(2,np.rint(B*w/w.sum())).astype(int)
    m=np.minimum(m,[max(1,int(size[k])) for k in keys])
    x=rng.binomial(m,[rate[k] for k in keys],(reps,4))
    t=rng.beta(x[None]+.5,(m-x)[None]+.5,(draws,reps,4))*np.array([size[k] for k in keys])
    tp=t[...,0]+t[...,1]; fn=t[...,2]+t[...,3]; flagged=size[1,1]+size[1,0]
    p=np.quantile(tp/flagged,.05,axis=0); r=np.quantile(tp/(tp+fn),.05,axis=0)
    return (p>=.9).mean(),(r>=.7).mean(),((p>=.9)&(r>=.7)).mean()
for name,acc,fol in (('AI 90% right, independent',.9,0.),('AI repeats program 25%',.9,.25)):
    print('---',name,'| columns: chance to prove P, R, both')
    for P,R in ((.90,.70),(.93,.75),(.95,.75),(.95,.80),(.97,.80),(.98,.85)):
        print(f'{P:.0%}/{R:.0%}',' '.join('B=%d: %.2f %.2f %.2f |'%((B,)+prob(P,R,acc,fol,B)) for B in (100,150,200,300)))
