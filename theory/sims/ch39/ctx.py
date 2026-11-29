import numpy as np, math
K=3;T=10000;R=1000
M=np.array([[0.95,0.75,0.70],[0.825,0.875,0.70]])  # rows: fruit, seafood
px=np.array([0.6,0.4])
print('marginal',px@M,'ctx oracle',(px*M.max(1)).sum())
rng=np.random.default_rng(8); rows=np.arange(R)
for mode in ['plain','percat']:
    N=np.zeros((R,2,K));S=np.zeros((R,2,K));tot=np.zeros(R)
    for t in range(T):
        c=(rng.random(R)<0.4).astype(int)
        if mode=='plain':
            Nn=N.sum(1);Ss=S.sum(1)
        else:
            Nn=N[rows,c];Ss=S[rows,c]
        I=np.argmax(rng.beta(1+Ss,1+Nn-Ss),1)
        x=(rng.random(R)<M[c,I]).astype(float)
        S[rows,c,I]+=x;N[rows,c,I]+=1;tot+=x
    print(mode,'total %.1f'%tot.mean(),'regret vs ctx oracle 9200: %.1f'%(9200-tot).mean(),'vs best fixed A 9000: %.1f'%(9000-tot).mean())
