"""Arithmetic on the aggregate counts printed in the three v8 reviews. No simulation."""
from math import comb, log, exp
def cdf(k,n,p): return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
def upper(k,n,conf=.95):  # one-sided Clopper-Pearson upper bound on error share
    if k==n: return 1.
    lo,hi=0.,1.
    for _ in range(80):
        m=(lo+hi)/2
        if cdf(k,n,m)>1-conf: lo=m
        else: hi=m
    return hi
def two(k,n,conf=.95):
    a=(1-conf)/2
    return 1-upper(n-k,n,1-a) if k else 0., upper(k,n,1-a)
pay=lambda c: c[0]-20*c[1]-2*c[2]
def show(name,c,m,base=None):
    t,n,u=c; h=t+n+u
    s=f'{name:34s} {t}/{n}/{u}  P {t/h:6.2%} (95% lower {1-upper(n+u,h):.1%})  R {t/m:6.2%}  +1/-20/-2 {pay(c):+4d}  surplus T-9F {t-9*(n+u):+d}'
    if base:
        d=[a-b for a,b in zip(c,base)]; k=sum(d)
        s+=f'  | new {d[0]:+d}/{d[1]:+d}/{d[2]:+d}'
        if k>0: s+=f' purity {d[0]/k:.0%} N share {d[1]/k:.0%} (95% upper {upper(d[1],k):.0%})'
        s+=f' payoff change {pay(c)-pay(base):+d}'
    print(s)
print('== D = Day1-Dev-384 out of fold (127 M)')
B=(54,1,2); show('B2 (G-fitted)',B,127); show('B2 (v8.1 table, E0)',(57,2,2),127)
for k,v in {'v8.1 purged':(59,3,2),'Auto90 group':(60,4,2),'Auto90 purged':(63,4,2),'Strict group':(58,3,2),'Strict purged':(58,2,2)}.items(): show(k,v,127,B)
print('   v8.2 against the other B2 fit of the same table:')
for k,v in {'Auto90 group':(60,4,2),'Auto90 purged':(63,4,2),'Strict group':(58,3,2),'Strict purged':(58,2,2)}.items(): show(k,v,127,(57,2,2))
print('== G out of fold (324 M) and what H therefore contributed')
GB=(195,2,18)
for k,g,d in [('Auto90 group',(201,5,18),(60,4,2)),('Auto90 purged',(204,5,18),(63,4,2)),('Strict group',(199,4,18),(58,3,2)),('Strict purged',(199,3,18),(58,2,2))]:
    print(f'{k:14s} D change {tuple(a-b for a,b in zip(d,B))}  G change {tuple(a-b for a,b in zip(g,GB))}  => H change {tuple((a-b)-(c-e) for a,b,c,e in zip(g,GB,d,B))}   G precision {g[0]/sum(g):.2%}')
print('H: M =',324-127,' B2 hits on H',(195-54,2-1,18-2),' missed M on H',324-127-141)
print('== Day1-308 (91 M, card A)')
R=(31,0,1); show('B2',R,91)
for k,v in {'v8.0 Auto90':(27,0,2),'v8.1':(35,0,3),'v8.2 Auto90':(34,0,2),'v8.2 Strict':(36,1,1)}.items(): show(k,v,91,R)
print('== Unseen-232 (69 M)')
R2=(24,0,1); show('B2',R2,69)
for k,v in {'v8.1':(28,0,3),'v8.2 Auto90':(27,0,2),'v8.2 Strict':(29,1,1)}.items(): show(k,v,69,R2)
print('== history slices'); show('Hist-313 B2 = v8.2 both',(33,0,1),47); show('new153 B2 = v8.2 both',(7,0,5),14); show('Hist-313 v8.1',(33,0,5),47,(33,0,1)); show('new153 v8.1',(8,0,8),14,(7,0,5))
print('== how many firings to expect on unread history')
for lab,f in [('Auto90 group',9),('Auto90 purged',12),('Strict group',6),('Strict purged',5)]:
    r=f/384
    print(f'{lab:14s} fires on D {f}/384 = {r:.2%}; expected on H 1182: {1182*r:.0f}; on Hist-313+new153 {466*r:.1f}; chance of none at all {exp(-1182*r):.1e} / {exp(-466*r):.1e}')
for lab,f in [('Auto90',4),('Strict',6)]:
    r=f/308; print(f'{lab:14s} fires on Day1-308 {f}/308 = {r:.2%}; expected on H {1182*r:.0f}; on Hist-313+new153 {466*r:.1f}; none {exp(-1182*r):.1e} / {exp(-466*r):.1e}')
print('== what 70% recall at 90% precision still needs on D')
need=-(-127*7//10); cap=(need-1e-9)//9 if need%9 else need//9
print('need TP',need,'and at most',int(need/9),'false hits')
for k,v in {'B2':B,'Auto90 group':(60,4,2),'Auto90 purged':(63,4,2),'Strict group':(58,3,2),'Strict purged':(58,2,2)}.items():
    dt=need-v[0]; df=int(need/9)-(v[1]+v[2]); print(f'{k:14s} needs +{dt} M with at most +{df} false: marginal precision >= {dt/(dt+df):.1%}')
print('== 90/70 against +1/-20/-2')
for n in range(0,10): 
    u=9-n; print(f'89 M, {n} N, {u} U: {89-20*n-2*u:+d}',end='; ')
print(); print('hits needed for 95% confidence, no error: P>=90%:',-(-log(.05)//log(.9)),' N share<1/21:',-(-log(.05)//log(20/21)))
for err in (2,4,6):
    n=err+1
    while upper(err,n)>.1: n+=1
    print(f'  P>=90% with {err} errors needs {n} hits ({(n-err)/n:.1%} observed)')
print('== ceiling numbers'); print('v8.1: provable 85, unprovable 42, sum',85+42,' v8.2: unprovable 46 -> provable',127-46,f'({(127-46)/127:.1%}); one-step 18 -> best case {(127-46+18)}/127 = {(127-46+18)/127:.1%}')
