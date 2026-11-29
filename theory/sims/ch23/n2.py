import math, itertools
print(3**8, math.log(3**8), math.log(20))
for H in [3**8, 4]:
    print(H, math.sqrt((math.log(H)+math.log(20))/(2*200)))
# unseen combos
combos=list(itertools.product([0,1],repeat=3))
train={(1,1,0):'S',(1,0,0):'B',(1,0,1):'S',(0,1,0):'O',(0,0,0):'O'}
unseen=[c for c in combos if c not in train]
print(unseen)
import collections
cnt=collections.Counter()
n=0
for vals in itertools.product('SBO',repeat=len(unseen)):
    n+=1
    for u,v in zip(unseen,vals): cnt[(u,v)]+=1
print(n,cnt)
def rule(D,a,b,p):
    if a==0: return 'O'
    return 'S' if any({'b':b,'p':p}[x] for x in D) else 'B'
for tr in [train, {k:v for k,v in train.items() if k!=(1,0,1)}]:
    cons=[]
    for r in range(3):
        for D in itertools.combinations('bp',r):
            if all(rule(D,*k)==v for k,v in tr.items()): cons.append(D)
    print(cons, [[rule(D,*u) for u in unseen] for D in cons])
# Prop 23.1 example
print(0.7*0.06)
# gradient
qb,qp=0.4,0.3
print(1-(1-qb)*(1-qp), 1-qp, 1-qb)
