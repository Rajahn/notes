import math, numpy as np
# Ex1
print('ex1',0.1*870+0.2*309)
# Ex4 ETC two arms Delta=0.1 T=10000
D=0.1;T=10000
f=lambda m: D*(m+(T-2*m)*math.exp(-m*D*D))
ms=range(1,2000); best=min(ms,key=f); print('ex4 best m',best,f(best),'approx formula m=ln(T D^2)/D^2',math.log(T*D*D)/D**2, f(round(math.log(T*D*D)/D**2)),'(1+ln(TD^2))/D',(1+math.log(T*D*D))/D)
# Ex5 UCB with Delta=0.05, two arms 0.9 vs 0.85
for TT in [10**4,10**5,10**6]:
    EN=8*math.log(TT)/0.05**2+1+math.pi**2/3; print('ex5',TT,EN,0.05*EN,'uniform',TT*0.05/2)
# Ex6
kl=lambda p,q: p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
print('ex6 kl(.85||.9)',kl(.85,.9),'1/kl',1/kl(.85,.9),'pinsker 1/(2D^2)',1/(2*.05**2),'kl(.5||.55)',kl(.5,.55),1/kl(.5,.55))
# Ex7 max 3 pulls, stop at first loss
mu=0.8
E=(1-mu)*0+mu*(1-mu)*0.5+mu*mu*(2+mu)/3; print('ex7',E,E-mu)
# brute force
tot=0
import itertools
for seq in itertools.product([0,1],repeat=3):
    p=1;obs=[]
    for x in seq:
        obs.append(x); 
        if x==0: break
    # probability of observed prefix only; handle by enumerating prefixes uniquely
print('check via sim')
rng=np.random.default_rng(1);n=10**6;x=rng.random((n,3))<mu
k=np.where(~x[:,0],1,np.where(~x[:,1],2,3)); s=x[:,0]+ (k>=2)*x[:,1]+(k>=3)*x[:,2]; print((s/k).mean())
# Ex9 IPW variance
for P in [0.5,0.05]:
    x=1; print('ex9 P',P,'E Xhat^2',x*x/P,'var',x*x/P-x*x)
