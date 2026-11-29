import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import irep6
from irep6 import *
# allow ties but record
TIES=[]
def grow(G,pos,log):
    cond=[]
    while True:
        cov=[i for i in G if sat(D[i],cond)]
        p0=sum(D[i][4]==pos for i in cov); n0=len(cov)-p0
        if n0==0: break
        sc=[]
        for l in LITS:
            if any(l[0]==c[0] for c in cond): continue
            c2=cond+[l]; cv=[i for i in G if sat(D[i],c2)]
            p1=sum(D[i][4]==pos for i in cv); n1=len(cv)-p1
            g=foil(p0,n0,p1,n1)
            if g is not None: sc.append((g,l,p1,n1))
        sc.sort(key=lambda t:-t[0])
        if not sc or sc[0][0]<=1e-12: break
        if len(sc)>1 and abs(sc[0][0]-sc[1][0])<1e-9: TIES.append('g')
        log.append(('grow',cname(cond+[sc[0][1]]),sc[0][2:],round(sc[0][0],3)))
        cond.append(sc[0][1])
    return cond
def prune(P,pos,cond,log):
    sc=[]
    for k in range(len(cond),0,-1):
        c=cond[:k]; cv=[i for i in P if sat(D[i],c)]
        p=sum(D[i][4]==pos for i in cv); nn=len(cv)-p
        v=(p-nn)/(p+nn) if cv else -1.0   # empty coverage counts as -1
        sc.append((v,c,p,nn))
    best=max(sc,key=lambda t:t[0])
    if sum(1 for t in sc if t[0]==best[0])>1: TIES.append('p')
    log.append(('prune',[(cname(t[1]),t[2],t[3],t[0]) for t in sc]))
    return best
irep6.grow=grow; irep6.prune=prune
res=[]
for k in (5,6):
  for ps in itertools.combinations(ids,k):
    TIES.clear()
    r=irep6.full(ps,'S',pool)
    if r is None: continue
    rules,log=r
    if TIES: continue
    pr=[x for x in log if x[0]=='prune']
    real=[x for x in pr if max(t[3] for t in x[1])>x[1][0][3]]
    if real and len(rules)>=2: res.append((ps,rules,log))
print(len(res))
for ps,rules,log in res[:8]:
    print(ps,rules); [print('   ',x) for x in log]
print('=========')
def evall(rules):
    from data import D
    err=[]
    for i,x in enumerate(D):
        if x[0]==0: pr='O'
        else:
            pr='B'
            for r in rules:
                lits=r.split('∧')
                ok=all((x['abpg'.index(l[-1])]==(0 if l.startswith('¬') else 1)) for l in lits)
                if ok: pr='S';break
        if pr!=x[4]: err.append(i+1)
    return err
for ps,rules,log in res:
    nB=sum(D[i-1][4]=='B' for i in ps)
    if nB>=2 and len(ps)==6:
        print(ps,rules,'err',evall(rules)); [print('   ',x) for x in log]
print('#########')
for k in (5,6,7):
  for ps in itertools.combinations(ids,k):
    TIES.clear()
    r=irep6.full(ps,'S',pool)
    if r is None: continue
    rules,log=r
    if rules[:2]==['b∧g','p'] and not TIES:
        nB=sum(D[i-1][4]=='B' for i in ps)
        print(ps,nB,rules,evall(rules)); [print('   ',x) for x in log]
