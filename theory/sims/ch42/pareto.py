from c24 import trees, evaluate, front, dom
from itertools import product
import math
T=trees([0,1,2])
allpts=[];H=0
for t in T:
    Ls,opts=evaluate(t,3); H+=3**len(Ls)
    for ch in product(*opts):
        E=sum(o[1] for o in ch); A=sum(o[2] for o in ch); R=sum(o[3] for o in ch)/24
        allpts.append((E,len(Ls),R,A))
print('|H| (tree,label) pairs',H, 'ln',math.log(H))
EA=sorted(set((p[0],p[3]) for p in allpts)); F=front(EA); print('EA front',F)
for d in [0.1,0.2,0.25,0.3,0.375,0.4,0.5]:
    vals=[(E+d*A,(E,A)) for E,A in EA]; m=min(v for v,_ in vals)
    print('d',d,'min',round(m,3),[p for v,p in vals if abs(v-m)<1e-9])
# eps-constraint
for amax in [0,4,6,7,8,12]:
    feas=[(E,A) for E,A in EA if A<=amax]; m=min(E for E,A in feas)
    print('A<=',amax,'minE',m,'solutions',sorted(p for p in feas if p[0]==m))
# hypervolume 2D with ref (10,24)? use E in [0,10], A in [0,24]; minimization; ref point r=(11,25)
def hv(P,r):
    P=sorted(P); h=0; prevA=r[1]
    for E,A in P:   # sorted by E ascending, A descending on front
        pass
    # sweep by E ascending
    P=sorted(P,key=lambda p:p[0]); h=0
    for i,(E,A) in enumerate(P):
        En=P[i+1][0] if i+1<len(P) else r[0]
        h+=(En-E)*(r[1]-A)
    return h
r=(10,24)
print('HV full',hv(F,r))
sup=[(6,0),(3,8),(2,12),(1,16),(0,20)]
print('HV supported',hv(sup,r), 'HV vertices only', hv([(6,0),(3,8),(0,20)],r))
# crowding distance on F (normalized by ranges)
def crowd(P):
    n=len(P); d=[0.0]*n
    for k in range(2):
        idx=sorted(range(n),key=lambda i:P[i][k]); lo=P[idx[0]][k]; hi=P[idx[-1]][k]
        d[idx[0]]=d[idx[-1]]=float('inf')
        for a in range(1,n-1):
            d[idx[a]]+= (P[idx[a+1]][k]-P[idx[a-1]][k])/(hi-lo)
    return d
print('crowding',list(zip(F,[round(x,3) for x in crowd(F)])))
