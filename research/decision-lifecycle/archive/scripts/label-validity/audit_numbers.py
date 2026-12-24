from math import comb, sqrt
def cdf(k,n,p): return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(0,k+1))
print('== two label sets on the same tickets (older system)')
tot=[0]*4
for name,n,a,b,dis in (('384 outer folds',384,72,95,47),('160 review',160,30,33,17)):
    both=(a+b-dis)/2; assert both==int(both); both=int(both)
    po=1-dis/n; pe=(a/n)*(b/n)+(1-a/n)*(1-b/n)
    print(f'{name}: original {a}, majority {b}, both {both}; one as answer for the other: precision/recall {both/a:.1%}/{both/b:.1%} or {both/b:.1%}/{both/a:.1%}; agreement on liable {2*both/(a+b):.1%}; overall agreement {po:.1%}; kappa {(po-pe)/(1-pe):.2f}; ratio {b/a:.2f}')
    for i,x in enumerate((n,a,b,both)): tot[i]+=x
n,a,b,both=tot; print('together',tot,f'{both/a:.1%}/{both/b:.1%}, agreement on liable {2*both/(a+b):.1%}, ratio {b/a:.2f}')
print('fold 1 alone: 24 against 38 of 128, ratio %.2f'%(38/24))
print('missed by all six versions: 48, liable in both label sets 30, disputed %.1f%%'%(100*18/48))
print('\n== what if the gap is only a matter of scale')
h=(1182+313,197+47,141+33); d=(384+308,127+91,54+31)
sh=h[1]/h[0]; sd=d[1]/d[0]
print(f'history share {sh:.1%}, first day {sd:.1%}')
print(f'first day on the history scale: {d[0]*sh:.0f} liable instead of {d[1]}, B2 recall {d[2]/(d[0]*sh):.0%}; {d[1]-d[0]*sh:.0f} of {d[1]-d[2]} missed would turn, i.e. {(d[1]-d[0]*sh)/(d[1]-d[2]):.0%}')
print(f'history on the first-day scale: {h[0]*sd:.0f} liable instead of {h[1]}, so {h[0]*sd-h[1]:.0f} of {h[0]-h[1]} non-liable = {(h[0]*sd-h[1])/(h[0]-h[1]):.1%} were under-called; B2 recall there {h[2]/(h[0]*sd):.0%}')
print('\n== re-reading only the misses')
for name,tp in (('Auto90',63),('Strict',58)):
    miss=127-tp; flip=round(miss*18/48); print(f'{name}: recall {tp/127:.1%}; if {flip} of {miss} misses are re-read as undecided: {tp/(127-flip):.1%}')
print('\n== can 60 tickets per group tell the cases apart')
for p in (.02,.05,.181): print(f'history non-liable, true under-called share {p:.1%}: at least 6 of 60 seen with prob {1-cdf(5,60,p):.1%}; at most 3 of 60 {cdf(3,60,p):.1%}')
for p in (.21,.6,.9): print(f'first-day misses, share that stays liable {p:.0%}: fewer than 30 of 60 stay {cdf(29,60,p):.1%}; at least 48 of 60 stay {1-cdf(47,60,p):.1%}; 95%% half-width {1.96*sqrt(p*(1-p)/60):.0%}'.replace('%%','%'))
print('\n== hidden settled tickets: catching a reader who drifts')
for n in (20,30,40):
    for loose in (.15,.2,.3):
        k=next(k for k in range(n) if 1-cdf(k-1,n,.05)<=.05)
        print(f'{n} undecided tickets, alarm at {k} called liable: a sound reader (5%) alarmed {1-cdf(k-1,n,.05):.1%}, a loose reader ({loose:.0%}) caught {1-cdf(k-1,n,loose):.0%}')
print('\n== how much label error 90/70 can stand; true system 95/75, liable share 20%')
for al,be in ((0,0),(.03,.005),(.03,.0125),(.05,.0125),(.05,.02),(.1,.025)):
    pi,P,R=.2,.95,.75; hit=pi*R; fp=hit*(1-P)/P
    lab=pi*(1-al)+(1-pi)*be; th=hit*(1-al)+fp*be
    both=pi*(1-al)**2+(1-pi)*be**2
    print(f'liable called other {al:.1%}, other called liable {be:.2%} ({(1-pi)*be/lab:.1%} of liable labels): measured {th/(hit+fp):.1%}/{th/lab:.1%}; two such readers agree on liable {both/lab:.1%}')
print('\n== four facts, two readers agree on each with q -> on the verdict'); print({q:round(q**4,3) for q in (.9,.95,.97)})
print('\n== clean liable labels: errors allowed in a random re-read to show error share <=5% / <=3%')
for lim in (.05,.03): print(lim,[(n,max((k for k in range(n) if cdf(k,n,lim)<=.05),default=None)) for n in (59,93,99,124,150,200)])
