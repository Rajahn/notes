from toy import *
R={v:postp(v) for v in V}
print('postb',[round(postb(u),4) for u in U],'postp',[round(R[v],4) for v in V])
tb={u:postb(u) for u in U}
print('bayes acc b',round(acc(tb,narrow,2),4),'acc p',round(acc(R,onlyv,3),4))
th0={'霉':.45,'软':.7,'好':.1}
for mode in ['hard','soft']:
  for use_a0 in [True,False]:
    thb,thp=dict(th0),dict(R); rows=[]
    for t in range(9):
        rows.append((t,round(acc(thb,narrow,2),4),{k:round(x,3) for k,x in thb.items()},round(vacc(thb,thp,narrow,onlyv,wu),4)))
        thb,thp=step(thb,thp,narrow,onlyv,mode=mode,use_a0=use_a0)
    print(mode,use_a0); [print(r) for r in rows]
