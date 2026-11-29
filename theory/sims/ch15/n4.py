import numpy as np
# symmetric
rho=0.1; R=0.15; print('Rtilde',rho+(1-2*rho)*R, 'back', (0.22-rho)/(1-2*rho))
print('eta thresh for noisy t=.25', (0.25-rho)/(1-2*rho), 'noisy thr to use', rho+(1-2*rho)*0.25)
# eta example
for e in [0.6,0.4,0.2]: print('eta',e,'->',rho+(1-2*rho)*e)
# CCN rho1 = Pr(rec B | S), rho0 = Pr(rec S| B)
r1,r0=0.2,0.1; D=1-r0-r1
print('D',D,'noisy 1/2 corresponds eta>=',(0.5-r0)/D,'clean 1/2 -> noisy thr',(1+r0-r1)/2,'cost t .25 -> noisy thr',r0+D*0.25)
for e in [0.5,0.55,0.6]: print('eta',e,'noisy',r0+D*e)
# Natarajan corrected 0-1 loss; labels 1=S,0=B; rho_y = Pr(flip | Y=y)
rh={1:r1,0:r0}
def l(t,y): return float(t!=y)
def lt(t,y): return ((1-rh[1-y])*l(t,y)-rh[y]*l(t,1-y))/D
for t in [1,0]:
    for y in [1,0]: print('ltilde(pred',t,', noisy',y,')=%.4f'%lt(t,y))
    for y in [1,0]: print(' E given Y=',y, (1-rh[y])*lt(t,y)+rh[y]*lt(t,1-y))
# sample: 10 cases, rule predicts S on all; noisy labels 7 S 3 B
print('emp corrected risk predict S, 7S 3B:', (7*lt(1,1)+3*lt(1,0))/10, 'naive', 0.3)
# true: if clean S fraction q, noisy S fraction = q(1-r1)+(1-q)r0 ; 0.7 => q
q=(0.7-r0)/D; print('implied clean S frac',q,'clean risk all S',1-q)
print('range factor 1/D^2',1/D**2)
# 3-class T
T=np.array([[0.8,0.15,0.05],[0.1,0.9,0.0],[0,0,1]])
eta=np.array([0.6,0.4,0]); print('eta tilde',T.T@eta)
Ti=np.linalg.inv(T); print('Tinv\n',np.round(Ti,4))
# loss vector for predicting S under cost matrix rows true: c(S,S)=0,c(B,S)=1,c(O,S)=1
lS=np.array([0,1,1.]); lB=np.array([3,0,1.]); 
for name,lv in [('S',lS),('B',lB)]:
    lb=Ti@lv; print(name,'backward',np.round(lb,4),'check',np.round(T@lb,4))
