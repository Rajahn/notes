from itertools import product
import math
def flip(prior, Seb,Spb,Sep,Spp, rule='or'):
    tot=0; parts={}; cost=0; mis=0
    for (b,p),w in prior.items():
        rb={1:Seb,0:1-Spb} # P(read 1 | true)
        rp={1:Sep,0:1-Spp}
        q1b=rb[b]; q1p=rp[p]
        true = (b or p) if rule=='or' else (b and p)
        fl=0; allc=0
        for bb,pp in product([0,1],[0,1]):
            pr=(q1b if bb else 1-q1b)*(q1p if pp else 1-q1p)
            r=(bb or pp) if rule=='or' else (bb and pp)
            if r!=true: fl+=pr
            if (bb,pp)==(b,p): allc+=pr
        parts[(b,p)]=fl; tot+=w*fl; mis+=w*(1-allc)
        cost+=w*fl*(3 if true else 1)
    return tot,parts,cost,mis
prior={(1,0):0.45,(0,0):0.45,(0,1):0.06,(1,1):0.04}
t,parts,cost,mis=flip(prior,0.92,0.95,0.80,0.97)
print(t,parts,cost,mis)
pb=prior[(1,0)]+prior[(1,1)]; pp=prior[(0,1)]+prior[(1,1)]
eb=pb*0.08+(1-pb)*0.05; ep=pp*0.2+(1-pp)*0.03
print('pb',pb,'pp',pp,'eb',eb,'ep',ep,'sum',eb+ep)
for args in [(0.97,0.95,0.80,0.97),(0.92,0.95,0.95,0.97),(0.92,0.98,0.80,0.97),(0.92,0.95,0.80,0.99)]:
    t,parts,cost,mis=flip(prior,*args); print(args, round(t,5), {k:round(v,4) for k,v in parts.items()}, round(cost,5), round(mis,5))
print('AND')
t,parts,cost,mis=flip(prior,0.92,0.95,0.80,0.97,'and'); print(t,parts,cost,mis)
