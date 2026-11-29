from math import comb
import random
n=200; eta=0.3
def binpmf(N,q,k): return comb(N,k)*q**k*(1-q)**(N-k)
def stats(m):
    q=2**-m
    EL=0; Pwrong=0
    for N in range(n+1):
        pN=binpmf(n,q,N)
        if pN<1e-300: continue
        emin=sum(binpmf(N,eta,K)*min(K,N-K) for K in range(N+1))
        pw=sum(binpmf(N,eta,K) for K in range(N+1) if K>N-K)
        EL+=pN*emin; Pwrong+=pN*pw
    EL=EL*2**m/n
    return EL, eta+(1-2*eta)*Pwrong, (n-1)/2**(m+1)
for m in [0,2,4,6,8,10,12,16,20]:
    EL,R,bd=stats(m); print(m, 2**m, round(EL,4), round(R,4), round(bd,6))
# MC check for m=6
random.seed(1)
for m in [6,10]:
    tot=0;T=2000
    for _ in range(T):
        G={}
        for i in range(n):
            cell=random.getrandbits(m) if m else 0; lab=random.random()<eta
            G.setdefault(cell,[0,0])[lab]+=1
        tot+=sum(min(v) for v in G.values())/n
    print('MC',m,tot/T)
print('m20',stats(20)); print('m16',stats(16)); print('m6',stats(6)); print('m8',stats(8))
