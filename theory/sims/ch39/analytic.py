import numpy as np, math
mu=np.array([0.9,0.8,0.7]);K=3;T=10000;D=mu.max()-mu
def kl(p,q): return p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
print('uniform regret',T*D.mean())
# ETC bound
for m in [20,50,100,150,200,300,400]:
    b=sum(D[i]*(m+(T-m*K)*math.exp(-m*D[i]**2)) for i in [1,2])
    print('ETC m',m,'bound',round(b,1), 'explore part',m*D.sum(), 'exploit part', round(b-m*D.sum(),1), [math.exp(-m*D[i]**2) for i in [1,2]])
# UCB bound
for TT in [1000,10000,100000]:
    lnT=math.log(TT)
    EN=[8*lnT/D[i]**2+1+math.pi**2/3 for i in [1,2]]
    print('UCB T',TT,'EN bound',EN,'regret bound',sum(D[i]*EN[i-1] for i in [1,2]))
print('kl',kl(0.8,0.9),kl(0.7,0.9))
c=sum(D[i]/kl(mu[i],0.9) for i in [1,2]); print('LR const',c,'LR at T',c*math.log(T), 'N lower',[math.log(T)/kl(mu[i],0.9) for i in [1,2]])
print('UCB const 8/D',sum(8/D[i] for i in [1,2]), '2/D', sum(2/D[i] for i in [1,2]), '2lnT/D', sum(2/D[i] for i in [1,2])*math.log(T))
print('pinsker 1/(2D^2)', [1/(2*D[i]**2) for i in [1,2]])
print('EXP3 bound',math.sqrt(2*T*K*math.log(K)))
print('ln T',math.log(T))
