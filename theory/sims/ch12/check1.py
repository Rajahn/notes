import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import irep7
from irep6 import foil
from data import *
from math import log2, log
pool=[i for i in range(len(D)) if D[i][0]==1]
def growlog(G,pos):
    cond=[]
    while True:
        cov=[i for i in G if sat(D[i],cond)]
        p0=sum(D[i][4]==pos for i in cov); n0=len(cov)-p0
        print('  state',cname(cond),'p0,n0',p0,n0)
        if n0==0: break
        sc=[]
        for l in LITS:
            if any(l[0]==c[0] for c in cond): continue
            c2=cond+[l]; cv=[i for i in G if sat(D[i],c2)]
            p1=sum(D[i][4]==pos for i in cv); n1=len(cv)-p1
            g=foil(p0,n0,p1,n1)
            sc.append((g if g is not None else -99,cname(c2),p1,n1))
        sc.sort(key=lambda t:-t[0]); print('   ',[(s[1],s[2],s[3],round(s[0],3)) for s in sc])
        if sc[0][0]<=1e-12: break
        cond.append([l for l in LITS if cname(cond+[l])==sc[0][1]][0])
    return cond
for ps in [(4,8,11,14,20),(9,10,11,14,15)]:
    print('=== prune set',ps)
    pl=list(pool)
    for step in range(3):
        P=[i for i in pl if i+1 in ps]; G=[i for i in pl if i+1 not in ps]
        print(' step',step+1,'G',[i+1 for i in G],'P',[i+1 for i in P])
        if not any(D[i][4]=='S' for i in G): break
        c=growlog(G,'S')
        for k in range(len(c),0,-1):
            cc=c[:k]; cv=[i+1 for i in P if sat(D[i],cc)]
            print('   prune',cname(cc),'covers',cv,[D[i-1][4] for i in cv])
        cp=c if step!=0 or ps[0]==4 else c[:1]
        if ps[0]==9 and step==0: cp=c[:1]
        if ps[0]==9 and step==1: cp=c
        pl=[i for i in pl if not sat(D[i],cp)]
# CN2 LR for p at step 3
rem=list(range(7,20))
from collections import Counter
def counts(idx):
    c=Counter(D[i][4] for i in idx); return [c[k] for k in 'SBO']
base=counts(rem); cov=[i for i in rem if D[i][2]==1]; f=counts(cov)
t=sum(f); bt=sum(base)
print('LR p step3',f,base,2*sum(x*log(x/(t*b/bt)) for x,b in zip(f,base) if x))
cov=[i for i in range(20) if D[i][0]==1 and D[i][3]==0]; print('a¬g',[i+1 for i in cov],counts(cov))
