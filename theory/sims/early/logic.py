import itertools, math
# truth tables
print("bool funcs m=1..4,10:", [2**(2**m) for m in (1,2,3,4)], len(str(2**1024)))
# De Morgan / distributivity check
for p,q,r in itertools.product([0,1],repeat=3):
    assert (not(p and q))==((not p) or (not q))
    assert (not(p or q))==((not p) and (not q))
    assert (p and (q or r))==((p and q) or (p and r))
    assert (p or (q and r))==((p or q) and (p or r))
    assert ((not p) or q)==((not (not q)) or (not p))
print("equivalences ok")
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
p=[0,0,0,0,0,1,0,0]
def jia(a,b): return 'O' if not a else ('S' if b else 'B')
# rule with p: notA->O; b->S; p->S; else B ; S iff a and (b or p)
for a,b,pp in itertools.product([0,1],repeat=3):
    r='O' if not a else ('S' if b else ('S' if pp else 'B'))
    assert (r=='S')==bool((a and b) or (a and (not b) and pp))==bool(a and (b or pp))
print("rule bing S = a&(b|p) ok")
# parity DNF terms m
print("parity minterms m=3:",sum(1 for v in itertools.product([0,1],repeat=3) if sum(v)%2==1))
# Kleene
U=0.5
def kand(x,y): return min(x,y)
def kor(x,y): return max(x,y)
def knot(x): return 1-x
vals=[0,U,1]
name={0:'F',U:'U',1:'T'}
print("AND"); [print(name[x],[name[kand(x,y)] for y in vals]) for x in vals]
print("OR"); [print(name[x],[name[kor(x,y)] for y in vals]) for x in vals]
# kleene implication vs lukasiewicz
print("K impl",[[name[kor(knot(x),y)] for y in vals] for x in vals])
print("L impl",[[name[min(1,1-x+y)] for y in vals] for x in vals])
# cost
c={('S','B'):3}
def cost(y,yh): return 0 if y==yh else c.get((y,yh),1)
tot=sum(cost(y,jia(a,b)) for a,b,y in cases); print("jia cost",tot,tot/8)
# b unknown for cases 2,3 ; fill with 0
bfill=[b for a,b,y in cases]; bfill[1]=0; bfill[2]=0
tot2=sum(cost(y,jia(a,bf)) for (a,b,y),bf in zip(cases,bfill)); print("fill cost",tot2,tot2/8)
err01=sum(y!=jia(a,bf) for (a,b,y),bf in zip(cases,bfill)); print("fill 01 errors",err01)
# fractions
def frac(cond,lab,bs):
    idx=[i for i,((a,b,y),bb) in enumerate(zip(cases,bs)) if cond(a,bb)]
    return [i+1 for i in idx], sum(cases[i][2]==lab for i in idx)/len(idx)
truth=[b for a,b,y in cases]
print("true S|a=1,b=0",frac(lambda a,b:a==1 and b==0,'S',truth))
print("fill S|a=1,b=0",frac(lambda a,b:a==1 and b==0,'S',bfill))
print("true S|a=1,b=1",frac(lambda a,b:a==1 and b==1,'S',truth))
print("fill S|a=1,b=1",frac(lambda a,b:a==1 and b==1,'S',bfill))
# collision lower bound with filled data, cost matrix and 01
from collections import defaultdict
def lb(bs,costf):
    g=defaultdict(list)
    for (a,b,y),bb in zip(cases,bs): g[(a,bb)].append(y)
    return sum(min(sum(costf(y,l) for y in ys) for l in 'SBO') for ys in g.values()), dict(g)
print("LB true 01",lb(truth,lambda y,l:int(y!=l)))
print("LB fill 01",lb(bfill,lambda y,l:int(y!=l)))
print("LB true cost",lb(truth,cost)[0],"LB fill cost",lb(bfill,cost)[0])
# rule learned from filled data under 01 & cost: per group best
for bs,nm in [(truth,'true'),(bfill,'fill')]:
    _,g=lb(bs,cost)
    print(nm,{k:min('SBO',key=lambda l:sum(cost(y,l) for y in ys)) for k,ys in g.items()}, {k:{l:sum(cost(y,l) for y in ys) for l in 'SBO'} for k,ys in g.items()})
