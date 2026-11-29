import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from bb import *
import heapq, math
def bb2(lam, lb=True, look=True, supp=True, perm=True, eq=False, trace=False):
    best=[R((),lam),()]
    heap=[(0.0,0,())]; cnt=1; evaluated=1; pmap={}; tr=[]
    while heap:
        bkey,_,pre=heapq.heappop(heap)
        if lb and bkey>=best[0]-1e-12: continue   # re-check with improved incumbent
        m,dm,preds,dq,left=stats(pre)
        for a in ants:
            if a in pre: continue
            c=cap[a]&left
            if not c: continue
            new=pre+(a,)
            m2,dm2,preds2,dq2,left2=stats(new)
            evaluated+=1
            r=(m2+dm2)/n+lam*len(new)
            if r<best[0]-1e-12:
                best=[r,new]
                if trace: tr.append((evaluated,round(r,4),show(new)))
            k=len(c); acc=k-min(sum(Y[i] for i in c),k-sum(Y[i] for i in c))
            if supp and acc<lam*n-1e-12: continue
            b2=m2/n+lam*len(new)
            be=b2+(collision_min(left2)/n if eq else 0)
            if lb and be>=best[0]-1e-12: continue
            if look and be+lam>=best[0]-1e-12: continue
            if perm:
                key=frozenset(new)
                if key in pmap and pmap[key]<=b2+1e-12: continue
                pmap[key]=b2
            cnt+=1; heapq.heappush(heap,(be,cnt,new))
    return best,evaluated,cnt,tr
for lam in (0.05,0.07):
    R0=R((),lam); K=math.floor(R0/lam)
    tot=sum(math.perm(len(ants),L) for L in range(1,K+1))
    print('lam',lam,'R0',round(R0,4),'Kmax',K,'all prefixes',tot)
    for f in [dict(look=False,supp=False,perm=False),dict(supp=False,perm=False),dict(perm=False),dict(),dict(eq=True)]:
        best,ev,ins,tr=bb2(lam,**f)
        print('  ',f,round(best[0],4),show(best[1]),'evaluated',ev,'queued',ins)
best,ev,ins,tr=bb2(0.05,trace=True); print(tr)
# support stats of rules in optimum
for a in ants: 
    c=cap[a]; pos=sum(Y[i] for i in c); print(cname(a),len(c),pos,len(c)-pos, end=' | ')
