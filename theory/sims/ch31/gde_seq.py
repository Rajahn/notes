from model import *
import hs, math
C=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]
pR,pL=0.1,0.05
def prior(D):
    p=1.0
    for c in C:
        pc = pR if c[0]=='R' else pL
        p*= pc if c in D else (1-pc)
    return p
def H(ps):
    s=sum(ps); return -sum(p/s*math.log2(p/s) for p in ps if p>0)
def mindiags(obs):
    isc=lambda okset: consistent(set(C)-set(okset),obs=obs)
    cf,ds=hs.hsdag(C,isc)
    return ds
def preds(D,i,obs):
    vals=[]
    for v in (0,1):
        o=dict(obs);o[(i,1)]=v
        if consistent(set(D),obs=o): vals.append(v)
    return vals
obs={}
step=0
while True:
    ds=mindiags(obs)
    if not ds:
        print('step',step,'obs',{k[0]+1:v for k,v in obs.items()},'-> NO diagnosis'); break
    w={D:prior(D) for D in ds}; Z=sum(w.values())
    print('step',step,'obs',{k[0]+1:v for k,v in obs.items()})
    for D in sorted(ds,key=lambda d:-w[d]): print('   ',show([D])[0],'post=%.4f'%(w[D]/Z),'prior=%.3e'%w[D])
    print('   H=%.4f'%H(list(w.values())))
    if len(ds)==1 and step>5: break
    best=None
    for i in range(N):
        if (i,1) in obs: continue
        pout={0:0.0,1:0.0};post={0:[],1:[]}
        for D in ds:
            vals=preds(D,i,obs)
            for v in vals:
                q=w[D]/Z/len(vals); pout[v]+=q; post[v].append(q)
        He=sum(pout[v]*H(post[v]) for v in (0,1) if pout[v]>0)
        Hout=H([pout[0],pout[1]]) if min(pout.values())>0 else 0.0
        print('     case %d: P(b=1)=%.4f  H(outcome)=%.4f  E[H after]=%.4f'%(i+1,pout[1],Hout,He))
        if best is None or He<best[1]-1e-12: best=(i,He)
    i=best[0]
    obs[(i,1)]=truth[i][1]
    print('  -> verify case',i+1,'true b =',truth[i][1])
    step+=1
    if step>8: break
