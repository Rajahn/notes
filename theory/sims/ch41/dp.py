from functools import lru_cache
import sys
sys.setrecursionlimit(10000)
a0,b0=2,3
def L(k,m):
    al,be=a0+k,b0+m; mu=al/(al+be); return min(1-mu,3*mu)
def run(N,kap,H=200):
    @lru_cache(None)
    def V(k,m):
        stop=N*L(k,m)
        if k+m>=H: return stop
        mu=(a0+k)/(a0+b0+k+m)
        cont=kap+mu*V(k+1,m)+(1-mu)*V(k,m+1)
        return min(stop,cont)
    # expected number of labels under optimal policy
    @lru_cache(None)
    def EN(k,m):
        stop=N*L(k,m)
        if k+m>=H or V(k,m)>=stop-1e-12: return 0.0
        mu=(a0+k)/(a0+b0+k+m)
        return 1+mu*EN(k+1,m)+(1-mu)*EN(k,m+1)
    return V,EN
for N,kap in [(200,0.5),(50,0.5),(200,1.0)]:
    V,EN=run(N,kap)
    print(N,kap,"V0",V(0,0),"stop",N*L(0,0),"gain",N*L(0,0)-V(0,0),"E labels",EN(0,0))
    # policy map for small states
    for m in range(0,12):
        row=''
        for k in range(0,6):
            stop=N*L(k,m)
            row+= ('C' if V(k,m)<stop-1e-12 else '.')
        print(' m=%2d'%m,row)
# one-step lookahead VOI at start for N=200 kap .5
N,kap=200,0.5
def voi1(k,m):
    mu=(a0+k)/(a0+b0+k+m)
    return N*(L(k,m)-(mu*L(k+1,m)+(1-mu)*L(k,m+1)))
for (k,m) in [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,3),(0,5)]:
    print((k,m),round(voi1(k,m),4), round((a0+k)/(a0+b0+k+m),4))
