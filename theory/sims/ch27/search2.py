exec(open('policy.py').read().split('import sys')[0])
grid=[0.02,0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.7,0.8,0.9,0.95]
for qa in [0.6,0.7,0.8,0.9,0.95]:
 for qb in grid:
  for qp in grid:
    q={'a':qa,'b':qb,'p':qp}
    v={j:voi(q,j)[0] for j in 'abp'}; u={j:abs(q[j]-.5) for j in 'abp'}
    ju=min(u,key=u.get); jv=max(v,key=v.get)
    if ju!=jv and v[jv]>v[ju]+0.03 and v[ju]>0.005:
      print(qa,qb,qp,best(q)[0],round(best(q)[1],4),{j:round(v[j],4) for j in v})
