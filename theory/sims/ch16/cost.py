from functools import lru_cache
pi=0.4; p=0.85; cFN=3; cFP=1
def post(k1,k0):
    a=pi*p**k1*(1-p)**k0; b=(1-pi)*(1-p)**k1*p**k0
    return a/(a+b)
def stopcost(q): return min(cFN*q, cFP*(1-q))
def run(c,M):
    @lru_cache(None)
    def V(k1,k0):
        q=post(k1,k0); s=stopcost(q)
        if k1+k0>=M: return s,'stop',0.0
        pr1=q*p+(1-q)*(1-p)
        v1=V(k1+1,k0); v0=V(k1,k0+1)
        cont=c+pr1*v1[0]+(1-pr1)*v0[0]
        exl=1+pr1*v1[2]+(1-pr1)*v0[2]
        if cont<s: return cont,'cont',exl
        return s,'stop',0.0
    return V
def fixed(n,c):
    from math import comb
    tot=0
    for k1 in range(n+1):
        k0=n-k1
        # prob of this count
        pr=pi*comb(n,k1)*p**k1*(1-p)**k0+(1-pi)*comb(n,k1)*(1-p)**k1*p**k0
        tot+=pr*stopcost(post(k1,k0))
    return tot, tot+n*c
for n in [0,1,2,3,5]: print('fixed',n,[round(x,4) for x in fixed(n,0.1)])
for c in [0.1,0.02]:
    V=run(c,7)
    v=V(0,0); print('c',c,'opt total',round(v[0],4),'exp labels',round(v[2],3))
    for s in [(0,0),(1,0),(0,1),(2,0),(1,1),(0,2),(2,1),(1,2),(3,0),(0,3),(3,1),(2,2),(1,3)]:
        q=post(*s); print('  ',s,round(q,3),V(*s)[1],round(stopcost(q),4))
print([ (n,[round(x,4) for x in fixed(n,0.02)]) for n in range(0,6)])
