# bottom-up enumeration with observational equivalence on the 5 example inputs
import itertools
E = {(1,1,0):'S',(1,0,0):'B',(1,0,1):'S',(0,1,0):'O',(0,0,0):'O'}
X = sorted(E, reverse=True)
target = tuple(E[x] for x in X)
C = {}; R = {}   # size -> list of (expr, vec) representatives
seenC = {}; seenR = {}
gen = 0
def addC(s,e,v):
    global gen; gen+=1
    if v in seenC: return
    seenC[v]=e; C.setdefault(s,[]).append((e,v))
def addR(s,e,v):
    global gen; gen+=1
    if v in seenR: return
    seenR[v]=e; R.setdefault(s,[]).append((e,v))
for i,n in enumerate('abp'): addC(1,n,tuple(x[i] for x in X))
for l in 'SBO': addR(1,l,tuple(l for _ in X))
found=None
for s in range(2,12):
    for e,v in C.get(s-1,[]): addC(s,'¬'+e,tuple(1-t for t in v))
    for s1 in range(1,s-1):
        for e1,v1 in C.get(s1,[]):
            for e2,v2 in C.get(s-1-s1,[]):
                addC(s,'('+e1+'∧'+e2+')',tuple(x&y for x,y in zip(v1,v2)))
                addC(s,'('+e1+'∨'+e2+')',tuple(x|y for x,y in zip(v1,v2)))
    for sc in range(1,s):
        for s1 in range(1,s):
            s2=s-1-sc-s1
            if s2<1: continue
            for c,cv in C.get(sc,[]):
                for r1,v1 in R.get(s1,[]):
                    for r2,v2 in R.get(s2,[]):
                        v=tuple(x if t else y for t,x,y in zip(cv,v1,v2))
                        addR(s,'if '+c+' then '+r1+' else '+r2,v)
                        if v==target and found is None:
                            found=(s,'if '+c+' then '+r1+' else '+r2,gen)
    print(s, 'repsC',sum(len(C.get(k,[])) for k in C),'repsR',sum(len(R.get(k,[])) for k in R),'generated',gen)
    if found: print('found',found); break
