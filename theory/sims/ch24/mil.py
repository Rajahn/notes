import itertools
H=['w','s','t','d','r']
handoff={(H[i],H[i+1]) for i in range(4)}
def evaluate(prog, preds):
    # prog: list of (metarule, P, Q, R); least fixpoint
    rel={p:set() for p in preds}; rel['handoff']=set(handoff)
    while True:
        new={p:set(v) for p,v in rel.items()}
        for (m,P,Q,R) in prog:
            if m=='ident':
                new[P]|=rel[Q]
            else:
                for (a,c) in rel[Q]:
                    for (c2,b) in rel[R]:
                        if c==c2: new[P].add((a,b))
        if new==rel: return rel
        rel=new
def search(target,pos,neg,invented,maxc):
    preds=[target]+invented
    bodypreds=['handoff']+preds
    clauses=[('ident',P,Q,None) for P in preds for Q in bodypreds if Q!=P]+[('chain',P,Q,R) for P in preds for Q in bodypreds for R in bodypreds]
    sols={}
    for n in range(1,maxc+1):
        found=[]
        for prog in itertools.combinations(clauses,n):
            # every invented predicate used must be defined; target defined
            heads={c[1] for c in prog}
            if target not in heads: continue
            rel=evaluate(prog,preds)
            if all(e in rel[target] for e in pos) and not any(e in rel[target] for e in neg):
                found.append(prog)
        sols[n]=found
        if found: break
    return sols
pos=[('w','r'),('s','d'),('w','s'),('t','r')]; neg=[('r','w'),('d','s'),('s','w')]
s=search('up',pos,neg,[],2)
for n,f in s.items():
    print('upstream size',n,len(f))
    for p in f: print('   ',p)
pos3=[('w','d'),('s','r')]; neg3=[('w','t'),('w','r'),('s','d'),('t','r'),('w','s')]
s=search('three',pos3,neg3,[],3)
for n,f in s.items(): print('three no-invent size',n,len(f), f[:3])
s=search('three',pos3,neg3,['inv'],2)
for n,f in s.items():
    print('three invent size',n,len(f))
    for p in f: print('   ',p)
