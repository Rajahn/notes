exec(open('policy.py').read().split('import sys')[0])
res=[]
grid=[0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.7,0.8,0.9]
for qb in grid:
  for qp in grid:
    q={'a':1.0,'b':qb,'p':qp}
    vb=voi(q,'b')[0]; vp=voi(q,'p')[0]
    ub=abs(qb-.5); up=abs(qp-.5)
    if vb>0.01 and vp>0.01 and ((ub<up and vp>vb+0.02) or (up<ub and vb>vp+0.02)):
      res.append((qb,qp,best(q)[0],round(best(q)[1],4),round(vb,4),round(vp,4)))
for r in res: print(r)
