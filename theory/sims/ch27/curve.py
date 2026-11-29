exec(open('policy.py').read().split('import sys')[0])
import itertools, random
A=[(0.0,0.2),(0.8,0.25),(1.0,0.55)]
Bq=[(0.1,0.4),(0.5,0.2),(0.9,0.4)]
Pq=[(0.04,5/6),(0.8,1/6)]
print('prior a',sum(v*w for v,w in A),'b',sum(v*w for v,w in Bq),'p',sum(v*w for v,w in Pq))
def exp_after(q, policy, k):
    # expected cost after k sequential verifications chosen by policy (adaptive), exact over outcomes
    unc=[j for j in 'abp' if 0<q[j]<1]
    if k==0 or not unc: return best(q)[1]
    if policy=='random':
        return sum(exp_after_choice(q,j,policy,k) for j in unc)/len(unc)
    if policy=='unc': j=min(unc,key=lambda j:(abs(q[j]-.5),'abp'.index(j)))
    elif policy=='change': j=max(unc,key=lambda j:(change(q,j),-abs(q[j]-.5)))
    elif policy=='voi': j=max(unc,key=lambda j:(round(voi(q,j)[0],12),-abs(q[j]-.5)))
    elif policy=='opt':
        return min(exp_after_choice(q,j,policy,k) for j in unc)
    return exp_after_choice(q,j,policy,k)
def exp_after_choice(q,j,policy,k):
    e=0
    for v in (0,1):
        pr=q[j] if v else 1-q[j]
        if pr==0: continue
        q2=dict(q); q2[j]=float(v); e+=pr*exp_after(q2,policy,k-1)
    return e
for pol in ['random','unc','change','voi','opt']:
    row=[]
    for k in range(4):
        tot=0
        for (va,wa),(vb,wb),(vp,wp) in itertools.product(A,Bq,Pq):
            q={'a':va,'b':vb,'p':vp}; tot+=wa*wb*wp*exp_after(q,pol,k)
        row.append(round(tot,4))
    print(pol,row)
# number of uncertain concepts per case on average
nu=sum(wa*wb*wp*sum(1 for v in (va,vb,vp) if 0<v<1) for (va,wa),(vb,wb),(vp,wp) in itertools.product(A,Bq,Pq)); print('avg uncertain',nu)
# hard-threshold rule wu baseline (no intervention): threshold 0.5, cost under truth
tot=0
for (va,wa),(vb,wb),(vp,wp) in itertools.product(A,Bq,Pq):
    q={'a':va,'b':vb,'p':vp}
    ah=1 if va>=0.5 else 0; bh=1 if vb>=0.5 else 0; ph=1 if vp>=0.5 else 0
    yh='O' if ah==0 else ('S' if (bh or ph) else 'B')
    P=post(q); c=sum(P[cc]*sum(eta(*cc)[kk]*C[(kk,yh)] for kk in 'SBO') for cc in P)
    tot+=wa*wb*wp*c
print('hard rule wu thr0.5 cost',tot)
