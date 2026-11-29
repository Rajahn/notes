from data import *
from collections import Counter
from math import log, log2
n=len(D)
CL=['S','B','O']
def counts(idx): 
    c=Counter(D[i][4] for i in idx); return [c[k] for k in CL]
def ent(cnt):
    t=sum(cnt); return -sum(c/t*log2(c/t) for c in cnt if c)
def LR(cnt, base):
    t=sum(cnt); bt=sum(base)
    return 2*sum(f*log(f/(t*b/bt)) for f,b in zip(cnt,base) if f)
print('class counts',counts(range(n)))
# collision bound
g=Counter(); 
from collections import defaultdict
G=defaultdict(list)
for i,x in enumerate(D): G[x[:4]].append(x[4])
print('collision errors', sum(len(v)-max(Counter(v).values()) for v in G.values()))
for k,v in G.items(): print(k,v)
# CN2-ish ordered: entropy heuristic, beam search, LR test with threshold 
def cn2(heur, thr=9.21, beam=3, maxlen=2, verbose=True):
    rem=list(range(n)); lst=[]
    while rem:
        base=counts(rem)
        best=None
        # exhaustive over CANDS (beam irrelevant at maxlen 2 small)
        scored=[]
        for c in CANDS[1:]:
            cov=[i for i in rem if sat(D[i],c)]
            if not cov: continue
            cnt=counts(cov); lr=LR(cnt,base)
            scored.append((heur(cnt),len(cov),c,cnt,lr))
        scored.sort(key=lambda t:(t[0],-t[1]))
        if verbose:
            for t in scored[:6]: print('   ',cname(t[2]),t[3],round(t[0],3),'LR',round(t[4],2))
        ok=[t for t in scored if t[4]>thr]
        if not ok: break
        h,_,c,cnt,lr=ok[0]
        cov=[i for i in rem if sat(D[i],c)]
        pred=CL[max(range(3),key=lambda j:cnt[j])]
        lst.append((c,pred,cnt,round(lr,2)))
        if verbose: print('pick',cname(c),pred,cnt,'LR',round(lr,2))
        rem=[i for i in rem if i not in cov]
    dflt=CL[max(range(3),key=lambda j:counts(rem)[j])] if rem else 'B'
    return lst,dflt,rem
def evalist(lst,dflt):
    err=[]
    for i,x in enumerate(D):
        for c,p,*_ in lst:
            if sat(x,c): pr=p;break
        else: pr=dflt
        if pr!=x[4]: err.append(i+1)
    return err
print('--- entropy')
lst,d,rem=cn2(lambda c: ent(c))
print(lst,d,[i+1 for i in rem],'errors',evalist(lst,d))
print('--- laplace')
lst,d,rem=cn2(lambda c: -(max(c)+1)/(sum(c)+3))
print(lst,d,[i+1 for i in rem],'errors',evalist(lst,d))
print('====== thr 5.99 entropy')
lst,d,rem=cn2(lambda c: ent(c),thr=5.99)
print(lst,d,[i+1 for i in rem],'errors',evalist(lst,d))
print('====== thr 5.99 laplace')
lst,d,rem=cn2(lambda c: -(max(c)+1)/(sum(c)+3),thr=5.99)
print(lst,d,[i+1 for i in rem],'errors',evalist(lst,d))
