import numpy as np
rng=np.random.default_rng(2)
n=1000
def run(k,reps=200,mode="exact",eta=0.01):
    accs=[];fresh=[];best=[];nsel=[]
    for _ in range(reps):
        y=rng.integers(0,2,n)        # holdout labels
        yf=rng.integers(0,2,n)       # fresh labels (for true accuracy, the rule is random relative to them)
        U=rng.integers(0,2,(k,n))    # k random rules' predictions on holdout points
        acc=(U==y).mean(1)
        if mode=="exact": sel=acc>0.5
        elif mode=="round2": sel=np.round(acc,2)>0.5
        votes=(2*U[sel]-1).sum(0)
        maj=(votes>0).astype(int); ties=votes==0
        maj[ties]=rng.integers(0,2,ties.sum())
        accs.append((maj==y).mean()); fresh.append((maj==yf).mean()); best.append(acc.max()); nsel.append(sel.sum())
    return np.mean(accs),np.std(accs),np.mean(fresh),np.mean(best),np.mean(nsel)
for k in [10,50,100,200,500,1000,2000]:
    a,s,f,b,m=run(k)
    print(k,"hold %.3f sd %.3f fresh %.3f best %.3f nsel %.1f approx %.3f bestapprox %.3f"%(a,s,f,b,m,0.5+np.sqrt(k/n)/(np.pi*np.sqrt(2)),0.5+np.sqrt(2*np.log(k))/(2*np.sqrt(n))))
for k in [100,500,1000]:
    print("round2",k,run(k,mode="round2"))
