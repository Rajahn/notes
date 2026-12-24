"""Same synthetic receipts, three rule families: single-core DNF with vetoes, searched pairs, within-mechanism vote count.
Question: when does counting votes inside one latent beat OR-ing single noisy observers? All rates are assumptions."""
import numpy as np, itertools, sys, math
seed=int(sys.argv[1]); reps=int(sys.argv[2]); rng=np.random.default_rng(seed)
PI=np.array([.27,.43,.30]); K,R,V=9,13,11; MECH=np.array([.24,.18,.12,.12,.10,.08,.06,.05,.05]); HARD=np.array([1,1,1,0,0,0,0,0,0],bool)
FAM=np.array([0,0,0,0,1,1,1,2,2,2,3,3,4]); COMB=[c for s in range(3) for c in itertools.combinations(range(V),s)]
def draw(n,tau,vn,vm,rc,rf=.2):
    y=rng.choice(3,n,p=PI); mech=rng.choice(K,n,p=MECH); look=(y>0)&(rng.random(n)<.35); X=np.zeros((n,K*R),bool)
    C=rng.normal(size=n)
    for k in range(K):
        on=mech==k; m=np.where(on&(y==0),1.3,np.where(on&look,.25 if HARD[k] else -.6,-1.6))
        F=rng.normal(size=(n,5)); e=rng.normal(size=(n,R))
        X[:,k*R:(k+1)*R]=m[:,None]+math.sqrt(rc)*C[:,None]+math.sqrt(rf)*F[:,FAM]+math.sqrt(1-rc-rf)*e>tau[None]
    v=rng.random((n,V))<np.where((y==0)[:,None],vm[None],np.where(look[:,None],vn[None],.05))
    return y,X,v
def score(y,F): t,n,u=[int((F&(y==l)).sum()) for l in range(3)]; return t,n,u
def greedy(y,X,v,pairs,min_tp,maxr):
    cand=[]
    for i,c in enumerate(COMB):
        ok=~v[:,list(c)].any(1) if c else np.ones(len(y),bool)
        T=[(lambda A:(A.T@A).round())(X[ok&(y==l)].astype(np.float32)) for l in range(3)]
        good=(T[1]==0)&(T[0]>=min_tp)&(T[0]>=.9*(T[0]+T[1]+T[2]))
        ab=np.argwhere(np.triu(good,1)) if pairs else np.argwhere(np.diag(np.diag(good)))
        cand+=[(-(T[0][a,b]-2*T[2][a,b]),len(c),i,a,b) for a,b in ab]
    cand.sort(); cand=cand[:1200]; cover=np.zeros(len(y),bool); out=[]
    masks=[(X[:,a]&X[:,b]&(~v[:,list(COMB[i])].any(1) if COMB[i] else True),(i,a,b)) for _,_,i,a,b in cand]
    for _ in range(maxr):
        best=max(((int(((m&~cover)&(y==0)).sum())-2*int(((m&~cover)&(y==2)).sum()),j) for j,(m,_) in enumerate(masks)),default=(0,0))
        if best[0]<=0: break
        cover|=masks[best[1]][0]; out.append(masks[best[1]][1])
    return lambda X,v: np.any([X[:,a]&X[:,b]&(~v[:,list(COMB[i])].any(1) if COMB[i] else True) for i,a,b in out],0) if out else np.zeros(len(X),bool)
def votes(X,byfam):
    Z=X.reshape(len(X),K,R)
    return np.stack([Z[:,:,FAM==f].any(2) for f in range(5)],2).sum(2) if byfam else Z.sum(2)
def count(y,X,v,byfam):
    c=votes(X,byfam).max(1); s=v.sum(1); best=(0,None)
    for a in range(1,14):
        for b in range(0,4):
            t,n,u=score(y,(c>=a)&(s<=b)); 
            if n==0 and t-2*u>best[0]: best=(t-2*u,(a,b))
    if best[1] is None: return lambda X,v: np.zeros(len(X),bool)
    a,b=best[1]; return lambda X,v:(votes(X,byfam).max(1)>=a)&(v.sum(1)<=b)
print('seed',seed)
for rc in (0.,.3,.6):
    A={k:[] for k in ('single+veto min5','pairs+veto min2','role votes','family votes','single OR role votes')}
    for r in range(reps):
        tau=rng.uniform(1.5,2.4,R); vn=rng.uniform(.1,.5,V); vm=rng.uniform(.02,.10,V)
        dev=draw(661,tau,vn,vm,rc); big=draw(40000,tau,vn,vm,rc)
        f={'single+veto min5':greedy(*dev,False,5,9),'pairs+veto min2':greedy(*dev,True,2,9),'role votes':count(*dev,False),'family votes':count(*dev,True)}
        s,c=f['single+veto min5'],f['role votes']; f['single OR role votes']=lambda X,v:s(X,v)|c(X,v)
        for k,g in f.items():
            t,n,u=score(big[0],g(big[1],big[2])); A[k].append((t/(big[0]==0).sum(),n/max(1,t+n+u),(t-20*n-2*u)*1000/len(big[0])))
    for k,x in A.items(): x=np.array(x); print('%.1f|%s|%.4f|%.4f|%.2f'%(rc,k,*x.mean(0)))
