import numpy as np
from scipy.stats import norm
za=norm.ppf(.975)
# ex 37.4
zb=norm.ppf(.9); print('z.9',zb)
n=(za+zb)**2*(0.1*0.9+0.08*0.92)/0.02**2; print('ex4 n per arm',n)
zb8=norm.ppf(.8); n8=(za+zb8)**2*(0.1*0.9+0.08*0.92)/0.02**2; print('80%',n8)
# MDE at 2000 per arm p~.1, 80%
print('mde',(za+zb8)*np.sqrt((0.1*0.9+0.08*0.92)/2000))
# ex 37.5
psi=.10;d=.04
n=(za*np.sqrt(psi)+zb8*np.sqrt(psi-d*d))**2/d**2; print('ex5 n',n,'labels',0.12*n)
# ex 37.6 design effect m=50 rho .02 ; restricted 128 per arm
deff=1+49*.02; print('deff',deff,'cases',128*deff,'sellers',128*deff/50)
# ex 37.7
MSc,MSr,MSe=12.6,26.0,1.1
vc=(MSc-MSe)/3; vr=(MSr-MSe)/100; ve=MSe
phi1=vc/(vc+vr+ve); er=vc/(vc+ve); print('ex7',vc,vr,ve,'phi1',phi1,'Erho1',er)
need=(vr+ve)/(vc*(1/0.9-1)); print('readers needed',need)
for k in [3,4]: print(k,vc/(vc+(vr+ve)/k))
# ex 37.9 det
for w in [1/3,1/4,0.3,0.35]:
    M=np.array([[1,0,2*w],[0,2*w,0],[2*w,0,2*w]]); print(w,np.linalg.det(M),4*w*w*(1-2*w))
# ex 37.8 ratio
print('ratio',1/(2*(3+1)))
