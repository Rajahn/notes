import itertools
etaS={(1,0):0.85,(1,1):0.95,(0,1):0.90,(0,0):0.15}
C={('S','S'):0,('S','B'):3,('S','O'):1,('B','S'):1,('B','B'):0,('B','O'):1,('O','S'):1,('O','B'):1,('O','O'):0}
def eta(a,b,p):
    if a==0: return {'S':0,'B':0,'O':1}
    s=etaS[(b,p)]; return {'S':s,'B':1-s,'O':0}
def post(q):  # q dict concept->prob (independent)
    out={}
    for a,b,p in itertools.product([0,1],[0,1],[0,1]):
        w=1
        for n,v in zip('abp',(a,b,p)): w*= q[n] if v else 1-q[n]
        out[(a,b,p)]=w
    return out
def best(q):
    P=post(q); pk={k:sum(P[c]*eta(*c)[k] for c in P) for k in 'SBO'}
    costs={yh:sum(pk[k]*C[(k,yh)] for k in pk) for yh in 'SBO'}
    yh=min(costs,key=costs.get); return yh,costs[yh],pk,costs
def voi(q,j):
    C0=best(q)[1]; e=0
    for v in (0,1):
        q2=dict(q); q2[j]=float(v); pr=q[j] if v else 1-q[j]
        if pr>0: e+=pr*best(q2)[1]
    return C0-e, e
def change(q,j):
    y0=best(q)[0]; ch=0
    for v in (0,1):
        q2=dict(q); q2[j]=float(v); pr=q[j] if v else 1-q[j]
        if best(q2)[0]!=y0: ch+=pr
    return ch
import sys
q={'a':float(sys.argv[1]),'b':float(sys.argv[2]),'p':float(sys.argv[3])}
y,c,pk,costs=best(q); print('pred',y,'cost',round(c,4),{k:round(v,4) for k,v in pk.items()},{k:round(v,4) for k,v in costs.items()})
for j in 'abp': print(j,'unc',abs(q[j]-0.5),'VOI',[round(x,4) for x in voi(q,j)],'Pchange',round(change(q,j),4))
# two-step joint
for pair in [('b','p'),('a','b'),('a','p')]:
    e=0
    for vs in itertools.product([0,1],repeat=2):
        q2=dict(q); pr=1
        for j,v in zip(pair,vs): q2[j]=float(v); pr*= q[j] if v else 1-q[j]
        e+=pr*best(q2)[1]
    print(pair,'joint VOI',round(c-e,4),'E',round(e,4))
