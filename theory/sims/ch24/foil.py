import math, itertools
from math import log2
# data
orders = {
 'o1': dict(timely=1, items={'i11':('rot','leak'),'i12':()}),
 'o2': dict(timely=1, items={'i21':('rot','leak')}),
 'o3': dict(timely=1, items={'i31':('rot','leak'),'i32':('rot',)}),
 'o4': dict(timely=1, items={'i41':('leak',),'i42':('rot','leak')}),
 'o5': dict(timely=1, items={'i51':('rot',),'i52':('leak',)}),
 'o6': dict(timely=1, items={'i61':('rot',)}),
 'o7': dict(timely=0, items={'i71':('rot','leak')}),
 'o8': dict(timely=1, items={'i81':(),'i82':('leak',)}),
}
pos=['o1','o2','o3','o4']; neg=['o5','o6','o7','o8']
timely={o for o,d in orders.items() if d['timely']}
item={(o,i) for o,d in orders.items() for i in d['items']}
rot={i for o,d in orders.items() for i,f in d['items'].items() if 'rot' in f}
leak={i for o,d in orders.items() for i,f in d['items'].items() if 'leak' in f}
# propositional features
for o in orders:
    d=orders[o]; print(o, d['timely'], int(any('rot' in f for f in d['items'].values())), int(any('leak' in f for f in d['items'].values())), int(any('rot' in f and 'leak' in f for f in d['items'].values())), 'S' if o in pos else '-')
def info(p,n): return -log2(p/(p+n))
def gain(p0,n0,p1,n1,t): return t*(log2(p1/(p1+n1))-log2(p0/(p0+n0))) if p1>0 else float('-inf')
# tuples: list of dicts var->value
def extend(tuples, lit):
    name, args, negd = lit
    out=[]
    for tp in tuples:
        if name=='timely':
            ok = tp[args[0]] in timely
            if ok != negd: out.append(tp)
        elif name in ('rot','leak'):
            S = rot if name=='rot' else leak
            ok = tp[args[0]] in S
            if ok != negd: out.append(tp)
        elif name=='item':
            o,v=args
            if v in tp:
                ok=(tp[o],tp[v]) in item
                if ok!=negd: out.append(tp)
            else:
                assert not negd
                for (oo,ii) in item:
                    if oo==tp[o]:
                        t2=dict(tp); t2[v]=ii; out.append(t2)
    return out
def origin_cover(tuples): return {tp['O'] for tp in tuples}
P=[{'O':o} for o in pos]; N=[{'O':o} for o in neg]
body=[]
vars_=['O']
for step in range(4):
    p0,n0=len(P),len(N)
    cands=[]
    cands.append(('timely',('O',),False)); cands.append(('timely',('O',),True))
    newv='I' if 'I' not in vars_ else ('J' if 'J' not in vars_ else 'K')
    cands.append(('item',('O',newv),False))
    for v in vars_:
        if v!='O':
            for nm in ('rot','leak'):
                cands.append((nm,(v,),False)); cands.append((nm,(v,),True))
    res=[]
    for c in cands:
        if c in body: continue
        P1=extend(P,c); N1=extend(N,c)
        # t = number of old positive tuples with at least one extension
        t=sum(1 for tp in P if extend([tp],c))
        g=gain(p0,n0,len(P1),len(N1),t)
        res.append((g,c,len(P1),len(N1),t))
    res.sort(key=lambda r:-r[0])
    print('step',step,'p0,n0',p0,n0)
    for r in res: print('   %.3f'%r[0], r[1], 'p1=%d n1=%d t=%d'%r[2:])
    g,c,_,_,_=res[0]
    body.append(c); P=extend(P,c); N=extend(N,c)
    if c[0]=='item': vars_.append(c[1][1])
    print(' choose',c,'covered pos orders',origin_cover(P),'neg tuples',len(N))
    if len(N)==0: break
