import numpy as np
from scipy.stats import norm
za=norm.ppf(.975);zb=norm.ppf(.8)
# anchor stratified allocation
W=np.array([.6,.3,.1]);acc=np.array([.97,.90,.80]);S=np.sqrt(acc*(1-acc));n=400
prop=W*n; ney=n*W*S/np.sum(W*S)
V=lambda nh: np.sum(W**2*S**2/nh)
print('S',S,'ney',ney,'Vprop',V(prop),'Vney',V(ney),'ratio',V(ney)/V(prop),'sd',np.sqrt(V(prop)),np.sqrt(V(ney)))
print('overall acc',W@acc)
# equal allocation
eq=np.array([n/3]*3);print('Veq',V(eq),'ratio eq/prop',V(eq)/V(prop))
# Kish deff for weights with Neyman allocation: weights w_h=W_h/(n_h/n)
w=W/(ney/n); neff=(np.sum(ney*w))**2/np.sum(ney*w**2); print('weights',w,'neff',neff)
# per-stratum sd under proportional: 冻品 40 cases
print('sd frozen 40',np.sqrt(.8*.2/40),'sd frozen 69',np.sqrt(.8*.2/69))
# paired anchor psi=.15
def n_paired(q10,q01):
    psi=q10+q01;d=q10-q01
    return (za*np.sqrt(psi)+zb*np.sqrt(psi-d*d))**2/d**2
print('psi .15 d .03',n_paired(.09,.06))
# D-optimal
x_u=np.repeat(np.arange(9),5); print('uniform Sxx',np.sum((x_u-x_u.mean())**2),len(x_u))
x_e=np.array([0]*22+[8]*23); print('ends Sxx',np.sum((x_e-x_e.mean())**2))
x_e3=np.array([0]*15+[4]*15+[8]*15); print('3pt Sxx',np.sum((x_e3-x_e3.mean())**2))
for x in [x_u,x_e,x_e3]:
    X=np.c_[np.ones(len(x)),(x-4)/4]; print('det/N^2',np.linalg.det(X.T@X)/len(x)**2)
# sd of slope with sigma: per run accuracy on 100 anchors, sd ~ sqrt(.85*.15/100)
sig=np.sqrt(.85*.15/100);print('sigma',sig)
for x in [x_u,x_e,x_e3]:
    print('sd slope per example',sig/np.sqrt(np.sum((x-x.mean())**2)))
# curvature: true acc = .80 + .03k - .003k^2 ; linear fit by endpoints design gives slope (acc(8)-acc(0))/8
f=lambda k: .80+.03*k-.003*k**2
print('true acc 0,4,8',f(0),f(4),f(8),'ends slope',(f(8)-f(0))/8,'best k',5)
# peeking simulation: two-proportion with p=.2 both arms, 10 looks each +50 per arm
rng=np.random.default_rng(5)
R=200000; looks=10; step=50; p=.2
k1=np.zeros(R);k0=np.zeros(R);rej=np.zeros(R,bool)
for l in range(1,looks+1):
    k1+=rng.binomial(step,p,R);k0+=rng.binomial(step,p,R);nn=l*step
    a=k1/nn;b=k0/nn;pb=(a+b)/2
    z=(a-b)/np.sqrt(2*pb*(1-pb)/nn)
    rej|=np.abs(z)>za
    if l in (1,2,5,10): print('looks',l,'cum type I',rej.mean())
# ITT failure bias
L=.3;pl=.3;ps=.1;fail=.12
ctrl=L*pl+(1-L)*ps
trt=(L*(1-fail)*pl+(1-L)*ps)/(L*(1-fail)+(1-L))
print('ctrl',ctrl,'trt completers',trt,'diff',trt-ctrl,'frac excluded',L*fail)
# design effect
m=20;rho=.05;print('deff',1+(m-1)*rho)
# crossover numbers
tau=.06;pi=.04;lamA=.02;lamB=0
print('all AB naive',tau+pi,'ABBA',tau+(lamA-lamB)/2)
