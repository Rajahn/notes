"""Final checks: can min_tp be tuned, entity purge behaviour, certification sizes at deployment prevalence, VoI arithmetic."""
import sys, math, itertools
import numpy as np
sys.path.insert(0, __import__('os').environ['CAPE_REPO'])  # checkout of the reviewed commit
from cli.iteration import evolve_outer_v7 as o
from cli.iteration.ceiling_statistics import upper_bound
def rec(i,label,vals,entity,fold): return o.OuterRecord(case_id=f'r{i}',entity=entity,group=f'g{i}',fold=fold,label=label,parent_positive=False,values=vals)
neg=[rec(900+i,'N',{'c':False},f'n{i}',i%3) for i in range(30)]
def cert(tps,**kw): return o.cross_protocol_certify([rec(i,'M',{'c':True},e,f) for i,(e,f) in enumerate(tps)]+neg,['c'],[],policy=o.OuterLoopPolicy(**kw))['admitted_count']
print('A. seam-like 4/0/0 (4 entities, folds 2/1/1) by min_tp:',{t:cert([('a',0),('b',0),('c',1),('d',2)],min_tp=t) for t in range(1,6)})
print('   stain-like 2/0/0 (2 entities, 2 folds) by min_tp:',{t:cert([('a',0),('b',1)],min_tp=t) for t in range(1,4)})
print('B. 24/0/0, 8 shops, every shop spans all 3 folds -> admitted',cert([(f's{i%8}',(i//8)%3) for i in range(24)]))
print('   24/0/0, 8 shops, each shop inside one fold    -> admitted',cert([(f's{i%8}',(i%8)%3) for i in range(24)]))
print('C. bits: TP on natural mix',round(math.log2(1+.95/20),4),' U',round(math.log2(1-.095),3),' N',round(math.log2(.05),2),' 8/0/0 worth at most',round(8*math.log2(1.05),2),'bits; need',round(math.log2(20),2))
rng=np.random.default_rng(5); nat=np.array([.121,.60,.279]); U=np.array([1.,-20.,-2.]); lam=.95/20; g=np.log1p(lam*U)
def power(rates,pool,alpha=.05,m=1,reps=4000):
    r=nat*np.array(rates); tot=r.sum(); nf=rng.poisson(pool*tot,reps); k=max(1,nf.max()); lab=rng.choice(3,(reps,k),p=r/tot)
    path=np.cumsum(g[lab],1); ok=np.arange(k)[None]<nf[:,None]; hit=np.where(ok,path,-9e9)>=math.log(m/alpha); a=hit.any(1)
    return round(a.mean(),2), int(np.where(a,hit.argmax(1)+1,nf).mean()), round(100*r[1]/tot,2)
print('D. deployment mix M 12.1%: release-level marginal slice')
for name,q in [('+15pp clean slice (q_N .005%, q_U .05%)',(.15,.00005,.0005)),('+15pp, zero N, q_U .05%',(.15,0,.0005)),('+15pp, break-even',(.15,.121*.15/20/.60,0)),('+4pp three sparse, zero N',(.04,0,.0002)),('+15pp but 5% N share x2',(.15,2*.121*.15/20/.60,0))]:
    print('  ',name,{p:power(q,p) for p in (2500,4000,6000,14000)})
print('   clean TPs needed',math.ceil(math.log(20)/math.log1p(lam)),' packets for +15pp',round(65/(.121*.15)),' for +4pp',round(65/(.121*.04)),' limit 62')
print('E. prevalence shift: odds ratio',round((.289/.711)/(.121/.879),2),' pooled 71:7 ->',round(71/7/((.289/.711)/(.121/.879))/(1+71/7/((.289/.711)/(.121/.879))),3),' main 31:1 ->',round(31/2.952/(1+31/2.952),3))
print('F. ROI: FPR budget at TPR .5 in an 8:11 zone',round(.5*8/(20*11),4),' zero-error n',math.ceil(math.log(.05)/math.log(1-.5*8/220)),' P(0/11|FPR)',{f:round((1-f)**11,2) for f in (.018,.1,.2)}, ' n for one error', next(n for n in range(100,500) if upper_bound(1,n)<=.5*8/220))
def voi(p,se,fn,fu,r=.5,c=.1): return round(r*max(0,p[0]*se-20*p[1]*fn-2*p[2]*fu)-c,3)
print('G. VoI minus cost .1:',{'plain':voi((.3,.5,.2),.8,.005,.05),'cluster prior':voi((.6,.25,.15),.8,.005,.05),'cluster prior, sloppy question':voi((.6,.25,.15),.8,.05,.05)},' max tolerable false-pass on N',round(.6*.8/(20*.25),3),round(.3*.8/(20*.5),3))
print('H. OR of k looks when one look misfires 15%:',{k:round(1-.85**k,3) for k in (1,2,3)},' flip 26.3/28.9% -> homogeneous p',[round((1-math.sqrt(1-2*f))/2,3) for f in (.263,.289)])
print('I. PU identification: width of FPR/s from rho in [.07,.20]',round(.13/.93,3),' tolerance q*/s holdout mix',round(.27/(20*.43),4),' deployment mix',round(.121/(20*.60),4))
print('J. k-of-13 minimal DNF terms',{k:math.comb(13,k) for k in (2,3,4)},' class bits single+veto',round(math.log2(117*232),1),' pair+veto',round(math.log2(math.comb(117,2)*232),1))
tp=math.log2(.94/.40); print('K. stage-1 bits per TP',round(tp,2),' pooled 8/0/0',round(8*tp,2),' price 15 subsets',round(math.log2(15),2),' net',round(8*tp-math.log2(15),2),' seam alone',round(4*tp-2,2),' TP floor by class (alpha .05):',{n:math.ceil((L+math.log2(20))/tp) for n,L in (('pooled of 4 cells',math.log2(15)),('single+veto',14.7),('pair+veto',20.6))}, ' (alpha .10) pooled',math.ceil((math.log2(15)+math.log2(10))/tp),' 6 cells net',round(8*tp-math.log2(63),2))
