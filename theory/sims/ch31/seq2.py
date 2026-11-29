from model import *
import hs
C=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]
for obs in [{(5,1):0},{(5,1):0,(8,1):1},{(5,1):0,(8,1):1,(2,1):1}]:
    isc=lambda okset,obs=obs: consistent(set(C)-set(okset),obs=obs)
    print({k[0]+1:v for k,v in obs.items()}, 'SD+OBS consistent (all AB):', consistent(set(C),obs=obs))
    if consistent(set(C),obs=obs):
        cf,ds=hs.hsdag(C,isc); print('  diagnoses',show(ds))
# L_phi on readings and truth (0-1)
from collections import defaultdict
def L(facts):
    g=defaultdict(list)
    for f,(r,y) in zip(facts,cases): g[f].append(y)
    return sum(len(v)-max(v.count(k) for k in set(v)) for v in g.values())/len(cases)
print('L on readings',L([r for r,y in cases]),'L on truth',L(truth))
# rule 戊 errors on truth
def wu(v):
    a,b,p=v
    return 'O' if a==0 else ('S' if (b or p) else 'B')
print('rule 戊 errors on truth', [i+1 for i,(v,(r,y)) in enumerate(zip(truth,cases)) if wu(v)!=y])
print('rule 甲 errors on truth', [i+1 for i,(v,(r,y)) in enumerate(zip(truth,cases)) if LAB[leaf(v)]!=y])
