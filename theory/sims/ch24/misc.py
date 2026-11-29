import io,contextlib,math,itertools
with contextlib.redirect_stdout(io.StringIO()):
    from lgg import subsumes, lgg_clause, reduce_clause, show
from math import comb,log,ceil
for v,k in [(3,4),(4,4),(3,3)]:
    N=v+v*v+v+v
    L=sum(comb(N,j) for j in range(k+1))
    nb=(log(L)+log(20))/0.1
    print('v',v,'k',k,'N',N,'|L|',L,'ln',round(log(L),3),'n>=',round(nb,2),ceil(nb))
print('ln20',log(20))
# 3-coloring reduction
def graphclause(E):
    return (('h',()),frozenset(('e',(f'X{u}',f'X{v}')) for u,v in E))
cols=['r','g','b']
D=(('h',()),frozenset(('e',(a,b)) for a in cols for b in cols if a!=b))
C5=[(i,(i+1)%5) for i in range(5)]
K4=[(i,j) for i in range(4) for j in range(i+1,4)]
print('C5', subsumes(graphclause(C5),D)); print('K4', subsumes(graphclause(K4),D))
# noisy lgg exercise
T=(('seller',('X',)),frozenset({('timely',('X',)),('item',('X','Y')),('rot',('Y',)),('leak',('Y',))}))
e5=(('seller',('o5',)), frozenset({('timely',('o5',)),('item',('o5','i51')),('item',('o5','i52')),('rot',('i51',)),('leak',('i52',))}))
g=lgg_clause(T,e5); print(show(g)); print(show(reduce_clause(g)))
# FOIL info numbers
from math import log2
print('step0 timely',4*(log2(4/7)-log2(4/8)),'item',4*(log2(7/13)+1))
print('step1 item',4*(log2(7/12)-log2(4/7)))
print('step2 rot',5*(log2(5/7)-log2(7/12)),'step3 leak',4*(0-log2(5/7)))
print('log2 values', log2(4/7), log2(7/13), log2(7/12), log2(5/7))
