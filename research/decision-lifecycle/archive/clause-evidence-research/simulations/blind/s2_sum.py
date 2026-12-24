import json, sys, numpy as np
A=1/21
def ms(a):
    a=np.asarray(a,float); return a.mean(), a.std(ddof=1)/np.sqrt(len(a))
for fn in sys.argv[1:]:
    R=[json.loads(l) for l in open(fn)]; print('==',fn,len(R),'runs')
    for k in ('a0','a','b','c'):
        if k not in R[0]: continue
        V=np.array([r[k][:3] for r in R],float); f,rec,ns=V.T; e=ns>0
        # net payoff if wrong = -20 (as in the paper-wide payoff for N) and share-of-empty
        print(' %-3s false share %.4f±%.4f | >2x target %.3f±%.3f | recall %.3f±%.3f | mean selected %.0f | empty runs %.2f | pooled false share %.4f | false share given non-empty %.4f'%(k,*ms(f),*ms(f>2*A),*ms(rec),ns.mean(),(~e).mean(),(f*ns).sum()/max(ns.sum(),1),f[e].mean() if e.any() else np.nan), '| claimed on labelled %.0f of n, accepted steps %.1f'%(np.mean([r[k][3] for r in R]),np.mean([r[k][4] for r in R])) if k=='a' else '')
    if 'stream' in R[0]:
        S=np.array([[b[:5] for b in r['stream']] for r in R],float)   # run x batch x 5
        for b in range(S.shape[1]):
            f,rec,ns,cv,cn=S[:,b].T; e=ns>0
            print('  batch %d false share %.4f±%.4f >2x %.3f recall %.3f±%.3f selected %.0f empty %.2f pooled %.4f | revealed cal. tickets after batch %.0f (non-pos %.0f)'%(b+1,*ms(f),(f>2*A).mean(),*ms(rec),ns.mean(),(~e).mean(),(f*ns).sum()/max(ns.sum(),1),cv.mean(),cn.mean()))
