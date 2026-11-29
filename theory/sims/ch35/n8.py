import numpy as np
from scipy.stats import binom
print("Gamma 1.2", binom.sf(27,40,1.2/2.2), "1.25",binom.sf(27,40,1.25/2.25))
rng=np.random.default_rng(3)
# patterns among in-time cases: 0: b=1 ; 1: b=0,p=1 ; 2: b=0,p=0
share=np.array([0.4,0.1,0.5])
q={ (0,'S'):0.10,(0,'B'):0.50,(1,'S'):0.08,(1,'B'):0.45,(2,'S'):0.30,(2,'B'):0.12}
jia={0:'S',1:'B',2:'B'}; yi={0:'S',1:'S',2:'S'}; wu={0:'S',1:'S',2:'B'}
V=lambda r: sum(share[k]*q[(k,r[k])] for k in range(3))
print("V jia",V(jia),"V yi",V(yi),"V wu",V(wu))
# discordant jia vs yi: patterns 1,2
pd=share[1]+share[2]
ate_D=(share[1]*(q[(1,'S')]-q[(1,'B')])+share[2]*(q[(2,'S')]-q[(2,'B')]))/pd
print("ATE yi-jia",V(yi)-V(jia),"P(D)",pd,"ATE on D",ate_D, pd*ate_D)
n=1000;R=20000
ips=[];snips=[];dim=[];restr=[];dr=[]
for r in range(R):
    k=rng.choice(3,n,p=share)
    W=rng.random(n)<0.5   # True -> yi, False -> jia
    act=np.where(W,np.array([yi[i] for i in range(3)])[k],np.array([jia[i] for i in range(3)])[k])
    pS=np.array([q[(i,'S')] for i in range(3)]); pB=np.array([q[(i,'B')] for i in range(3)])
    y=(rng.random(n)<np.where(act=='S',pS[k],pB[k])).astype(float)
    # logging propensity of action taken
    pi0=np.where(k==0,1.0,0.5)
    target=np.array([wu[i] for i in range(3)])[k]
    w=(act==target)/pi0
    ips.append(np.mean(w*y)); snips.append(np.sum(w*y)/np.sum(w))
    dim.append(y[W].mean()-y[~W].mean())
    Dm=(k!=0)
    restr.append(Dm.mean()*0+pd*(y[W&Dm].mean()-y[(~W)&Dm].mean()))
ips=np.array(ips);snips=np.array(snips);dim=np.array(dim);restr=np.array(restr)
print("IPS mean sd",ips.mean(),ips.std(),"SNIPS",snips.mean(),snips.std())
print("DIM yi-jia mean sd",dim.mean(),dim.std(),"restricted (known P(D)) mean sd",restr.mean(),restr.std(),"var ratio",restr.var()/dim.var())
# deterministic logging only jia: wu's action on pattern1 (S) never logged
# naive "IPS" using only matched actions with pi0=1: estimates sum over patterns where agree
agree=share[0]*q[(0,'S')]+share[2]*q[(2,'B')]
print("only-jia logs, IPS expectation (missing pattern1)",agree, "true",V(wu))
# effective sample size of IPS weights: expected
# weights: pattern0: 1 always; pattern1,2: 2 w.p. .5, 0 w.p. .5
Ew=share[0]*1+ (share[1]+share[2])*(0.5*2); Ew2=share[0]*1+(share[1]+share[2])*(0.5*4)
print("E w",Ew,"E w^2",Ew2,"n_eff approx",n/Ew2)
