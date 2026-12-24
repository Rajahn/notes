"""Remaining checks on 190fbbb: prior isolation, ask plan, selection yardstick, solver parity. Synthetic only."""
import sys, json, random; sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from fractions import Fraction
from itertools import combinations
from cli.iteration import evolve_lattice_v6 as l
from cli.iteration.evolve_signed import Rule
from cli.iteration.fact_contracts import MechanismSpec
from cli.iteration.fact_diagnosis import compute_acquirable_gap_sets
from cli.iteration.fact_lattice import compile_plan
from cli.iteration.frontier_search import Candidate, _AnchoredSpace, nested_calibrate_anchored
part=sys.argv[1]
if part=='small':
    for rs in ([Rule('M4.zoom',vetoes=('prior.low_risk_shop',))],[Rule('M4.zoom',vetoes=('strong_exempt',))]):
        try: print('5. prior isolation',rs[0].vetoes,'->',l.verify_prior_isolation(rs,['prior.low_risk_shop']))
        except Exception as e: print('5. prior isolation',rs[0].vetoes,'-> raises',type(e).__name__,e)
    # 6 tickets need both facts a and b (two different asks); 4 tickets need only c (one ask closes them) but also lack a for another proof
    specs=[MechanismSpec('p1',('a','b')),MechanismSpec('p2',('c',))]
    rows=[{'a':None,'b':None,'c':False}]*6+[{'a':None,'b':False,'c':None}]*0+[{'a':None,'b':True and None,'c':None}]*4
    r=compute_acquirable_gap_sets(rows,'M'*10,specs,actions={'ask_a':['a'],'ask_b':['b'],'ask_c':['c']},immutable_false_slots=('c',))
    print('asks: touched',r['action_gains'],'| closes alone',r['one_step_gains'],'| actionable rate',r['actionable_gap_rate'],'| one-step closure rate',r['one_step_closure_upper'])
    p=compile_plan(r['action_gains']); order=[a['then'] for a in p['outputs']['action']['value']['then']['$first']]
    print('   plan order',order,'| on the last ticket, flags',r['flags'][-1],'-> asks',next(a for a in order if r['flags'][-1]['gap_'+a]),'although only ask_c alone would settle it')
    # does the final gate look at optimism?
    rng=random.Random(3); n=0; bad=[]
    for t in range(60):
        labels='M'*60+'N'*60; g=list(range(120)); parent=sum(1<<i for i in range(27))
        bank={'g%d'%k:{'t':sum(1<<i for i in rng.sample(range(27,60),rng.randint(2,8)))|sum(1<<i for i in rng.sample(range(60,120),rng.choice((0,0,1,2))))} for k in range(6)}
        r=nested_calibrate_anchored(labels,parent,0,bank,g,folds=5)
        if r['selected']:
            n+=1
            if r['adjusted_precision']<Fraction(9,10): bad.append((float(r['precision']),float(r['adjusted_precision'])))
    print('selected runs',n,'of 60; of these with optimism-adjusted precision under 0.90:',len(bad),'e.g.',[tuple(round(x,3) for x in b) for b in bad[:3]])
else:
    seed=int(part); rng=random.Random(seed); bad=0; total=300
    for _ in range(total):
        size=14; labels=''.join(rng.choice('MMMNNU') for _ in range(size)); allb=(1<<size)-1
        parent=rng.getrandbits(size)&rng.getrandbits(size); pn=rng.getrandbits(size)&rng.getrandbits(size)&rng.getrandbits(size)&~parent
        ents=[rng.randrange(9) for _ in range(size)]; mm=rng.choice((0,1,2)); mode=rng.choice(('multi_branch_only','all_new_branches')); cap=rng.choice((1,2)); lim=rng.choice((2,3)); paired=rng.choice((None,allb))
        H=rng.getrandbits(size); guard=rng.choice(({},{'H':dict(mask=H,max_extra_fp_n=0,max_extra_fp_u=1)}))
        bank={g:{'t%d'%j:Candidate(rng.getrandbits(size)&rng.getrandbits(size),rng.randrange(3),rng.randrange(2),r2_mask=rng.getrandbits(size)&rng.getrandbits(size)) for j in range(3)} for g in 'abc'}
        sp=_AnchoredSpace(labels,parent,pn,bank,None,paired,max_per_group=cap,max_rules=lim,entity_groups=ents,min_marginal_groups=mm,marginal_mode=mode,guard_domains=guard)
        pop=allb if rng.random()<.5 else rng.getrandbits(size)|1
        pts,cert=sp.search(pop,None); m,nn,uu=sp.labels
        doms={k:v&allb for k,v in sp.domains.items()}; base=sp.project(sp.parent,pop,doms)
        keys=list(sp.bank); feas={}
        for k in range(lim+1):
            for sub in combinations(keys,k):
                per={}
                for g,_ in sub: per[g]=per.get(g,0)+1
                if any(v>cap for v in per.values()): continue
                st=sp.program(sub); p=sp.project(st,pop,doms)
                if not all(g.accepts(p.domain_counts[n],base.domain_counts[n],p.unmeasured_mask&doms[n]) for n,g in sp.guards.items()): continue
                def ent(key): 
                    h=sp.bank[key].mask&sp.eligible&pop&m
                    return {ents[i] for i in range(size) if h>>i&1}
                es={key:ent(key) for key in sub}; ok=True
                if mm:
                    for key in sub:
                        if mode=='all_new_branches' or per[key[0]]>1:
                            others=set().union(*(es[q] for q in sub if q!=key)) if len(sub)>1 else set()
                            if len(es[key]-others)<mm: ok=False
                if ok: feas[p.vector]=1
        front={v for v in feas if not any(w!=v and all(x<=y for x,y in zip(w,v)) for w in feas)}
        got={p.vector for p in pts}
        if not front<=got or any(g not in feas for g in got): bad+=1
    print('solver parity seed',seed,': instances',total,'mismatches',bad)
