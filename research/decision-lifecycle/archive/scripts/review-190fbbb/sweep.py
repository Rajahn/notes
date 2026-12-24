"""Does the calibration follow a moving target, and what does the zero-extra-error history guard do once history is read? Synthetic."""
import sys, time, random; sys.path.insert(0,__import__('os').environ['ENGINE_REPO'])
from fractions import Fraction
from cli.iteration.frontier_search import Candidate, nested_calibrate_anchored
b=lambda it: sum(1<<i for i in it)
part=sys.argv[1]
if part=='sweep':
    rng=random.Random(4); labels='M'*127+'N'*180+'U'*77; n=len(labels); parent=b(range(54))|b([127])|b([307,308])
    M=list(range(54,127)); X=[i for i in range(127,n) if i not in (127,307,308)]
    bank={}
    for g in range(6):                                   # written proofs of falling purity inside each mechanism
        own=rng.sample(M,16); bad=rng.sample(X,10); bank['m%d'%g]={'t%d'%k:b(own[:t])|b(bad[:f]) for k,(t,f) in enumerate(((4,0),(6,1),(9,2),(12,4),(16,9)))}
    t0=time.time(); print('target precision -> out-of-fold result, recall target set to 1 so the search never stops early')
    for p in (.80,.85,.90,.93,.95):
        t=time.time(); r=nested_calibrate_anchored(labels,parent,0,bank,list(range(n)),target_precision=p,target_recall=1,max_per_group=1,max_rules=4)
        o=r['oof']; print(f'  P>={p:.0%}: {o.tp}/{o.fp_n}/{o.fp_u}  P {float(r["precision"]):.1%} R {o.tp/127:.1%}  {r["status"]}  rules {len(r["refit"]["program"].rules)}  {time.time()-t:.1f}s')
    print('  whole sweep %.1fs'%(time.time()-t0))
    r=nested_calibrate_anchored(labels,parent,0,bank,list(range(n)),target_precision=.9,target_recall=.5,max_rules=4); print('  same data, P>=90% with recall target 50%:',(r['oof'].tp,r['oof'].fp_n,r['oof'].fp_u),'met',r['met_target'])
else:
    # history: B2 141/1/16 on 197 M; the new rule read there fires 28 times at 80% purity
    nD=384; labels='M'*127+'N'*180+'U'*77+'M'*197+'N'*600+'U'*385; n=len(labels); D=(1<<nD)-1; H=((1<<n)-1)&~D; h=nD
    parent=b(range(54))|b([127])|b([307,308])|b(range(h,h+141))|b([h+197])|b(range(h+797,h+813)); pu=((1<<n)-1)&~parent
    onD=b(range(54,63))|b([130]);
    def run(tp,fp,**guard):
        onH=b(range(h+141,h+141+tp))|b(range(h+300,h+300+fp))
        r=nested_calibrate_anchored(labels,parent,0,{'g':{'new':Candidate(onD|onH)}},list(range(n)),parent_u_mask=pu,target_mask=D,guard_domains={'H':dict(mask=H,**guard)})
        c=r['guard_results']['H']['counts']; return r['status'],bool(r['refit']['program'].rules),c,'P_H %.1f%%'%(100*c[0]/sum(c))
    for tp,fp in ((22,6),(25,3),(27,1)):
        print(f'history read: new rule adds +{tp}/+{fp}')
        print('   zero extra errors (today)     ',run(tp,fp,max_extra_fp_n=0,max_extra_fp_u=0))
        print('   not less pure than the parent ',run(tp,fp,non_degrading=True))
        print('   precision floor 88%           ',run(tp,fp,min_precision=.88))
