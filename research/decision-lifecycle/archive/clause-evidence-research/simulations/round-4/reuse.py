"""How much the 308-ticket score flatters the best of K versions picked on it.

Parent: 91 M in 308, recall 40%, precision about 92%. Each new version adds about d hits on tickets
near the line; of those a share q is truly M. Every version has its own true q, so some are really
better. Two worlds for q: uniform 0.4-1.0 (some versions are clean, some are not) and 0.7-1.0 (mostly
clean). Pick the version with the most caught M among those
that read >= 90% precision; compare its score on the set with its score on a huge fresh sample.
"""
import numpy as np
rng=np.random.default_rng(11)
REP=20000
M,NM=91,217
def sim(K,d,qlo,qhi,floor=.90):
    tp0=rng.binomial(M,.40,REP); fp0=rng.binomial(NM,.40*M*(.08/.92)/NM,REP)
    q=rng.uniform(qlo,qhi,(REP,K))
    a=rng.binomial(M,np.minimum(d*q/M,1)); b=rng.binomial(NM,np.minimum(d*(1-q)/NM,1))
    tp=tp0[:,None]+a; fp=fp0[:,None]+b
    p=tp/np.maximum(tp+fp,1); r=tp/M
    score=np.where(p>=floor,tp-1e-3*fp,-1.)
    i=score.argmax(1); ok=score[np.arange(REP),i]>=0
    # keep the parent when nothing passes or nothing is better
    keep=(~ok)|(tp[np.arange(REP),i]<=tp0)
    ar=np.arange(REP)
    P_obs=np.where(keep,tp0/np.maximum(tp0+fp0,1),p[ar,i]); R_obs=np.where(keep,tp0/M,r[ar,i])
    TP=.40*M+np.where(keep,0,d*q[ar,i]); FP=.40*M*(.08/.92)+np.where(keep,0,d*(1-q[ar,i]))
    P_true,R_true=TP/(TP+FP),TP/M
    s=~keep
    return dict(changed=s.mean(),P_obs=P_obs[s].mean()*100,P_true=P_true[s].mean()*100,R_obs=R_obs[s].mean()*100,
                R_true=R_true[s].mean()*100,below90=(P_true[s]<.90).mean()*100)
for name,lo,hi in (('mixed q 0.4-1.0',.4,1.),('mostly clean q 0.7-1.0',.7,1.)):
    print('---',name)
    for d in (4,8,16):
        for K in (1,10,100):
            x=sim(K,d,lo,hi)
            print('d=%2d K=%3d  changed %.0f%%  P read %.1f real %.1f (gap %.1f)  R read %.1f real %.1f (gap %.1f)  really below 90%%: %.0f%%'%(
                d,K,x['changed']*100,x['P_obs'],x['P_true'],x['P_obs']-x['P_true'],x['R_obs'],x['R_true'],x['R_obs']-x['R_true'],x['below90']))
