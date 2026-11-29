exec(open('curve.py').read().split("for pol in")[0])
def rule(a,b,p): return 'O' if a==0 else ('S' if (b or p) else 'B')
for J in ['', 'b','a','p','ab','bp','abp']:
    tot=0; dis=0
    for (va,wa),(vb,wb),(vp,wp) in itertools.product(A,Bq,Pq):
        w=wa*wb*wp; q={'a':va,'b':vb,'p':vp}
        P=post(q)
        for c,pc in P.items():
            if pc==0: continue
            z=[c[i] if j in J else (1 if q[j]>=0.5 else 0) for i,j in enumerate('abp')]
            e=eta(*c); yh=rule(*z)
            tot+=w*pc*sum(e[k]*C[(k,yh)] for k in e)
            if yh!=rule(*c): dis+=w*pc
    print(J,'cost',round(tot,4),'disagree',round(dis,4))
