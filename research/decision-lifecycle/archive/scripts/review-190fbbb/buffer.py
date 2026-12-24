"""How much head-room the inner target needs so that the shipped program really meets the business precision. Synthetic."""
import sys, random; sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from cli.iteration.frontier_search import nested_calibrate_anchored
world,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
PUR={'few':(.95,.9,.8,.6),'many':(.9,.75,.6,.45)}[world]; PER={'few':4,'many':10}[world]
def rules(rng):
    out={}
    for g in range(5):
        for k in range(PER):
            q=rng.choice(PUR); pm=rng.uniform(.03,.12)              # chance to fire on an undecided M; purity q at a 22:78 mix
            out['m%d'%g,'t%d'%k]=(pm,pm*(73/254)*(1-q)/q)
    return out
def draw(rng,n,spec):
    lab=''.join('M' if rng.random()<127/384 else ('N' if rng.random()<.7 else 'U') for _ in range(n)); parent=0; masks=dict.fromkeys(spec,0)
    par=[rng.random()<(.425 if y=='M' else .0117) for y in lab]
    for i,y in enumerate(lab):
        if par[i]: parent|=1<<i; continue
        for key,(pm,px) in spec.items():
            if rng.random()<(pm if y=='M' else px): masks[key]|=1<<i
    return lab,parent,masks
def pr(lab_m,mask): t=(mask&lab_m).bit_count(); return t/max(1,mask.bit_count()), t/lab_m.bit_count()
for seed in range(lo,hi):
    rng=random.Random(seed*7+(world=='many')); spec=rules(rng); lab,parent,masks=draw(rng,384,spec); L2,P2,K2=draw(rng,12000,spec); lm=sum(1<<i for i,y in enumerate(L2) if y=='M')
    bank={}
    for (g,t),m in masks.items(): bank.setdefault(g,{})[t]=m
    row=[]
    for inner in (.90,.92,.94):
        r=nested_calibrate_anchored(lab,parent,0,bank,list(range(384)),target_precision=inner,target_recall=1,max_rules=4,min_marginal_groups=3,marginal_mode='all_new_branches')
        sel=r['selected']; hit=P2
        for key in (sel['program'].rules if sel else ()): hit|=K2[key]
        p,q=pr(lm,hit); row+= [int(bool(sel and sel['program'].rules)),float(r['precision']),p,q]
    print(seed,*['%.4f'%x for x in row],'%.4f %.4f'%pr(lm,P2),flush=True)
