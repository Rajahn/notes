import itertools, math
from fractions import Fraction as F
# population P0
etaS={(1,0):0.85,(1,1):0.95,(0,1):0.90,(0,0):0.15}
pb=0.5; pp=1/6; pa=0.75
C={('S','S'):0,('S','B'):3,('S','O'):1,('B','S'):1,('B','B'):0,('B','O'):1,('O','S'):1,('O','B'):1,('O','O'):0}
def eta(a,b,p):
    if a==0: return {'S':0,'B':0,'O':1}
    s=etaS[(b,p)]; return {'S':s,'B':1-s,'O':0}
def bayes(a,b,p):
    e=eta(a,b,p); costs={yh:sum(e[k]*C[(k,yh)] for k in e) for yh in 'SBO'}
    yh=min(costs,key=costs.get); return yh,costs[yh]
tot=0;tin=0
for a,b,p in itertools.product([0,1],[0,1],[0,1]):
    w=(pa if a else 1-pa)*(pb if b else 1-pb)*(pp if p else 1-pp)
    yh,c=bayes(a,b,p); print(a,b,p,yh,round(c,4),round(w,4)); tot+=w*c
    if a: tin+=w/pa*c
print('R*_phi abp overall',tot,'in-time',tin)
# rule wu check
for b,p in etaS: 
    print((b,p), 'rule wu', 'S' if (b or p) else 'B', bayes(1,b,p)[0])
# case: c_hat=(0.97,0.30,0.35)
print('case b0p1 cost predict B',3*0.9,'S',0.1)
