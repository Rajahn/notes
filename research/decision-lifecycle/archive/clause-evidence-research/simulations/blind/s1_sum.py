import json, sys, numpy as np
def load(fn): return [json.loads(l) for l in open(fn)]
def ms(a):
    a=np.asarray(a,float); a=a[~np.isnan(a)]
    return (a.mean(), a.std(ddof=1)/np.sqrt(len(a))) if len(a) else (np.nan,np.nan)
for fn in sys.argv[1:]:
    R=load(fn); print('==',fn,len(R),'worlds')
    print('%-15s %-16s %-16s %-16s %-16s %-16s %-16s  P(pay=0) min/sum'%('tables','min:recall','min:pay/1k','sum:recall','sum:pay/1k','name(marg)','name(single3)'))
    for k in ['true','true_realgroup','learn0','learn20','re20','learn40','re40','learn80','re80']:
        A=np.array([r[k] for r in R],float)
        print('%-15s'%k,' '.join('%.3f±%.3f    '%ms(A[:,i]) if i not in (1,3) else '%6.1f±%.1f     '%ms(A[:,i]) for i in range(6)),'  %.2f/%.2f'%((A[:,1]<=0).mean(),(A[:,3]<=0).mean()))
    for a in (20,40,80):
        print(' answers',a,'found %.3f±%.3f'%ms([r[f'found{a}'] for r in R]),'flagged %.3f±%.3f'%ms([r[f'flag{a}'] for r in R]),'all3 found %.3f±%.3f'%ms([r[f'allfound{a}'] for r in R]),'false alarm %.4f±%.4f'%ms([r[f'fa{a}'] for r in R]),'any false alarm in world %.3f±%.3f'%ms([r[f'anyfa{a}'] for r in R]))
        d=np.array([[r[f're{a}'][i]-r[f'learn{a}'][i] for i in range(6)] for r in R])
        print('    paired re-learn: ', ['%.3f±%.3f'%ms(d[:,i]) for i in range(6)])
