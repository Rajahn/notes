# 29.1 / 29.3 / 29.8: DSL enumeration, observational equivalence, ambiguity
import itertools, math
from collections import defaultdict

# 8 cases with (a,b,p,label)
cases = [(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
# group by (a,b,p) majority
groups = defaultdict(list)
for a,b,p,y in cases: groups[(a,b,p)].append(y)
E = {}
for k,v in groups.items():
    E[k] = max(set(v), key=v.count)
print("examples", E)
ex_inputs = sorted(E.keys(), reverse=True)
allin = list(itertools.product([0,1],repeat=3))
unseen = [x for x in allin if x not in E]
print("unseen", unseen)
# training error of majority rule on 8 cases
print("train err", sum(1 for a,b,p,y in cases if E[(a,b,p)]!=y)/8)

# grammar: C ::= a|b|p| not C | C and C | C or C ; R ::= S|B|O | if C then R else R
# enumerate by size, semantics on all 8 inputs (full), keep counts
Cs = defaultdict(list)  # size -> list of (str, semantics tuple over allin)
Rs = defaultdict(list)
MAX=11
def sem_atom(i): return tuple(x[i] for x in allin)
Cs[1] = [('a',sem_atom(0)),('b',sem_atom(1)),('p',sem_atom(2))]
Rs[1] = [(l, tuple(l for _ in allin)) for l in 'SBO']
for s in range(2,MAX+1):
    # not
    for (e,v) in Cs[s-1]:
        Cs[s].append(('¬'+e if len(e)==1 else '¬('+e+')', tuple(1-t for t in v)))
    for s1 in range(1,s-1):
        s2 = s-1-s1
        for (e1,v1) in Cs[s1]:
            for (e2,v2) in Cs[s2]:
                Cs[s].append(('('+e1+'∧'+e2+')', tuple(x&y for x,y in zip(v1,v2))))
                Cs[s].append(('('+e1+'∨'+e2+')', tuple(x|y for x,y in zip(v1,v2))))
    # if C then R else R : 1+|C|+|R1|+|R2|
    for sc in range(1,s-2):
        for s1 in range(1,s-1-sc):
            s2 = s-1-sc-s1
            if s2<1: continue
            for (c,cv) in Cs[sc]:
                for (r1,v1) in Rs[s1]:
                    for (r2,v2) in Rs[s2]:
                        Rs[s].append(('if '+c+' then '+r1+' else '+r2, tuple(x if t else y for t,x,y in zip(cv,v1,v2))))
idx = [allin.index(x) for x in ex_inputs]
def onex(v): return tuple(v[i] for i in idx)
target = tuple(E[x] for x in ex_inputs)
tot=0; totc=0
seenR=set(); seenC=set()
print("size  #C  #R  cumR  distinctR_on_examples(cum) distinctC_on_ex(cum)")
cum=0
for s in range(1,MAX+1):
    cum += len(Rs[s])
    for e,v in Rs[s]: seenR.add(onex(v))
    for e,v in Cs[s]: seenC.add(onex(v))
    print(s, len(Cs[s]), len(Rs[s]), cum, len(seenR), len(seenC))
# minimal consistent
for s in range(1,MAX+1):
    cons = [(e,v) for e,v in Rs[s] if onex(v)==target]
    if cons:
        print("size",s,"consistent count",len(cons))
        beh = defaultdict(list)
        for e,v in cons:
            beh[tuple(v[allin.index(u)] for u in unseen)].append(e)
        for k,v in beh.items(): print("  unseen behaviour",k,len(v),v[:3])
        if s>=10: break
# behaviors on unseen among all consistent up to size 11
beh=defaultdict(int)
for s in range(1,MAX+1):
    for e,v in Rs[s]:
        if onex(v)==target: beh[tuple(v[allin.index(u)] for u in unseen)]+=1
print("distinct unseen behaviours among consistent up to",MAX,":",len(beh), "of", 3**len(unseen))
