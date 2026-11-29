"""GDE-style probabilities and measurement selection on model M1 (b readings uncertain, rule 甲 leaves)."""
from model import *
import itertools, math
C=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]
pR,pL=0.1,0.05
def prior(D):
    p=1.0
    for c in C:
        pc = pR if c[0]=='R' else pL
        p*= pc if c in D else (1-pc)
    return p
def candidates(obs):
    out=[]
    for k in range(len(C)+1):
        for D in itertools.combinations(C,k):
            if consistent(set(D),obs=obs): out.append(frozenset(D))
    return out
def predicted_values(D,i,obs):
    vals=[]
    for v in (0,1):
        o=dict(obs); o[(i,1)]=v
        if consistent(set(D),obs=o): vals.append(v)
    return vals
def H(ps):
    s=sum(ps); return -sum(p/s*math.log2(p/s) for p in ps if p>0)
def analyze(obs, label):
    cands=candidates(obs)
    w={D:prior(D) for D in cands}
    Z=sum(w.values())
    print('==',label,'#consistent candidates',len(cands))
    mins=[D for D in cands if not any(E<D for E in cands)]
    print(' minimal:',show(mins))
    for D in sorted(mins,key=lambda d:-w[d]): print('   ',show([D])[0],'post=%.4f'%(w[D]/Z))
    marg={c:sum(w[D] for D in cands if c in D)/Z for c in C}
    print(' marginals:',{nm(c):round(marg[c],4) for c in C if marg[c]>0.001})
    print(' H(candidates)=%.4f bits'%H(list(w.values())))
    res={}
    for i in range(N):
        if (i,1) in obs: continue
        # outcome distribution with eps=1/2 for undetermined
        pout={0:0.0,1:0.0}; post={0:{},1:{}}
        for D in cands:
            vals=predicted_values(D,i,obs)
            for v in vals:
                q=w[D]/Z*(1.0/len(vals))
                pout[v]+=q; post[v][D]=q
        He=sum(pout[v]*H(list(post[v].values())) for v in (0,1) if pout[v]>0)
        res[i]=(pout[1],He)
    for i,(p1,He) in sorted(res.items(),key=lambda t:t[1][1]):
        print('  verify b of case %d: P(b=1)=%.4f, expected H after=%.4f'%(i+1,p1,He))
    return cands,w
if __name__=='__main__':
    analyze({}, 'no measurement')
