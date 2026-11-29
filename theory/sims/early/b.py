import numpy as np
rng=np.random.default_rng(0)
def sim(Qs,n,M,reps=200000):
    ps=0.1; w_s=Qs/ps; w_f=(1-Qs)/(1-ps)
    RQ=Qs*0.3+(1-Qs)*0.1
    ns=rng.binomial(n,ps,reps); nf=n-ns
    es=rng.binomial(ns,0.3); ef=rng.binomial(nf,0.1)
    out={}
    for name,ws,wf in [("raw",w_s,w_f),("clip",min(w_s,M),min(w_f,M))]:
        un=(ws*es+wf*ef)/n
        sn=(ws*es+wf*ef)/(ws*ns+wf*nf)
        for k,v in [("un",un),("sn",sn)]:
            out[name+k]=(v.mean()-RQ, v.std(), np.sqrt(((v-RQ)**2).mean()))
    return RQ,out
for Qs,n,M in [(0.9,1000,3),(0.9,200,3),(0.9,100,3)]:
    print(Qs,n,M,sim(Qs,n,M))
