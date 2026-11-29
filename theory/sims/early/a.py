import numpy as np
from math import comb, sqrt
print("== importance weighting fruit/seafood")
err={'f':0.10,'s':0.30}
P={'f':0.9,'s':0.1}
for Qs in [0.5,0.9]:
    Q={'f':1-Qs,'s':Qs}
    RP=sum(P[g]*err[g] for g in P); RQ=sum(Q[g]*err[g] for g in Q)
    w={g:Q[g]/P[g] for g in P}
    n=1000; cnt={'f':900,'s':100}
    sw=sum(cnt[g]*w[g] for g in P); sw2=sum(cnt[g]*w[g]**2 for g in P)
    Ew2=sum(P[g]*w[g]**2 for g in P)
    print(Qs,"RP",RP,"RQ",RQ,"w",w,"sumw",sw,"sumw2",sw2,"neff",sw**2/sw2,"n/Ew2",n/Ew2, "chi2",Ew2-1)
    # weighted estimate with expected counts of errors
    est=sum(cnt[g]*w[g]*err[g] for g in P)/n
    print(" est",est)
    # variance of IW estimator per sample: E_P[w^2 c^2]-RQ^2, c bernoulli
    v_iw=sum(P[g]*w[g]**2*err[g] for g in P)-RQ**2
    v_q=RQ*(1-RQ)
    print(" var per sample IW",v_iw," direct Q",v_q," ratio",v_iw/v_q, "sd n=1000", sqrt(v_iw/1000), sqrt(v_q/1000))
    for M in [2,3,5]:
        wc={g:min(w[g],M) for g in P}
        un=sum(P[g]*wc[g]*err[g] for g in P)
        sn=un/sum(P[g]*wc[g] for g in P)
        swc=sum(cnt[g]*wc[g] for g in P); swc2=sum(cnt[g]*wc[g]**2 for g in P)
        print("  clip",M,wc,"unnorm",un,"selfnorm",sn,"neff",swc**2/swc2)
