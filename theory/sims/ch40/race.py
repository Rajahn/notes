"""Racing four rules on a stream of verified cases. costs: c(S,B)=3, other errors 1."""
import numpy as np, math
rng=np.random.default_rng(3)
# case types: (prob, P(y=S), P(y=B), P(y=O)), facts (a,b,p)
types=[((0,0,0),0.25,(0,0,1)),((1,1,0),0.30,(0.8,0.2,0)),((1,0,1),0.05,(0.9,0.1,0)),((1,0,0),0.40,(0.15,0.85,0))]
def cost(y,yh):
    if y==yh: return 0
    return 3 if (y=='S' and yh=='B') else 1
rules={'甲':lambda a,b,p:'O' if a==0 else ('S' if b else 'B'),
       '乙':lambda a,b,p:'O' if a==0 else 'S',
       '丙':lambda a,b,p:'B',
       '戊':lambda a,b,p:'O' if a==0 else ('S' if (b or p) else 'B')}
names=list(rules)
# enumerate outcomes
outs=[];probs=[]
for f,pr,ys in types:
    for y,py in zip('SBO',ys):
        if py>0: outs.append([cost(y,rules[n](*f)) for n in names]); probs.append(pr*py)
outs=np.array(outs,float); probs=np.array(probs)
R=outs.T@probs; print(dict(zip(names,R.round(4))), "sum p",probs.sum())
# variance of differences vs best (戊)
b=names.index('戊')
for i,n in enumerate(names):
    d=outs[:,i]-outs[:,b]; m=d@probs; v=(d*d)@probs-m*m
    print(n,"diff mean",round(m,4),"var",round(v,4),"P(diff!=0)",round(probs[d!=0].sum(),4), "var cost",round((outs[:,i]**2)@probs-R[i]**2,4))
K=4; delta=0.05
def hoef_race(T=200000):
    idx=rng.choice(len(probs),size=T,p=probs); C=outs[idx]
    S=np.cumsum(C,0); t=np.arange(1,T+1)[:,None]; m=S/t
    r=3*np.sqrt(np.log(4*K*t**2/delta)/(2*t))
    alive=np.ones(K,bool); elim_at=[None]*K
    for s in range(T):
        best=np.min(np.where(alive,m[s],np.inf))
        kill=alive & (m[s]-r[s]>best+r[s])
        for j in np.where(kill)[0]: elim_at[j]=s+1
        alive&=~kill
        if alive.sum()==1: return s+1, names[int(np.where(alive)[0][0])], elim_at
    return None,None,elim_at
def eb_race(T=40000):
    idx=rng.choice(len(probs),size=T,p=probs); C=outs[idx]
    S=np.cumsum(C,0); Q=np.cumsum(C[:,:,None]-C[:,None,:],0); Q2=np.cumsum((C[:,:,None]-C[:,None,:])**2,0)
    alive=np.ones(K,bool); elim_at=[None]*K
    for s in range(1,T):
        t=s+1
        mean=Q[s]/t  # mean of (c_i - c_j)
        # sample variance of scaled diff (d+3)/6
        var=(Q2[s]-t*mean**2)/(t-1)/36
        var=np.maximum(var,0)
        dt=6*delta/(math.pi**2*K*(K-1)*t*t)
        lev=math.log(2/dt)
        rad=6*(np.sqrt(2*var*lev/t)+7*lev/(3*(t-1)))
        # eliminate j if some alive i has mean(c_j - c_i) > rad
        kill=np.zeros(K,bool)
        for j in range(K):
            if not alive[j]: continue
            for i in range(K):
                if i!=j and alive[i] and mean[j,i]>rad[j,i]: kill[j]=True
        for j in np.where(kill)[0]: elim_at[j]=t
        alive&=~kill
        if alive.sum()==1: return t, names[int(np.where(alive)[0][0])], elim_at
    return None,None,elim_at
import sys
meth=sys.argv[1]; Rn=int(sys.argv[2])
f={'h':hoef_race,'eb':eb_race}[meth]
res=[f() for _ in range(Rn)]
ts=np.array([r[0] for r in res if r[0]]); w=[r[1] for r in res]
print(meth,"finished",len(ts),"median",np.median(ts),"mean",ts.mean(),"p10 p90",np.percentile(ts,[10,90]),"winners",{n:w.count(n) for n in set(w)})
el=np.array([[e if e else np.nan for e in r[2]] for r in res],float)
print("median elimination time per rule",dict(zip(names,np.nanmedian(el,0))))
