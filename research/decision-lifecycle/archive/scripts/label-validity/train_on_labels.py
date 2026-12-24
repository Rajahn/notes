"""What different label policies do to the program the v8.2 solver picks. Synthetic.
Truth is the written standard: liable only if all four facts are visible. 'Borderline' tickets miss one visible fact."""
import sys, random; sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from cli.iteration.frontier_search import nested_calibrate_anchored
n,lo,hi=map(int,sys.argv[1:4]); RATIO={'blurred':(.03,.1,.3,.7,1.),'sharp':(.02,.05,.1,.2,.3)}[sys.argv[4]]
SHARE=(('M',.16),('B',.155),('N',.445),('U',.24))           # B: borderline, truth is undecided; a loose reader calls it liable -> 31.5%
def world(rng):
    out={}
    for g in range(5):
        for k in range(8):                                   # inside its mechanism: chance to fire on a missed liable ticket, on a borderline one, on the rest
            pm=rng.uniform(.25,.6); out['m%d'%g,'t%d'%k]=(pm,pm*rng.choice(RATIO),rng.choice((0,.003,.01)))
    return out
def draw(rng,n,spec):
    kinds=rng.choices([k for k,_ in SHARE],[p for _,p in SHARE],k=n); parent=0; masks=dict.fromkeys(spec,0)
    for i,y in enumerate(kinds):
        if rng.random()<{'M':.72,'B':.02,'N':.002,'U':.004}[y]: parent|=1<<i; continue
        g='m%d'%rng.randrange(5)
        for k in range(8):
            pm,pb,px=spec[g,'t%d'%k]
            if rng.random()<(pm if y=='M' else pb if y=='B' else px): masks[g,'t%d'%k]|=1<<i
    return kinds,parent,masks
def read(rng,y,loose):                                        # one reader, one ticket
    if y=='B': return 'M' if rng.random()<(.95 if loose else .05) else 'U'
    if y=='M': return 'M' if rng.random()<.97 else 'U'
    return y if rng.random()<.99 else ('U' if y=='N' else 'N')
def labels(rng,kinds,policy):
    out=[]
    for y in kinds:
        if policy=='one loose reader': out.append(read(rng,y,True)); continue
        if policy=='one reader, mixed scales': out.append(read(rng,y,rng.random()<.5)); continue
        if policy=='settled by the written standard': out.append(read(rng,y,False)); continue
        both=(True,True) if policy=='two loose readers, must agree' else (rng.random()<.5,rng.random()<.5)
        a,b=(read(rng,y,s) for s in both)
        out.append(a if a==b else (None if policy=='two mixed readers, disputes dropped' else 'U'))
    return out
def pr(lm,mask): t=(mask&lm).bit_count(); return t/max(1,mask.bit_count()),t/lm.bit_count()
POL=('one loose reader','one reader, mixed scales','two loose readers, must agree','two mixed readers, disputes dropped','two mixed readers, disputes undecided','settled by the written standard')
for seed in range(lo,hi):
    rng=random.Random(9000+seed); spec=world(rng); kinds,parent,masks=draw(rng,n,spec); K2,P2,M2=draw(rng,15000,spec); lm=sum(1<<i for i,y in enumerate(K2) if y=='M')
    for j,pol in enumerate(POL):
        lab=labels(random.Random(seed*10+j),kinds,pol); keep=[i for i,y in enumerate(lab) if y]; pos={i:k for k,i in enumerate(keep)}
        def squeeze(m): return sum(1<<pos[i] for i in keep if m>>i&1)
        bank={}
        for (g,t),m in masks.items():
            m=squeeze(m)
            if m: bank.setdefault(g,{})[t]=m
        y=''.join(lab[i] for i in keep)
        r=nested_calibrate_anchored(y,squeeze(parent),0,bank,list(range(len(y))),target_precision=.9,target_recall=1,max_rules=5,min_marginal_groups=3,marginal_mode='all_new_branches')
        sel=r['selected']; rules=sel['program'].rules if sel else (); hit=P2
        for key in rules: hit|=M2[key]
        o=r['oof']; p,q=pr(lm,hit); tot=y.count('M')
        print(n,seed,j,'%.4f %.4f %.4f %.4f %d %.4f'%(float(r['precision'] or 0),o.tp/tot,p,q,len(rules),tot/len(y)),flush=True)
    print(n,seed,9,'%.4f %.4f %.4f %.4f 0 0'%(0,0,*pr(lm,P2)),flush=True)
