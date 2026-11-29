PAIRS=True
import numpy as np, sys
NOISE=0.03; LABEL_FLIP=0.10
N_TR, N_SEL, N_TE = 200, 200, 5000
ROUNDS=25; BATCH=4
P_USEFUL, P_USELESS = 0.2, 0.4   # remainder case-specific
N_USELESS=40; S_MIN=8; ETA=0.01; MAXD=5

def gen(n, rng, U):
    u = (rng.random((n,4)) < np.array([0.5,0.15,0.3,0.4])).astype(int)
    y = (((u[:,0]==1)&~((u[:,2]==1)&(u[:,3]==1))) | (u[:,1]==1)).astype(int)
    flip = rng.random(n) < LABEL_FLIP
    y = np.where(flip,1-y,y)
    # pool true values
    prox2 = np.where(rng.random(n)<0.10, 1-u[:,1], u[:,1])
    prox3 = np.where(rng.random(n)<0.15, 1-u[:,2], u[:,2])
    useless = (rng.random((n,N_USELESS)) < U).astype(int)
    true = np.column_stack([u, prox2, prox3, useless])
    return true, y

def read(true, rng):
    f = rng.random(true.shape) < NOISE
    return np.where(f, 1-true, true)

def gini_split_tree(X, y, depth):
    # returns tree as nested tuples
    n=len(y)
    if n==0: return ('leaf',0)
    m=int(round(y.mean()+1e-9)) if y.mean()!=0.5 else 1
    if depth==0 or y.min()==y.max(): return ('leaf',m)
    best=None; p=y.mean(); base=n*2*p*(1-p)
    for j in range(X.shape[1]):
        a=X[:,j]==1; n1=a.sum(); n0=n-n1
        if n1==0 or n0==0: continue
        p1=y[a].mean(); p0=y[~a].mean()
        imp=n1*2*p1*(1-p1)+n0*2*p0*(1-p0)
        if best is None or imp<best[0]-1e-12: best=(imp,j)
    if best is None or best[0]>=base-1e-12: return ('leaf',m)
    j=best[1]; a=X[:,j]==1
    return ('node',j,gini_split_tree(X[~a],y[~a],depth-1),gini_split_tree(X[a],y[a],depth-1))

def predict(t, X):
    out=np.empty(len(X),int)
    def rec(t, idx):
        if t[0]=='leaf': out[idx]=t[1]; return
        a=X[idx,t[1]]==1
        rec(t[2], idx[~a]); rec(t[3], idx[a])
    rec(t, np.arange(len(X))); return out

def collision(Xb, y):
    # 0-1 collision bound and unseparated opposite pairs
    keys={}
    for i,row in enumerate(map(tuple,Xb)):
        keys.setdefault(row,[0,0])[y[i]]+=1
    L=sum(min(v) for v in keys.values())/len(y)
    unsep=sum(v[0]*v[1] for v in keys.values())
    groups=keys
    return L, unsep

def largest_group(Xb,y):
    keys={}
    for i,row in enumerate(map(tuple,Xb)):
        keys.setdefault(row,[]).append(i)
    best=max(keys.values(), key=lambda idx: (min((y[idx]==0).sum(),(y[idx]==1).sum()), len(idx)))
    return np.array(best)

def pairs_new(Xb, col, y):
    # new separated opposite pairs from adding col
    _,u0=collision(Xb,y); _,u1=collision(np.column_stack([Xb,col]),y)
    return u0-u1

