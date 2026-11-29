import numpy as np
from scipy import integrate, stats
H2=lambda q: 0 if q<=0 or q>=1 else -(q*np.log2(q)+(1-q)*np.log2(1-q))
# EIG of one label under Beta(2,3)
EH=integrate.quad(lambda t:H2(t)*stats.beta.pdf(t,2,3),0,1)[0]
print("H(0.4)",H2(0.4),"E H(theta)",EH,"EIG 1 label",H2(0.4)-EH)
# EIG n labels via beta-binomial
from scipy.special import betaln, comb, digamma
def eig(n,a=2,b=3):
    # I(theta; K) = H(K) - E_theta H(K|theta)
    pk=np.array([comb(n,k)*np.exp(betaln(a+k,b+n-k)-betaln(a,b)) for k in range(n+1)])
    HK=-(pk*np.log2(pk)).sum()
    def Hbin(t):
        q=stats.binom.pmf(np.arange(n+1),n,t); q=q[q>0]; return -(q*np.log2(q)).sum()
    EHK=integrate.quad(lambda t:Hbin(t)*stats.beta.pdf(t,a,b),0,1,limit=200)[0]
    return HK-EHK
for n in [1,2,3,4,9]: print(n,round(eig(n),4))
# BALD
print("BALD", 1-H2(0.9))
# Chow: VOI perfect conclusion = min(3eta,1-eta)
for eta in [0.1,0.25,0.4,0.5,0.8]: print(eta,min(3*eta,1-eta),min(eta,1-eta))
# 18.10 check
C0=2/3; sens,spec=0.9,0.95; pr1=1/3
r1=pr1*sens+(2/3)*(1-spec); post1=pr1*sens/r1; post0=pr1*(1-sens)/(1-r1)
CF=r1*min(1-post1,3*post1)+(1-r1)*min(1-post0,3*post0)
print("18.10",r1,post1,post0,CF,C0-CF)
