from diag import *
from hstree import mhs
import math
# Ex: single case readings (1,1,1), recorded B, rule 戊, single F
s=System([((1,1,1),'B')],leaf_wu,LABEL_WU,single_F=True)
ds=s.minimal_diagnoses(maxsize=3); print('ex (1,1,1)->B diagnoses',show(ds))
print(' conflicts', show(mhs(ds)))
# Ex polybox-like
F=[frozenset({'x1','x2','x3'}),frozenset({'x1','x3','x4','x5'})]
print('polybox-like MHS', sorted(sorted(t) for t in mhs(F)))
# Ex GDE with pR=0.2
for pR,pL in [(0.1,0.05),(0.2,0.05)]:
    def pr(nR,nL,NR=10,NL=3): return pR**nR*(1-pR)**(NR-nR)*pL**nL*(1-pL)**(NL-nL)
    w=[pr(2,1),pr(4,0),pr(4,2)]
    Z=sum(w); post=[x/Z for x in w]
    print('pR',pR,'priors',['%.3e'%x for x in w],'post',[round(x,4) for x in post],'ratio D1/D2',round(w[0]/w[1],3))
    # measurement b6: D2 predicts 1, D1,D3 predict 0
    def H(ps): 
        s=sum(ps); return -sum(p/s*math.log2(p/s) for p in ps if p>0)
    Hc=H(post); 
    for nm_,groups in [('b6',[[0,2],[1]]),('b3',[[0,1],[2]]),('b1',[[0,1],[2]])]:
        px=[sum(post[i] for i in g) for g in groups]
        print('  ',nm_,'H(X)=%.4f E[H after]=%.4f'%(H(px),Hc-H(px)),'H(C)=%.4f'%Hc)
