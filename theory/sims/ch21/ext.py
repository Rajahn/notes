from base import *
print('distinct',len(P),'best fid',(P[:, c]==teacher).mean(1).max(),'S frac',teacher.mean())
L = np.exp(np.random.default_rng(11).normal(0,0.6,N))*np.where(F[:,1]==1,2.0,1.0)
cost = 0.05+0.10*L
print('cost mean',cost.mean(),'leak',cost[F[:,1]==1].mean(),'nonleak',cost[F[:,1]==0].mean())
def run(policy, seed, budget=300, tau=1, init=10, stop=False):
    g = np.random.default_rng(seed)
    nS, nB = np.zeros(len(cells)), np.zeros(len(cells))
    asked, fid, spent = np.zeros(N, bool), [], []
    tot=0
    for t in range(budget):
        score = g.random(N) * 1e-9
        if policy in ('dis','dpc') and t >= init:
            err = P @ nB + (~P) @ nS
            R = P[err <= err.min() + tau]; v = R.mean(0)
            d = np.minimum(v, 1 - v)[c]
            if stop and d[~asked].max()<=0: break
            score += d/cost if policy=='dpc' else d
        score[asked] = -1
        j = score.argmax(); asked[j] = True; tot+=cost[j]
        if teacher[j]: nS[c[j]] += 1
        else: nB[c[j]] += 1
        err = P @ nB + (~P) @ nS
        gg=P[err.argmin()][c]
        fid.append((gg == teacher).mean()); spent.append(tot)
    return np.array(fid),np.array(spent),asked,gg
def need(f,target):
    bad=np.flatnonzero(f<target); return bad[-1]+2 if len(bad) else 1
R={pol:[run(pol,s) for s in range(200)] for pol in ['random','dis','dpc']}
for target in [0.94,0.948]:
    for pol in R:
        n=np.array([need(x[0],target) for x in R[pol]])
        money=np.array([x[1][min(k,300)-1] for x,k in zip(R[pol],n)])
        print(target,pol,'labels med',np.median(n),'p90',np.percentile(n,90),'>300',(n>300).mean(),'money med',round(np.median(money),2),'p90',round(np.percentile(money,90),2))
ks=[];fs=[];ta=[];rare=[]
for s in range(200):
    f,sp,asked,gg=run('dis',s,budget=400,stop=True)
    ks.append(asked.sum()); fs.append(f[-1]); ta.append((gg[asked]==teacher[asked]).mean())
    rare.append(((F[asked,0]==0)&(F[asked,1]==1)).mean())
ks,fs,ta=map(np.array,(ks,fs,ta))
print('stop k med',np.median(ks),np.percentile(ks,[10,90]),'reach best',(fs>=0.951-1e-9).mean(),'fs mean',fs.mean())
bad=fs<0.948; print('bad',bad.sum(),fs[bad],ta[bad],ks[bad])
print('ta mean',ta.mean(),'diff p10 p90',np.percentile(ta-fs,[10,90]),'rare share',np.mean(rare))
