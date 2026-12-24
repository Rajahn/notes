"""What the published aggregate counts say when the target (precision P, recall R) is a parameter."""
from math import comb, ceil, floor
from fractions import Fraction as F
cdf=lambda k,n,p: sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
def lower(err,n,a=.05):                       # one-sided lower bound on precision
    lo,hi=0.,1.
    for _ in range(80):
        x=(lo+hi)/2
        if cdf(err,n,x)>a: lo=x
        else: hi=x
    return 1-lo
D={'B2':(54,1,2),'v8.1':(59,3,2),'Auto90 group':(60,4,2),'Auto90 purged':(63,4,2),'Strict group':(58,3,2),'Strict purged':(58,2,2)}
R={'B2':(31,0,1),'v8.1':(35,0,3),'Auto90':(34,0,2),'Strict':(36,1,1)}
G={'B2':(195,2,18),'Auto90 group':(201,5,18),'Auto90 purged':(204,5,18),'Strict group':(199,4,18),'Strict purged':(199,3,18)}
def line(n,c,M): t,a,b=c; return f'{n:14s} {t}/{a}/{b}  P {t/(t+a+b):.2%} (95% lower {lower(a+b,t+a+b):.1%})  R {t/M:.2%}'
print('== D, 127 M'); [print(line(k,v,127)) for k,v in D.items()]
print('== Day1-308, 91 M'); [print(line(k,v,91)) for k,v in R.items()]
print('== D out of fold + 308 (218 M)')
for a,b in (('B2','B2'),('v8.1','v8.1'),('Auto90 group','Auto90'),('Auto90 purged','Auto90'),('Strict group','Strict'),('Strict purged','Strict')):
    print(line(a,tuple(x+y for x,y in zip(D[a],R[b])),218))
print('== G, 324 M'); [print(line(k,v,324)) for k,v in G.items()]
print('H part of G for B2:',tuple(g-d for g,d in zip(G['B2'],D['B2'])),'P %.2f%% R %.1f%%'%(14100/158,14100/197),'| the 17 errors there: 1 N, 16 U')
print('== which program wins at each precision floor (highest recall among those that meet it)')
for P in (.80,.85,.90,.92,.93,.94,.95,.96):
    d=[(v[0],k) for k,v in D.items() if 'group' not in k and v[0]/sum(v)>=P]; r=[(v[0],k) for k,v in R.items() if v[0]/sum(v)>=P]
    print(f'P>={P:.0%}: D {max(d)[1]+" %.1f%%"%(max(d)[0]/1.27) if d else "none":24s} 308 {max(r)[1]+" %.1f%%"%(max(r)[0]/.91) if r else "none"}')
print('== price of one false hit implied by a precision floor: P/(1-P)',{p:round(p/(1-p),2) for p in (.8,.85,.9,.93,.95)})
print('== what a target needs on D (127 M). ceiling 81..85 provable today, 99 with every one-step ask answered in favour')
def need(P,Rr,start):
    T=ceil(F(str(Rr))*127); Fmax=floor(T*(1-F(str(P)))/F(str(P))); t,e=start; dt=T-t; df=Fmax-e
    return T,Fmax,dt,df,(dt/(dt+df) if dt>0 and df>=0 else None)
print('P/R    hits  false | share of provable 85 / 81 / 99 | purity of further hits from B2, from Auto90 purged, from Strict purged')
for P in (.95,.90,.85,.80):
    for Rr in (.50,.60,.70):
        T,Fm,*_=need(P,Rr,(54,3)); f=lambda s:(lambda x:('done' if x[2]<=0 and x[3]>=0 else 'n/a' if x[4] is None else f'{x[4]:.0%} (+{x[2]}/{x[3]})'))(need(P,Rr,s))
        print(f'{P:.0%}/{Rr:.0%}  {T:3d}  {Fm:3d}   | {T/85:.0%} / {T/81:.0%} / {T/99:.0%} | {f((54,3)):16s} {f((63,6)):16s} {f((58,4))}')
print('== where precision lands at 70% recall if further hits keep the purity seen so far')
for q in (.67,.75,.80,.854,.90): dt=35; df=dt*(1-q)/q; print(f'purity {q:.0%}: {89/(89+3+df):.1%}',end='; ')
print(); print('observed purity of new hits: D Auto90 9/12, Strict 4/5; 308 Auto90 3/4, Strict 5/6; together Auto90 12/16 = 75%%, Strict 9/11 = 82%%; 95%% lower %.0f%% and %.0f%%'%(100*lower(4,16),100*lower(2,11)))
print('== conversion of provable into caught:',{k:f'{v[0]/85:.0%}..{v[0]/81:.0%}' for k,v in D.items()})
for q in (.75,.80,.85,.90): print(f'at conversion {q:.0%}, 89 caught needs {ceil(89/q)} provable of 127 ({ceil(89/q)/127:.0%})',end='; ')
print(); print('best case if the 18 one-step asks are answered with probability a and conversion is .75/.80: ',{a:[round((83+18*a)*q/127,3) for q in (.75,.80)] for a in (.3,.5,.7,1)})
print('== tickets needed to show precision >= floor, one-sided 95%')
for P in (.85,.90):
    for true in (.93,.95,.97):
        if true<=P: continue
        for n in range(20,4000,5):
            k=-1
            while cdf(k+1,n,1-P)<=.05: k+=1          # largest error count that still proves it
            if k>=0 and cdf(k,n,1-true)>=.8: print(f'floor {P:.0%}, true {true:.0%}: {n} hits for 80% power (allows {k} errors)'); break
print('zero-error counts: P>=90%: 29 hits; new-hit purity >=85.4%:',next(n for n in range(1,99) if .854**n<=.05))
