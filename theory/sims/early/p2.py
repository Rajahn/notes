from math import *
def pmf(n,p,k): return comb(n,k)*p**k*(1-p)**(n-k)
def cdf(n,p,k): return sum(pmf(n,p,j) for j in range(0,k+1)) if k>=0 else 0.0
def sf(n,p,k): return 1-cdf(n,p,k-1)
p=0.01
for n in [1000,2000]:
    mu=n*p; eps=0.01; t=n*eps/mu
    hoef=exp(-2*n*eps**2)
    cheb=p*(1-p)/(n*eps**2)
    s2=p*(1-p); M=1-p
    bern=exp(-n*eps**2/(2*(s2+M*eps/3)))
    ch_exact=(e**t/(1+t)**(1+t))**mu
    ch_2t=exp(-mu*t*t/(2+t)); ch_3=exp(-mu*t*t/3)
    exact=sf(n,p,int(round(n*(p+eps))))
    print(n,'hoef',hoef,'cheb',cheb,'bern',bern,'chex',ch_exact,'ch2t',ch_2t,'ch3',ch_3,'exact',exact)
# sample size to get P(phat>=2p)<=0.05
L=log(20); print('ln20',L,'hoef n',L/(2*1e-4),'chern n',3*L/0.01, 'ch2t n', 3*L/0.01)
# exact-form chernoff t=1: mu*(2ln2-1) >= L
print('chex n', L/((2*log(2)-1)*0.01))
# Bernstein n: n eps^2/(2(s2+M eps/3)) >= L
print('bern n', L*2*(0.0099+0.99*0.01/3)/1e-4)
# radii
for d in [0.05,0.001,1e-6]:
    n=1000;L=log(1/d)
    h=sqrt(L/(2*n)); c=sqrt(0.0099/(n*d)); b=sqrt(2*0.0099*L/n)+2*0.99*L/(3*n)
    # exact solving of Bernstein t: t^2 = 2L(v+Mt/3) mean form
    a=1; bb=-2*L*0.99/(3*n); cc=-2*L*0.0099/n
    bex=(-bb+sqrt(bb*bb-4*a*cc))/2
    print('delta',d,'L',L,'hoef',h,'cheb',c,'bern',b,'bern exact',bex)
