exec(open('curve.py').read().split("for pol in")[0])
def rule(a,b,p): return 'O' if a==0 else ('S' if (b or p) else 'B')
err={'a':0,'b':0,'p':0}; dis=0; tot_hard=0; tot_full=0
dis_after_a=0
for (va,wa),(vb,wb),(vp,wp) in itertools.product(A,Bq,Pq):
    w=wa*wb*wp; q={'a':va,'b':vb,'p':vp}
    th=tuple(1 if q[j]>=0.5 else 0 for j in 'abp')
    P=post(q)
    for c,pc in P.items():
        if pc==0: continue
        for j,i in zip('abp',range(3)):
            if th[i]!=c[i]: err[j]+=w*pc
        if rule(*th)!=rule(*c): dis+=w*pc
        e=eta(*c)
        tot_hard+=w*pc*sum(e[k]*C[(k,rule(*th))] for k in e)
        tot_full+=w*pc*sum(e[k]*C[(k,rule(*c))] for k in e)
print('per-concept err',err,'sum',sum(err.values()))
print('disagree',dis,'hard',tot_hard,'full',tot_full,'gap',tot_hard-tot_full,'bound',3*dis, 3*sum(err.values()))
