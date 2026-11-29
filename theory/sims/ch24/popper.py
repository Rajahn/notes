import itertools, sys
sys.path.insert(0,'.')
from lgg import subsumes
from foil import orders,pos,neg,timely,item,rot,leak
LITS=[('timely',('A',)),('item',('A','B')),('item',('A','C')),('rot',('B',)),('leak',('B',)),('rot',('C',)),('leak',('C',))]
def safe(body):
    vs={v for p,a in body for v in a}
    if 'B' in vs and ('item',('A','B')) not in body: return False
    if 'C' in vs and ('item',('A','C')) not in body: return False
    if 'C' in vs and 'B' not in vs: return False  # symmetry breaking: use B before C
    return True
clauses=[]
for k in range(0,5):
    for body in itertools.combinations(LITS,k):
        if safe(body): clauses.append((('seller',('A',)),frozenset(body)))
print('clauses',len(clauses))
def covers(cl,o):
    body=cl[1]
    its=[i for (oo,i) in item if oo==o]
    for bi in its+[None]:
        for ci in its+[None]:
            env={'A':o,'B':bi,'C':ci}
            ok=True
            for p,a in body:
                vals=[env[x] for x in a]
                if None in vals: ok=False;break
                if p=='timely': ok= vals[0] in timely
                elif p=='item': ok= tuple(vals) in item
                elif p=='rot': ok= vals[0] in rot
                elif p=='leak': ok= vals[0] in leak
                if not ok: break
            if ok: return True
    return False
cov={c:{o for o in orders if covers(c,o)} for c in clauses}
def size(h): return sum(1+len(c[1]) for c in h)
hyps=[h for n in (1,2) for h in itertools.combinations(clauses,n)]
# drop hypotheses where one clause subsumes another (redundant)
def sub(c,d): return subsumes(c,d) is not None
hyps=[h for h in hyps if not (len(h)==2 and (sub(h[0],h[1]) or sub(h[1],h[0])))]
hyps.sort(key=size)
print('hypotheses',len(hyps), 'max size', max(map(size,hyps)))
def hsub(h1,h2): # h1 subsumes h2
    return all(any(sub(c1,c2) for c1 in h1) for c2 in h2)
gen_cons=[]; spec_cons=[]; tested=0; sol=None
log=[]
for h in hyps:
    if any(hsub(h,g) for g in gen_cons): continue
    if any(hsub(s,h) for s in spec_cons): continue
    tested+=1
    C=set().union(*[cov[c] for c in h])
    tp=C&set(pos); fp=C&set(neg)
    log.append((h,len(tp),len(fp)))
    if len(tp)==4 and not fp: sol=h;break
    if fp: gen_cons.append(h)
    if len(tp)<4: spec_cons.append(h)
print('tested',tested,'solution',sol, 'size',size(sol))
print('total with size<=size(sol):',sum(1 for h in hyps if size(h)<=size(sol)))
for h,a,b in log[:12]:
    print([sorted(p for p,_ in c[1]) for c in h],[ [x for _,x in sorted(c[1])] for c in h],a,b)
# how many hyps in whole space pruned by constraints accumulated
pr=sum(1 for h in hyps if any(hsub(h,g) for g in gen_cons) or any(hsub(s,h) for s in spec_cons))
print('pruned in whole space',pr,'of',len(hyps))