def run(seed, minsup, holdout, rounds=ROUNDS, eta=None):
    global ETA
    if eta is not None: ETA=eta
    rng=np.random.default_rng(seed)
    U=rng.uniform(0.2,0.6,N_USELESS)
    Ttr,ytr=gen(N_TR,rng,U); Tse,yse=gen(N_SEL,rng,U); Tte,yte=gen(N_TE,rng,U)
    Rtr,Rse,Rte=read(Ttr,rng),read(Tse,rng),read(Tte,rng)
    bank_tr=[Rtr[:,0]]; bank_se=[Rse[:,0]]; bank_te=[Rte[:,0]]; kinds=['U']; acc_useful=[]; waitpool=[]
    used=set([0]); useless_left=list(range(6,6+N_USELESS)); rng.shuffle(useless_left)
    def fit():
        Xtr=np.column_stack(bank_tr); t=gini_split_tree(Xtr,ytr,MAXD); return t
    t=fit()
    def acc(t, bank, y): return (predict(t,np.column_stack(bank))==y).mean()
    hist=[]; measured=0
    cur_sel=acc(t,bank_se,yse)
    def record():
        Xtr=np.column_stack(bank_tr); L,un=collision(Xtr,ytr)
        hist.append((L, un, acc(t,bank_tr,ytr), acc(t,bank_te,yte), kinds.count('U'), kinds.count('N'), kinds.count('C'), measured))
    record()
    for r in range(rounds):
        Xtr=np.column_stack(bank_tr)
        G=largest_group(Xtr,ytr)
        cands=[]
        for b in range(BATCH):
            z=rng.random()
            if z<P_USEFUL:
                avail=[j for j in range(1,6) if j not in used]
                if avail:
                    j=rng.choice(avail); cands.append(('U',j)); continue
                z=P_USEFUL+0.01
            if z<P_USEFUL+P_USELESS and useless_left:
                cands.append(('N',useless_left.pop())); continue
            # case-specific: 1-2 minority-label cases in largest group
            g=G; ys=ytr[g]; mino=0 if (ys==0).sum()<(ys==1).sum() else 1
            pool=g[ys==mino]
            if len(pool)==0: pool=g
            k=max(1,int(round(len(pool)*rng.uniform(0.3,1.0))))
            pick=rng.choice(pool,k,replace=False)
            ctr=np.zeros(N_TR,int); ctr[pick]=1
            q=k/N_TR; cse=(rng.random(N_SEL)<q).astype(int); cte=(rng.random(N_TE)<q).astype(int)
            cands.append(('C',(ctr,cse,cte)))
        measured+=len(cands)
        def cols(c):
            if c[0]=='C': return c[1]
            j=c[1]; return Rtr[:,j],Rse[:,j],Rte[:,j]
        scored=[]
        for c in cands:
            ctr,cse,cte=cols(c)
            if minsup and (ctr.sum()<S_MIN or (N_TR-ctr.sum())<S_MIN): continue
            g=pairs_new(Xtr,ctr,ytr)
            if g>0: scored.append((g,c,(ctr,cse,cte)))
        scored.sort(key=lambda s:-s[0])
        accepted=False
        for g,c,(ctr,cse,cte) in scored:
            bank_tr.append(ctr); bank_se.append(cse); bank_te.append(cte)
            t_new=fit(); new_sel=acc(t_new,bank_se,yse)
            ok = (not holdout) or (new_sel>=cur_sel+ETA)
            if ok:
                t=t_new; cur_sel=new_sel; kinds.append(c[0]); 
                if c[0]=='U': acc_useful.append(c[1])
                if c[0]=='U': used.add(c[1])
                accepted=True
                break
            else:
                bank_tr.pop(); bank_se.pop(); bank_te.pop()
        if holdout and PAIRS and not accepted:
            done=False
            for g,c,cols1 in scored:
                for pi,(c2,cols2) in enumerate(waitpool):
                    for b_,col1,col2 in zip((bank_tr,bank_se,bank_te),cols1,cols2): b_.append(col1); b_.append(col2)
                    t_new=fit(); new_sel=acc(t_new,bank_se,yse)
                    if new_sel>=cur_sel+ETA:
                        t=t_new; cur_sel=new_sel
                        for cc in (c,c2):
                            kinds.append(cc[0])
                            if cc[0]=='U': acc_useful.append(cc[1]); used.add(cc[1])
                        waitpool.pop(pi); done=True; break
                    for b_ in (bank_tr,bank_se,bank_te): b_.pop(); b_.pop()
                if done: break
            if not done:
                for g,c,cols1 in scored:
                    waitpool.append((c,cols1))
                del waitpool[:-20]
        record()
    return np.array(hist), acc_useful

if __name__=='__main__':
    import sys
    S=int(sys.argv[1])
    res=[run(s,1,1,eta=0.01) for s in range(S)]
    H=np.mean([r[0] for r in res],axis=0)
    print(H[-1])
    for j in range(1,6): print(j, np.mean([j in r[1] for r in res]))
    print('both', np.mean([(3 in r[1]) and (4 in r[1]) for r in res]))
