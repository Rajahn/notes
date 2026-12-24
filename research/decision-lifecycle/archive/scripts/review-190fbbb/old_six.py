"""Re-test the six gate defects found in v7 on the code at 190fbbb. Synthetic records only."""
import sys, random
sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from fractions import Fraction
from itertools import permutations
from cli.iteration import evolve_outer_v7 as o, evolve_lattice_v6 as l
from cli.iteration.evolve_hygiene import Case
from cli.iteration.evolve_signed import Rule
def rec(i,label,vals,entity=None,fold=None):
    return o.OuterRecord(case_id=f'r{i}',entity=entity or f'e{i}',group=f'g{i}',fold=(i%3) if fold is None else fold,label=label,parent_positive=False,values=vals)
print('1. unread veto')
rows=[rec(i,'M',{'c':True,'v':None}) for i in range(8)]; r=Rule('c',vetoes=('v',))
idx=o._index_bits([x.values for x in rows])
try: h=o._rule_hit_mask(*idx,r) if isinstance(idx,tuple) else o._rule_hit_mask(idx,r)
except TypeError: 
    import inspect; print('   signature', inspect.signature(o._rule_hit_mask), inspect.signature(o._index_bits)); raise
print('   search hits',h.bit_count(),'| runtime fires',sum(l.evaluate_rule(x.values,r) for x in rows),'(v7: 8 and 0)')
print('2. smallest clean count that is certified, nominal min_tp 5')
def cert(n,folds): return o.cross_protocol_certify([rec(i,'M',{'c':True,'v':False},fold=i%folds) for i in range(n)]+[rec(100+i,'N',{'c':False,'v':False},fold=i%folds) for i in range(30)],['c'],['v'])['admitted_count']
print('  ',{f'{k} folds':next((n for n in range(1,30) if cert(n,k)),None) for k in (3,5)},'(v7: 7 and 6)')
print('3. certified optimal but beaten')
A,B=set(range(0,7)),set(range(2,12))
rows=[rec(i,'M',{'A':i in A,'B':i in B}) for i in range(12)]+[rec(50+i,'N',{'A':False,'B':False}) for i in range(10)]
res=o.fit_residual_bnb(rows,['A','B'],[]); print('   hand case:',[x.core for x in res['admitted_new_rules']],res['train_counts'],'(v7: only B, 10 TP; best is 12)')
def brute(rows,cores,policy):
    size=len(rows); m={c:sum(1<<i for i,r in enumerate(rows) if r.values[c]) for c in cores}
    M=sum(1<<i for i,r in enumerate(rows) if r.label=='M'); U=sum(1<<i for i,r in enumerate(rows) if r.label=='U'); N=sum(1<<i for i,r in enumerate(rows) if r.label=='N')
    def ok(x):
        tpm=x&M; tp=tpm.bit_count(); t=x.bit_count()
        if tp<policy.min_tp or not t or (x&N).bit_count()>policy.max_fp_n or Fraction(tp,t)<policy.min_precision: return False
        ids=[i for i in range(size) if tpm>>i&1]
        return len({rows[i].entity for i in ids})>=policy.min_entities and len({rows[i].fold for i in ids})>=policy.min_folds
    ms=[x for x in set(m.values()) if ok(x)]; best=0
    for k in range(1,min(policy.max_add,len(ms))+1):
        for perm in permutations(ms,k):
            u=0; good=True
            for x in perm:
                if not ok(x&~u): good=False; break
                u|=x
            if not good: continue
            for x in perm:
                only=x
                for q in perm:
                    if q!=x: only&=~q
                if only==0 or Fraction((only&M).bit_count(),only.bit_count())<policy.min_precision: good=False; break
            if good: best=max(best,(u&M).bit_count()-policy.fp_u_weight*(u&U).bit_count())
    return best
rng=random.Random(7); worse=total=notopt=0; pol=o.OuterLoopPolicy(max_add=3)
for t in range(400):
    cores=['c%d'%j for j in range(5)]; span={c:set(rng.sample(range(24),rng.randint(6,13))) for c in cores}
    rows=[rec(i,'M',{c:i in span[c] for c in cores}) for i in range(24)]+[rec(100+i,'N',{c:False for c in cores}) for i in range(6)]
    got=o.fit_residual_bnb(rows,cores,[],policy=pol); b=brute(rows,cores,pol); total+=1
    if not got['certificate']['optimal']: notopt+=1
    elif got['certificate']['objective']<b: worse+=1
print('   random instances',total,'| certified optimal but beaten',worse,'| not certified',notopt,'(v7: 361 beaten)')
print('4. vote free-riding')
rows=[rec(i,'M',{'X':True,'Y':False},fold=i%2) for i in range(6)]+[rec(20+i,'M',{'X':False,'Y':True},fold=i%3) for i in range(12)]+[rec(60+i,'N',{'X':False,'Y':False},fold=i%3) for i in range(12)]
c=o.cross_protocol_certify(rows,['X','Y'],[]); print('   certified',[x.core for x in c['certified_rules']],'(v7: X got in on a fold with none of its own hits)')
print('5. verdict decided by a prior')
rules=[Rule('M4.zoom',vetoes=('prior.low_risk_shop',))]
cs=[Case('a','g','U',False,{'M4.zoom':True,'prior.low_risk_shop':False}),Case('b','g','U',False,{'M4.zoom':True,'prior.low_risk_shop':True})]
print('   erasure',l.verify_anchor_erasure(cs,rules,['M4.zoom'])['passed'],end=' | ')
try:
    import inspect; f=l.verify_prior_isolation; print('new isolation check',inspect.signature(f)); print('  ',f(cs,rules,['prior.low_risk_shop']))
except Exception as e: print('isolation call failed:',type(e).__name__,e)
print('6. unread veto on an external packet')
good=[rec(i,'M',{'c':True,'v':False}) for i in range(9)]+[rec(30+i,'N',{'c':True,'v':True}) for i in range(6)]
r=o.fit_residual_bnb(good,['c'],['v'],external_pool=o.ExternalNegativePool(records=({'c':True,'v':None},)))
print('   admitted',[(x.core,x.vetoes) for x in r['admitted_new_rules']],r['stats'],'(v7: none admitted)')
