"""QuickXplain consistency-check counts vs linear deletion, abstract instances."""
import math, random, itertools
def make(conflicts):
    cnt=[0]
    def isc(S):
        cnt[0]+=1
        S=set(S)
        return not any(c<=S for c in conflicts)
    return isc,cnt
def qxp(B,dn,C,isc):
    if dn and not isc(B): return []
    if len(C)==1: return list(C)
    k=len(C)//2; C1,C2=C[:k],C[k:]
    D2=qxp(B+C1,True,C2,isc)
    D1=qxp(B+D2,len(D2)>0,C1,isc)
    return D1+D2
def quickxplain(C,isc):
    if isc(C): return None
    return qxp([],False,C,isc)
def deletion(C,isc):
    # linear deletion: drop each element if the rest stays inconsistent
    X=list(C)
    for c in list(C):
        Y=[x for x in X if x!=c]
        if not isc(Y): X=Y
    return X
random.seed(0)
print('n k  QX(max over trials) bound 2k log2(n/k)+2k  deletion')
for n in (16,64,256,1024):
    for k in (1,2,4):
        mx=0; mn=10**9
        for t in range(300):
            C=list(range(n)); 
            conf=[frozenset(random.sample(C,k))]
            # add a second, larger conflict sometimes
            isc,cnt=make(conf)
            X=quickxplain(C,isc)
            assert set(X)==set(conf[0])
            mx=max(mx,cnt[0]); mn=min(mn,cnt[0])
        isc,cnt=make([frozenset(random.sample(range(n),k))]); deletion(list(range(n)),isc)
        print(n,k,mn,mx, round(2*k*math.log2(n/k)+2*k,1), cnt[0])
# the M1 example: find a minimal conflict among 13 comps
