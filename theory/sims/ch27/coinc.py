exec(open('curve.py').read().split("for pol in")[0])
def rule(a,b,p): return 'O' if a==0 else ('S' if (b or p) else 'B')
for (va,wa),(vb,wb),(vp,wp) in itertools.product(A,Bq,Pq):
    q={'a':va,'b':vb,'p':vp}; th=[1 if q[j]>=0.5 else 0 for j in 'abp']
    y,c,_,costs=best(q); print(va,vb,vp,round(wa*wb*wp,4),'bayes',y,round(c,4),'rule',rule(*th),round(costs[rule(*th)],4))
