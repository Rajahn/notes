from data import *
from itertools import combinations
n=len(D)
T=[]
for x in D:
    t=set()
    for j,nm in enumerate('abpg'):
        t.add(nm if x[j] else '¬'+nm)
    T.append(frozenset(t))
items=sorted(set().union(*T))
def supp(s): return sum(1 for t in T if s<=t)
minc=4
L1=[frozenset([i]) for i in items if supp(frozenset([i]))>=minc]
print('items',len(items),{i:supp(frozenset([i])) for i in items})
print('L1',sorted(''.join(sorted(s)) for s in L1))
Lk=L1; k=1; allfreq=list(L1)
while Lk:
    k+=1
    # join
    cand=set()
    Ls=set(Lk)
    for A in Lk:
        for B in Lk:
            U=A|B
            if len(U)==k: cand.add(U)
    joined=len(cand)
    # prune by subsets
    pr=[c for c in cand if all(frozenset(s) in Ls for s in combinations(c,k-1))]
    # complementary literal itemsets never occur; count
    freq=[c for c in pr if supp(c)>=minc]
    naive=len(list(combinations(items,k)))
    print('k',k,'naive',naive,'joined',joined,'after-prune',len(pr),'frequent',len(freq))
    print('   ',sorted('∧'.join(sorted(s)) +':'+str(supp(s)) for s in freq))
    Lk=freq; allfreq+=freq
print('total frequent',len(allfreq))
# association rules -> S
for s in [frozenset(['b','g']),frozenset(['p']),frozenset(['b']),frozenset(['¬a'])]:
    cs=[i for i,t in enumerate(T) if s<=t]
    for lab in 'SBO':
        k=sum(1 for i in cs if D[i][4]==lab)
        if k: print(set(s),'->',lab,'supp',k,'/',n,'conf',k,'/',len(cs))
