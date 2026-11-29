import qx, math, itertools
# Ex 31.5: n=8, conflict {c3,c6}
names=['c%d'%i for i in range(1,9)]
conf=[frozenset({'c3','c6'})]
cnt=[0]; log=[]
def isc(S):
    cnt[0]+=1; r=not any(c<=set(S) for c in conf); log.append((list(S),r)); return r
X=qx.quickxplain(names,isc); print(X,cnt[0]); 
for l in log: print(l)
print('bound', 2+2*2*math.ceil(math.log2(8)))
# Ex 31.8: M2 + label components, all verified
from model import *
def consistent_lab(ab,obs):
    # like model.consistent but with label comps ('Y',i): OK -> y_i = g*(z_i) only if F OK...
    # Here: case i constraint: if F_{z_i} OK and Y_i OK -> y_i = g*(z_i)
    ab=set(ab); fixed={};free=[]
    for v in CELLS:
        if ('L',leaf(v)) in ab: free.append(v)
        else: fixed[v]=LAB[leaf(v)]
    zs=[]
    for i,(rd,y) in enumerate(cases):
        z=(rd[0],obs[(i,1)],rd[2]); 
        if obs[(i,1)]!=rd[1] and ('R',i,1) not in ab: return False
        zs.append(z)
    for assign in itertools.product(Y,repeat=len(free)):
        g=dict(fixed); g.update(zip(free,assign))
        if all((('F',zs[i]) in ab) or (('Y',i) in ab) or g[zs[i]]==y for i,(rd,y) in enumerate(cases)): return True
    return False
obs={(i,1):truth[i][1] for i in range(N)}
Cl=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]+[('F',v) for v in CELLS]+[('Y',i) for i in range(N)]
import hs
def nm2(c): return 'Y%d'%(c[1]+1) if c[0]=='Y' else nm(c)
isc2=lambda okset: consistent_lab(set(Cl)-set(okset),obs)
cf,ds=hs.hsdag(Cl,isc2)
print('conflicts',sorted('{'+','.join(sorted(map(nm2,c)))+'}' for c in cf))
print('diagnoses',sorted('{'+','.join(sorted(map(nm2,c)))+'}' for c in ds))
