from corels import *
from collections import Counter, defaultdict
import math
def collision_min(left):
    G=defaultdict(list)
    for i in left: G[X[i][1:4]].append(Y[i])
    return sum(min(sum(v),len(v)-sum(v)) for v in G.values())
def bb(lam, use_lb=True, use_look=True, use_supp=True, use_perm=True, use_eq=False, order='bfs'):
    R0=R((),lam); best=[R0,()]
    # queue entries: (key, prefix)
    from collections import deque
    Q=deque([()]); processed=0; inserted=1
    pmap={}
    while Q:
        pre=Q.popleft(); processed+=1
        m,dm,preds,dq,left=stats(pre)
        b=m/n+lam*len(pre)
        if use_eq: b_eff=b+collision_min(left)/n
        else: b_eff=b
        if use_lb and b_eff>=best[0]-1e-12 and pre: continue
        if use_look and b+lam>=best[0]-1e-12: continue
        for a in ants:
            if a in pre: continue
            c=cap[a]&left
            if not c: continue
            new=pre+(a,)
            m2,dm2,preds2,dq2,left2=stats(new)
            r=(m2+dm2)/n+lam*len(new)
            if r<best[0]-1e-12: best=[r,new]
            if use_supp:
                k=len(c); pos=sum(Y[i] for i in c); acc=max(pos,k-pos) if pos*2!=k else k-pos
                if acc < lam*n - 1e-12: continue
            b2=m2/n+lam*len(new)
            if use_lb and b2>=best[0]-1e-12: continue
            if use_perm:
                key=frozenset(new)
                if key in pmap and pmap[key]<=b2+1e-12: continue
                pmap[key]=b2
            Q.append(new); inserted+=1
    return best,processed,inserted
for lam in (0.05,0.07):
    for flags in [dict(use_lb=False,use_look=False,use_supp=False,use_perm=False),
                  dict(use_lb=True,use_look=False,use_supp=False,use_perm=False),
                  dict(use_lb=True,use_look=True,use_supp=False,use_perm=False),
                  dict(use_lb=True,use_look=True,use_supp=True,use_perm=False),
                  dict(use_lb=True,use_look=True,use_supp=True,use_perm=True),
                  dict(use_lb=True,use_look=True,use_supp=True,use_perm=True,use_eq=True)]:
        if not flags['use_lb']:
            print(lam,'nobounds skip'); continue
        best,pr,ins=bb(lam,**flags)
        print(lam,flags,round(best[0],4),show(best[1]),'processed',pr,'inserted',ins)
