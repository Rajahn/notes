from scipy import integrate, stats
from scipy.special import betaln, comb
import numpy as np
from functools import lru_cache
a0,b0=2,3
def loss_now(al,be):
    m=al/(al+be)
    return min(1-m,3*m), ('S' if 1-m<=3*m else 'B')
print("prior", loss_now(a0,b0))
# E[min(1-th,3th)] under Beta
f=lambda t: min(1-t,3*t)*stats.beta.pdf(t,a0,b0)
Emin=integrate.quad(f,0,1,points=[0.25])[0]
print("E min", Emin, "EVPI per case", 0.6-Emin)
# closed: P(th<1/4) etc
print("P(th<1/4)",stats.beta.cdf(0.25,a0,b0))
def betabinom_pmf(k,n,al,be):
    return comb(n,k)*np.exp(betaln(al+k,be+n-k)-betaln(al,be))
def evsi(n,al=a0,be=b0):
    base=loss_now(al,be)[0]
    tot=0
    for k in range(n+1):
        tot+=betabinom_pmf(k,n,al,be)*loss_now(al+k,be+n-k)[0]
    return base-tot
for n in range(0,31):
    print(n, round(evsi(n),5))
for N,kap in [(200,0.5),(200,1.0),(50,0.5),(1000,0.5)]:
    best=max(range(0,301),key=lambda n:N*evsi(n)-kap*n)
    print("N",N,"kap",kap,"best n",best,"net",N*evsi(best)-kap*best, "EVSI",evsi(best), "N*EVPI",N*(0.6-Emin))
