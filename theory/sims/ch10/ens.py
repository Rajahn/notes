import lib; lib.MINSPLIT[0]=6
from exp import *
def grow_rf(data, idx, rng, mtry, depth=0):
    nd=Node(idx); ys=[data[i][1] for i in idx]; nd.cost,nd.label=leafcost(ys)
    nd.dist={k:ys.count(k)/len(ys) for k in K}
    if len(set(ys))<=1 or len(idx)<6: return nd
    cand=rng.sample(PRED,mtry) if mtry<5 else list(PRED)
    best=None
    for j in cand:
        L=[i for i in idx if data[i][0][j]==0]; R=[i for i in idx if data[i][0][j]==1]
        if not L or not R: continue
        g=H(ys)-(len(L)*H([data[i][1] for i in L])+len(R)*H([data[i][1] for i in R]))/len(idx)
        if g>1e-12 and (best is None or g>best[0]+1e-12): best=(g,j,L,R)
    if best is None: return nd
    nd.split=best[1]; nd.kids=[grow_rf(data,best[2],rng,mtry,depth+1),grow_rf(data,best[3],rng,mtry,depth+1)]
    return nd
def leafdist(nd,x):
    while nd.kids is not None: nd=nd.kids[x[nd.split]]
    return nd.dist
def ensemble(data,B,mtry,rng):
    n=len(data); trees=[]
    for b in range(B):
        bs=[data[rng.randrange(n)] for _ in range(n)]
        trees.append(grow_rf(bs,list(range(n)),rng,mtry))
    def f(x):
        avg={k:sum(leafdist(t,x)[k] for t in trees)/B for k in K}
        return min(K,key=lambda l:sum(avg[k]*C[(k,l)] for k in K))
    return f
def single_1se(o):
    cv=o['cv']; se=o['se']; m=min(range(len(cv)),key=lambda k:cv[k]); thr=cv[m]+se[m]
    k=max(k for k in range(len(cv)) if cv[k]<=thr+1e-12); return o['true'][k]
def single_min(o):
    cv=o['cv']; m=min(range(len(cv)),key=lambda k:(cv[k],-k)); return o['true'][m]
import statistics
if __name__=='__main__':
  res={'T0':[],'min':[],'1se':[],'bag':[],'rf':[]}
  for seed in range(100):
      o=run(seed); data=o['data']; rng=random.Random(1000+seed)
      res['T0'].append(o['true'][0]); res['min'].append(single_min(o)); res['1se'].append(single_1se(o))
      res['bag'].append(risk(ensemble(data,50,5,rng))); res['rf'].append(risk(ensemble(data,50,2,rng)))
      if seed==3: print('seed3', {k:v[-1] for k,v in res.items()})
  for k,v in res.items(): print(k, round(statistics.mean(v),4), round(statistics.pstdev(v),4))
