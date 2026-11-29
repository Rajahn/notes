# 8 cases: (a,b,y)
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
def c(y,yh):
    if y==yh: return 0
    if y=='S' and yh=='B': return 3
    return 1
def jia(a,b): return 'O' if a==0 else ('S' if b==1 else 'B')
def yi(a,b): return 'O' if a==0 else 'S'
print('jia',sum(c(y,jia(a,b)) for a,b,y in cases)/8)
print('yi',sum(c(y,yi(a,b)) for a,b,y in cases)/8)
# collision bound
from collections import defaultdict
g=defaultdict(list)
for a,b,y in cases: g[(a,b)].append(y)
L=sum(min(sum(c(y,k) for y in ys) for k in 'SBO') for ys in g.values())
print('L',L/8)
# end-to-end optimal reader for rule jia: per case choose v minimizing cost
tot=0;agree=0;reads=[]
for i,(a,b,y) in enumerate(cases,1):
    best=min((c(y,jia(a,v)),-(v==b),v) for v in (0,1))
    tot+=best[0]; v=best[2]; reads.append(v); agree+=(v==b)
print('e2e cost',tot/8,'reads',reads,'agree',agree/8)
# for a=0 cases reader is non-pivotal: tie; we chose true value via tie-break
# joint over rule {jia, yi} x reader any function:
# bootstrap with perfect reader under jia: kept cases
print('kept perfect', [i for i,(a,b,y) in enumerate(cases,1) if jia(a,b)==y])
# pivotal cases
print('pivotal', [i for i,(a,b,y) in enumerate(cases,1) if jia(a,0)!=jia(a,1)])
