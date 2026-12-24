from math import comb
S={'H (1182)':(1182,197,141,1,16),'Hist-313':(313,47,33,0,1),'new153':(153,14,7,0,5),'D (384)':(384,127,54,1,2),'Day1-308':(308,91,31,0,1)}
print('same B2 on every slice, per 100 tickets')
for k,(n,m,t,a,b) in S.items(): print(f'{k:10s} labelled M {100*m/n:5.1f}  caught {100*t/n:5.1f}  missed {100*(m-t)/n:5.1f}   recall {t/m:.1%}  precision {t/(t+a+b):.1%}')
def add(*ks): return tuple(sum(S[k][i] for k in ks) for i in range(5))
for name,ks in (('all history',('H (1182)','Hist-313','new153')),('all first-day',('D (384)','Day1-308'))):
    n,m,t,a,b=add(*ks); print(f'{name:14s} n {n} labelled M {m} = {100*m/n:.1f}  caught {t} = {100*t/n:.1f}  missed {100*(m-t)/n:.1f}  recall {t/m:.1%}')
def fisher(a,b,c,d):
    n=a+b+c+d; r=a+b; k=a+c; p=lambda x: comb(k,x)*comb(n-k,r-x)/comb(n,r); q=p(a); return sum(p(x) for x in range(max(0,r-(n-k)),min(r,k)+1) if p(x)<=q*(1+1e-9))
h=add('H (1182)','Hist-313','new153'); d=add('D (384)','Day1-308')
print('recall history against first day: p = %.1e; caught per ticket: p = %.2f; labelled M per ticket: p = %.1e'%(fisher(h[2],h[1]-h[2],d[2],d[1]-d[2]),fisher(h[2],h[0]-h[2],d[2],d[0]-d[2]),fisher(h[1],h[0]-h[1],d[1],d[0]-d[1])))
print('four facts all readable, if each is readable with q:',{q:round(q**4,3) for q in (.8,.85,.9,.95,.975)})
print('implied average per fact: 308 old readings %.1f%%, D old %.1f%%, D after zoomed re-read %.1f%%'%tuple(100*x**.25 for x in (44/91,72/127,85/127)))
print('to have 89 of 127 caught at the present 68-74%% conversion, provable must be %d-%d, i.e. per fact %.1f%%-%.1f%%'%(round(89/(63/85)),round(89/(58/85)),100*(89/(63/85)/127)**.25,100*min(1,(89/(58/85)/127))**.25))
for name,t in (('Strict',58),('Auto90',63)): print(name,'caught',t,'| provable not caught',81-t,'to',85-t,'| not provable 42 to 46')
print('308, v8.0: missed 64 = 38 in branches switched off + 23 fixed by texture and exemption (8 texture alone, 12 both, 3 rest) + 3 other; v7 count of misses: 8 no usable material, 16-17 nobody saw it, 34-39 seen but not certain')
