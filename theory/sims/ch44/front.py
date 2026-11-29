import random
N=10; M=100
qs=[0.9]*50+[0.5]*50
print('exp single acc',sum(qs)/M)
cov=sum(1-(1-q)**N for q in qs)/M
print('exp coverage N=10 %.5f'%cov)
for n in (1,2,3,5):
    print(n, '%.4f'%(sum(1-(1-q)**n for q in qs)/M))
random.seed(0); R=20000; mx=0; cv=0; nf=0
for _ in range(R):
    sc=[[random.random()<q for q in qs] for _ in range(N)]
    accs=[sum(s)/M for s in sc]; mx+=max(accs)
    cv+=sum(any(sc[j][i] for j in range(N)) for i in range(M))/M
    # frontier: candidates best (score 1) on some instance where... instance-wise best: max score per instance
    best=[max(sc[j][i] for j in range(N)) for i in range(M)]
    lead=[j for j in range(N) if any(sc[j][i] and best[i] for i in range(M))]
    # remove dominated
    def dom(a,b): # a dominates b
        return all(sc[a][i]>=sc[b][i] for i in range(M)) and any(sc[a][i]>sc[b][i] for i in range(M))
    nd=[j for j in lead if not any(dom(k,j) for k in lead if k!=j)]
    nf+=len(nd)
print('sim max acc %.4f coverage %.5f nondominated %.2f'%(mx/R,cv/R,nf/R))
