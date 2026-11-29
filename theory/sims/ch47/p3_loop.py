import numpy as np, math
# Explicit pool simulation of a "natural" proposer loop (问题 47.7)
# pool of N cases; current rule correct/incorrect per case; selection set = first n cases.
# Each candidate flips correctness on a random set D (mass 5%), of which a fraction q~U(qlo,qhi)
# is drawn from currently-wrong cases (proposer targets errors but does not see the selection set).
# Accept the best of m candidates if its selection error is strictly lower.
rng=np.random.default_rng(4707)
def run(n=200,T=25,m=4,N=40000,mass=0.05,qlo=0.3,qhi=0.6,err0=0.2,reps=300):
    out=[]
    for _ in range(reps):
        wrong=rng.random(N)<err0
        for t in range(T):
            best=None
            for j in range(m):
                q=rng.uniform(qlo,qhi); size=int(mass*N)
                W=np.flatnonzero(wrong); C=np.flatnonzero(~wrong)
                kw=min(int(round(q*size)),len(W)); kc=size-kw
                D=np.concatenate([rng.choice(W,kw,replace=False),rng.choice(C,kc,replace=False)])
                new=wrong.copy(); new[D]=~new[D]
                s=new[:n].mean()
                if best is None or s<best[0]: best=(s,new)
            if best[0]<wrong[:n].mean(): wrong=best[1]
        sel=wrong[:n].mean(); tru=wrong[n:].mean()
        out.append((sel,tru))
    out=np.array(out)
    opt=out[:,1]-out[:,0]
    return out[:,0].mean(),out[:,1].mean(),opt.mean(),np.quantile(opt,0.95)
for n in [200,2000]:
    r=run(n=n)
    print("n=%d final sel err %.4f true err %.4f optimism mean %.4f q95 %.4f"%((n,)+r))
for n in [200,2000]:
    T,m=25,4;k=T*m+1
    print(n,"bound28.4 %.4f nonadapt %.4f"%(math.sqrt((T*math.log(m+1)+math.log(2*k/0.05))/(2*n)),math.sqrt(math.log(2*k/0.05)/(2*n))))
