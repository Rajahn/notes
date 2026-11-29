import itertools
# clause: (head, frozenset(body)) ; atom: (pred, args) ; vars are strings starting uppercase
def isvar(t): return t[0].isupper()
def lgg_term(s,t,tab):
    if s==t: return s
    if (s,t) not in tab: tab[(s,t)]='V_'+s+'_'+t
    return tab[(s,t)]
def lgg_atom(a,b,tab):
    if a[0]!=b[0] or len(a[1])!=len(b[1]): return None
    return (a[0], tuple(lgg_term(x,y,tab) for x,y in zip(a[1],b[1])))
def lgg_clause(c,d):
    tab={}
    h=lgg_atom(c[0],d[0],tab)
    body=set()
    for a in c[1]:
        for b in d[1]:
            g=lgg_atom(a,b,tab)
            if g: body.add(g)
    return (h,frozenset(body))
def subsumes(c,d):
    # does c theta-subsume d? (treat d's variables as constants)
    cv=sorted({t for a in [c[0]]+list(c[1]) for t in a[1] if isvar(t)})
    dterms=sorted({t for a in [d[0]]+list(d[1]) for t in a[1]})
    dset=set(d[1])
    # backtracking
    lits=[c[0]]+sorted(c[1])
    def match(a,b,th):
        if a[0]!=b[0] or len(a[1])!=len(b[1]): return None
        th=dict(th)
        for x,y in zip(a[1],b[1]):
            if isvar(x):
                if x in th and th[x]!=y: return None
                th[x]=y
            elif x!=y: return None
        return th
    def rec(k,th):
        if k==len(lits): return th
        a=lits[k]
        targets=[d[0]] if k==0 else list(dset)
        for b in targets:
            t2=match(a,b,th)
            if t2 is not None:
                r=rec(k+1,t2)
                if r is not None: return r
        return None
    return rec(0,{})
def reduce_clause(c):
    body=set(c[1]); changed=True
    while changed:
        changed=False
        for l in sorted(body):
            c2=(c[0],frozenset(body-{l}))
            if subsumes((c[0],frozenset(body)),c2):
                body.remove(l); changed=True; break
    return (c[0],frozenset(body))
def show(c):
    return f"{c[0][0]}({','.join(c[0][1])}) <- "+', '.join(f"{a[0]}({','.join(a[1])})" for a in sorted(c[1]))
e1=(('seller',('o1',)), frozenset({('timely',('o1',)),('item',('o1','i11')),('item',('o1','i12')),('rot',('i11',)),('leak',('i11',))}))
e3=(('seller',('o3',)), frozenset({('timely',('o3',)),('item',('o3','i31')),('item',('o3','i32')),('rot',('i31',)),('leak',('i31',)),('rot',('i32',))}))
g=lgg_clause(e1,e3); print(show(g)); print(len(g[1]))
r=reduce_clause(g); print('reduced:',show(r))
e5=(('seller',('o5',)), frozenset({('timely',('o5',)),('item',('o5','i51')),('item',('o5','i52')),('rot',('i51',)),('leak',('i52',))}))
print('reduced covers e5?', subsumes(r,e5) is not None, 'g covers e5?', subsumes(g,e5) is not None)
g15=lgg_clause(e1,e5); print('lgg(e1,e5)',show(g15),len(g15[1])); print('red',show(reduce_clause(g15)))
# lgg of all four positives iteratively
e2=(('seller',('o2',)), frozenset({('timely',('o2',)),('item',('o2','i21')),('rot',('i21',)),('leak',('i21',))}))
e4=(('seller',('o4',)), frozenset({('timely',('o4',)),('item',('o4','i41')),('item',('o4','i42')),('leak',('i41',)),('rot',('i42',)),('leak',('i42',))}))
G=e1
for e in [e2,e3,e4]:
    G=reduce_clause(lgg_clause(G,e))
print('lgg all', show(G))
# transitivity example
C=(('up',('X','Z')),frozenset({('up',('X','Y')),('up',('Y','Z'))}))
D=(('up',('X','W')),frozenset({('up',('X','Y')),('up',('Y','Z')),('up',('Z','W'))}))
print('C subsumes D?', subsumes(C,D))
# sizes of unreduced lgg: e1 x e3 
print('pairs item', 2*2)
