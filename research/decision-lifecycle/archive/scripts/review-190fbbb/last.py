import sys; sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from math import comb
import random
from itertools import combinations
from cli.iteration.frontier_search import Candidate, nested_calibrate_anchored, _AnchoredSpace, _shrinkage, _group_masks
b=lambda it: sum(1<<i for i in it)
# 1. can today's parameters cap extra N hits on the target set itself?
labels='M'*127+'N'*180+'U'*77; n=len(labels); D=(1<<n)-1; M0=b(range(54))|b([127])|b([307,308]); 
def run(extra,**kw):
    r=nested_calibrate_anchored(labels,M0,0,{'g':{'new':extra}},list(range(n)),**kw); return r['status'],r['refit']['program'].rules,(r['oof'].tp,r['oof'].fp_n,r['oof'].fp_u)
nine3=b(range(54,63))|b(range(128,131)); nine0=b(range(54,63))
print('new rule +9 M / +3 N, as v8.2 is configured     ',run(nine3))
print('same rule with a cap of 0 extra N on the target ',run(nine3,guard_domains={'D':dict(mask=D,max_extra_fp_n=0)}))
print('new rule +9 M / +0 N with the same cap          ',run(nine0,guard_domains={'D':dict(mask=D,max_extra_fp_n=0)}))
# 2. parity with the shrinkage score as an extra search dimension
rng=random.Random(5); bad=0; tot=200
for _ in range(tot):
    size=12; lab=''.join(rng.choice('MMMNU') for _ in range(size)); allb=(1<<size)-1; ents=[rng.randrange(8) for _ in range(size)]
    bank={g:{'t%d'%j:rng.getrandbits(size)&rng.getrandbits(size) for j in range(3)} for g in 'abc'}
    sp=_AnchoredSpace(lab,rng.getrandbits(size)&rng.getrandbits(size)&rng.getrandbits(size),0,bank,entity_groups=ents,max_per_group=2,max_rules=3)
    train=b(range(8)); hist=allb&~train; sp.domains['history_support']=hist; trans={k for k in sp.bank if rng.random()<.7}; cl=_group_masks(ents,size).values()
    score=lambda p,mask:(-_shrinkage(p,mask&train,mask&hist,sp.labels,cl,4,0.9)['j_fit'],)
    pts,c=sp.search(train,None,transferable=trans,scores=score)
    def val(rules):
        p=sp.project(sp.program(rules),train); mk=sp.program([k for k in rules if k in trans]).mask&sp.eligible
        return p.tp,-score(p,mk)[0]
    m=sp.labels[0]
    def allowed(sub):
        per={}; es={}
        for k in sub: per[k[0]]=per.get(k[0],0)+1; h=sp.bank[k].mask&sp.eligible&train&m; es[k]={ents[i] for i in range(size) if h>>i&1}
        return all(v<=2 for v in per.values()) and all(per[k[0]]<2 or es[k]-set().union(*(es[q] for q in sub if q!=k)) for k in sub)
    best=max(val(s)[1] for r in range(4) for s in combinations(sp.bank,r) if allowed(s)); got=max(val(p.rules)[1] for p in pts)
    bad+=abs(best-got)>1e-9
print('best shrinkage score, solver against brute force: instances',tot,'mismatches',bad)
# 3. bounds for the new hits
cdf=lambda k,n,p: sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
def low(k,n,a=.05):
    if not k: return 0.
    lo,hi=0.,1.
    for _ in range(80):
        x=(lo+hi)/2
        if 1-cdf(k-1,n,x)<a: lo=x
        else: hi=x
    return lo
print('break-even share of N among hits 1/21 = %.2f%%'%(100/21))
for name,(t,nn,u) in {'Auto90 purged, D':(9,3,0),'Auto90 purged, D+308':(12,3,1),'Auto90 group, D+308':(9,3,1),'Strict purged, D+308':(9,2,0),'Strict group, D+308':(9,3,0)}.items():
    h=t+nn+u; print(f'{name:22s} new +{t}/+{nn}/+{u}: N share {nn/h:.1%}, one-sided 95% lower {low(nn,h):.1%}, payoff {t-20*nn-2*u:+d}, chance of seeing this many N if the true share were break-even {1-cdf(nn-1,h,1/21):.3f}')
print('one more false hit: Auto90 group 60/67 = %.2f%%, purged 63/70 = %.2f%%, two more 63/71 = %.2f%%'%(6000/67,6300/70,6300/71))
for lab,r in (('308 Auto90',4/308),('308 Strict',6/308),('D Auto90',9/384),('D Auto90 purged',12/384),('D Strict',5/384)): print(f'{lab:16s} new-hit rate {r:.2%}: tickets for 62 new hits {62/r:.0f}')
print('history at a tenth of the target rate, chance of no firing at all in 1,024 undecided cases:',[round((1-f/327/10)**1024,3) for f in (5,6,9,12)],' at the full rate:',['%.0e'%((1-f/327)**1024) for f in (5,6,9,12)])
