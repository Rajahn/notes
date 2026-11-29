from toy import *
R={v:postp(v) for v in V}
tw={(u,v):postb(u) for u in U for v in V}
print('truth wide acc', acc(tw,wide,2), 'vacc wu', vacc(tw,R,wide,onlyv,wu),'vacc jia', vacc(tw,R,wide,onlyv,jia))
for kbname,kb in [('jia',jia),('wu',wu)]:
  for mode in ['hard','soft']:
    thb,thp=dict(tw),dict(R)
    for t in range(30): thb,thp=step(thb,thp,wide,onlyv,kb=kb,mode=mode)
    print(kbname,mode,'accb',round(acc(thb,wide,2),4),{k:round(x,3) for k,x in thb.items()},
      'vacc with jia',round(vacc(thb,thp,wide,onlyv,jia),4),'vacc with wu',round(vacc(thb,thp,wide,onlyv,wu),4))
# fraction wrong labels under jia with perfect perception
print('Pr(a=1,b=0,p=1)', 0.8*0.6*0.2, 'share of b=0', 0.8*0.6*0.2/0.6)
# FP rate of b reading: Pr(read1|b=0)
def fpr(th,key):
    return sum(c[0] for c in CASES if c[2]==0 and th[key(c[4],c[5])]>=.5)/0.6
def tpr(th,key):
    return sum(c[0] for c in CASES if c[2]==1 and th[key(c[4],c[5])]>=.5)/0.4
thb,thp=dict(tw),dict(R)
for t in range(30): thb,thp=step(thb,thp,wide,onlyv,kb=jia,mode='soft')
print('truth fpr tpr',fpr(tw,wide),tpr(tw,wide),'jia-learned',fpr(thb,wide),tpr(thb,wide))
# fpr restricted to v=渗
print('fpr among b=0 & v=渗', sum(c[0] for c in CASES if c[2]==0 and c[5]=='渗' and thb[(c[4],c[5])]>=.5)/sum(c[0] for c in CASES if c[2]==0 and c[5]=='渗'))
