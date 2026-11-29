import itertools, math
from math import comb, log, lgamma
# low degree
for m,d in [(20,2),(10,2),(20,3)]:
    N=sum(comb(m,i) for i in range(d+1)); eps=0.05; delta=0.05
    n=2*N*log(2*N/delta)/eps
    print('lowdeg m',m,'d',d,'N',N,'gamma',math.sqrt(eps/N),'ln(2N/d)',log(2*N/delta),'n',n)
# SQ bound
for m in [20,30,50]:
    for tau in [0.01]:
        print('SQ m',m,'tau',tau, tau**2*(2**m-2), 2**m)
# Dedekind
def monotone_funcs(m):
    pts=list(itertools.product([0,1],repeat=m))
    le=[(i,j) for i,x in enumerate(pts) for j,y in enumerate(pts) if all(a<=b for a,b in zip(x,y))]
    res=[]
    for bits in itertools.product([0,1],repeat=len(pts)):
        if all(bits[i]<=bits[j] for i,j in le): res.append(bits)
    return res
counts=[]
for m in range(0,5):
    counts.append(len(monotone_funcs(m)))
print('dedekind 0..4',counts)
M4=monotone_funcs(4)
c5=sum(1 for f0 in M4 for f1 in M4 if all(a<=b for a,b in zip(f0,f1)))
print('dedekind 5',c5, 'total', 2**32, 'ln',log(c5), 32*log(2))
print('ln 168', log(168), 'ln 65536', log(65536))
# PAC counts
delta=0.05; eps=0.1
L=log(1/delta)
def Nk(m,k): return sum(comb(m,i)*2**i for i in range(k+1))
for m in [10,20]:
    for k in [1,2]:
        N=Nk(m,k)
        lnDNF=N*log(2)
        lnDL=N*log(3)+lgamma(N+1)
        print('m',m,'k',k,'N',N,'lnDNF',lnDNF,'n',(lnDNF+L)/eps,'lnDL',lnDL,'n',(lnDL+L)/eps, 'N ln3',N*log(3),'lnN!',lgamma(N+1))
for m in [10]:
    for d in [1,2,3,4]:
        lnT=(2**d-1)*log(m)+2**d*log(2)
        print('tree m',m,'d',d,'lnT',lnT,'n',(lnT+L)/eps)
print('ln20',L)
# conjunction count 3^m; lnn
print('conj m=10', 10*log(3), (10*log(3)+L)/eps)
# LTF count bound 2^{m^2}? skip
