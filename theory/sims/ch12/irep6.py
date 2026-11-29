from data import *
from math import log2
import itertools
def foil(p0,n0,p1,n1):
    return None if p1==0 else p1*(log2(p1/(p1+n1))-log2(p0/(p0+n0)))
class Tie(Exception): pass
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
        if len(sc)>1 and abs(sc[0][0]-sc[1][0])<1e-9: raise Tie
        log.append(('grow',cname(cond+[sc[0][1]]),sc[0][2:],round(sc[0][0],3),[(cname(cond+[t[1]]),t[2],t[3],round(t[0],3)) for t in sc[:4]]))
        cond.append(sc[0][1])
    return cond
def prune(P,pos,cond,log):
    sc=[]
    for k in range(len(cond),0,-1):
        c=cond[:k]; cv=[i for i in P if sat(D[i],c)]
        p=sum(D[i][4]==pos for i in cv); nn=len(cv)-p
        v=(p-nn)/(p+nn) if cv else None
        sc.append((v,c,p,nn))
    vals=[t for t in sc if t[0] is not None]
    if not vals: return None
    vals.sort(key=lambda t:-t[0])
    if len(vals)>1 and vals[0][0]==vals[1][0]: raise Tie
    log.append(('prune',[(cname(t[1]),t[2],t[3],t[0]) for t in sc]))
    return vals[0]
def full(ps,pos,pool):
    log=[];rules=[];pool=list(pool)
    while any(D[i][4]==pos for i in pool):
        P=[i for i in pool if i+1 in ps]; G=[i for i in pool if i+1 not in ps]
        if not any(D[i][4]==pos for i in G): log.append('noposgrow');break
        c=grow(G,pos,log)
        if not c: log.append('nogrow');break
        b=prune(P,pos,c,log)
        if b is None: log.append(('emptyprune',cname(c))); return None
        v,cp,p,nn=b
        if p<nn or p==0: log.append(('stop',cname(cp),p,nn)); break
        rules.append(cname(cp)); pool=[i for i in pool if not sat(D[i],cp)]
    return rules,log
pool=[i for i in range(len(D)) if D[i][0]==1]
ids=[i+1 for i in pool]
out=[]
for k in (5,6):
  for ps in itertools.combinations(ids,k):
    try: r=full(ps,'S',pool)
    except Tie: continue
    if r is None: continue
    rules,log=r
    pr=[x for x in log if x[0]=='prune']
    changed=any(x[0]=='prune' and x[1][0][3] is not None and max((t for t in x[1] if t[3] is not None),key=lambda t:t[3])[0]!=x[1][0][0] for x in log)
    stops=[x for x in log if x[0]=='stop']
    if changed and stops and len(rules)>=2:
        out.append((ps,rules,log))
print(len(out))
for ps,rules,log in out[:10]:
    print(ps,rules,[x for x in log if x[0]!='grow'])
cnt={'tie':0,'none':0,'ok':0}
out=[]
for k in (4,5,6,7):
  for ps in itertools.combinations(ids,k):
    try: r=full(ps,'S',pool)
    except Tie: cnt['tie']+=1; continue
    if r is None: cnt['none']+=1; continue
    cnt['ok']+=1
    rules,log=r
    stops=[x for x in log if x[0]=='stop']
    pr=[x for x in log if x[0]=='prune']
    ch=[x for x in pr if x[1][0][3] is None or max((t for t in x[1] if t[3] is not None),key=lambda t:t[3])[0]!=x[1][0][0]]
    if ch: out.append((ps,rules,[x for x in log if x[0]!='grow']))
print(cnt,len(out))
for o in out[:12]: print(o)
print('=======')
good=[]
for ps,rules,log in out:
    pr=[x for x in log if x[0]=='prune']
    real=[x for x in pr if x[1][0][3] is not None and max(t[3] for t in x[1] if t[3] is not None)>x[1][0][3]]
    st=[x for x in log if x[0]=='stop' and x[2]+x[3]>0]
    if real and st and len(rules)>=2: good.append((len(ps),ps,rules,log))
good.sort()
print(len(good))
for g in good[:15]: print(g)
