import numpy as np, itertools
# 8 cases LOO with cost matrices
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
L=['S','B','O']
def c01(y,p): return 0 if y==p else 1
def cM(y,p):
    if y==p: return 0
    return 3 if (y,p)==('S','B') else 1
def best(labels,c):
    tot={l:sum(c(y,l) for y in labels) for l in L}
    m=min(tot.values()); return [l for l in L if tot[l]==m], m
for c,name in [(c01,'01'),(cM,'M')]:
    cells={}
    for a,b,y in cases: cells.setdefault((a,b),[]).append(y)
    Lphi=sum(best(v,c)[1] for v in cells.values())/8
    # LOO: cell-best on remaining; empty cell -> global best of remaining; ties -> list all
    res=[]
    for i,(a,b,y) in enumerate(cases):
        rest=[cases[j] for j in range(8) if j!=i]
        cl=[yy for aa,bb,yy in rest if (aa,bb)==(a,b)]
        if not cl: cl=[yy for _,_,yy in rest]
        opts,_=best(cl,c)
        res.append((opts,[c(y,o) for o in opts]))
    print(name,"Lphi",Lphi,res)
    lo=sum(min(r[1]) for r in res)/8; hi=sum(max(r[1]) for r in res)/8
    print(name,"LOO range over ties",lo,hi)
# simulation: d binary facts, uniform cells, eta in {0.1,0.9}, 0-1 cost; R*=0.1
rng=np.random.default_rng(47)
def sim(d,n,reps=400):
    J=2**d
    Ls=[];LOOs=[];Rs=[];sing=[]
    for _ in range(reps):
        eta=np.where(rng.random(J)<0.5,0.1,0.9)
        x=rng.integers(0,J,n); y=(rng.random(n)<eta[x]).astype(int)
        cnt1=np.bincount(x,weights=y,minlength=J); cnt=np.bincount(x,minlength=J)
        cnt0=cnt-cnt1
        Ls.append(np.minimum(cnt0,cnt1).sum()/n)
        # LOO: majority in cell excluding self; tie or empty -> global majority excluding self (approx overall majority)
        g1=y.sum()
        err=0
        for i in range(n):
            c1=cnt1[x[i]]-y[i]; c0=cnt0[x[i]]-(1-y[i])
            if c1>c0: p=1
            elif c0>c1: p=0
            else:
                G1=g1-y[i]; G0=(n-1)-G1
                p=1 if G1>G0 else 0 if G0>G1 else 0
            err+= (p!=y[i])
        LOOs.append(err/n)
        # true risk of full-sample cell-majority rule
        pred=np.where(cnt1>cnt0,1,np.where(cnt0>cnt1,0,1 if g1>n-g1 else 0))
        Rs.append(np.mean(np.where(pred==1,1-eta,eta)))
        sing.append(np.sum(cnt==1)/n)
    return np.mean(Ls),np.mean(LOOs),np.mean(Rs),np.mean(sing)
for d in [6,10]:
    for n in [200,1000,5000]:
        r=sim(d,n,200 if n<5000 else 60)
        print(f"d={d} J={2**d} n={n} E[L]={r[0]:.3f} E[LOO]={r[1]:.3f} E[R(g_n)]={r[2]:.3f} singleton_frac={r[3]:.3f}")
