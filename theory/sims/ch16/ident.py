import numpy as np, itertools
pi=.4; a=np.array([.9,.75,.95]); b=1-np.array([.9,.7,.5])  # a=P(L=1|Y=1), b=P(L=1|Y=0)
pats=list(itertools.product([1,0],repeat=3))
P={v: pi*np.prod([a[j] if x else 1-a[j] for j,x in enumerate(v)])+(1-pi)*np.prod([b[j] if x else 1-b[j] for j,x in enumerate(v)]) for v in pats}
def E(f): return sum(P[v]*f(v) for v in pats)
mu=[E(lambda v,j=j:v[j]) for j in range(3)]
c={}
for j,k in [(0,1),(0,2),(1,2)]:
    c[(j,k)]=E(lambda v:(v[j]-mu[j])*(v[k]-mu[k]))
m3=E(lambda v:(v[0]-mu[0])*(v[1]-mu[1])*(v[2]-mu[2]))
d=a-b; u=pi*(1-pi)
print('mu',np.round(mu,4),'c',{k:round(v,5) for k,v in c.items()},'m3',round(m3,6))
print('check c12',u*d[0]*d[1],'m3',u*(1-2*pi)*d.prod())
s1=c[(0,1)]*c[(0,2)]/c[(1,2)]; print('s1',s1,u*d[0]**2)
r=m3/np.sqrt(c[(0,1)]*c[(0,2)]*c[(1,2)]); print('r',r,(1-2*pi)/np.sqrt(u))
# solve g(pi)=r: (1-2pi)^2 = r^2 pi(1-pi) -> 
# 1-4pi+4pi^2 = r^2 pi - r^2 pi^2 -> (4+r^2)pi^2 -(4+r^2)pi +1=0 -> pi = (1 - sqrt(1-4/(4+r^2)))/2 for r>0
pr=(1-np.sqrt(1-4/(4+r*r)))/2 if r>0 else (1+np.sqrt(1-4/(4+r*r)))/2
print('pi rec',pr)
