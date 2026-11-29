import numpy as np
rng=np.random.default_rng(7)
n=400;p=0.8;T=20;m=5;f=0.1;R=4000
def run(th):
    rec={1:[],5:[],10:[],20:[]};acc_count=[]
    for r in range(R):
        cur=rng.random(n)<p
        cs=cur.mean();na=0
        for t in range(1,T+1):
            best=None;bs=-1
            for j in range(m):
                mask=rng.random(n)<f
                c=np.where(mask,rng.random(n)<p,cur)
                s=c.mean()
                if s>bs: bs=s;best=c
            if bs>=cs+th-1e-12 and bs>cs:
                cur=best;cs=bs;na+=1
            if t in rec: rec[t].append(cs)
        acc_count.append(na)
    return {t:round(np.mean(v),4) for t,v in rec.items()}, np.mean(acc_count)
for th in [0,0.01,0.02]:
    print(th, run(th))
