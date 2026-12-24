"""How many blind human answers are needed to know precision and recall, with and without AI sorting.

Pool of 1,000 fresh tickets, 31.5% truly M. The program flags some of them. An AI labels every ticket;
humans answer only a sample, without seeing either. Three ways to choose and combine that sample.
"""
import numpy as np
rng=np.random.default_rng(7)
N,REP=1000,4000
def world(P,R,acc,follow,prev=.315):
    T=rng.random(N)<prev
    fp=R*prev*(1-P)/P/(1-prev)
    pred=np.where(T,rng.random(N)<R,rng.random(N)<fp)
    ai=np.where(rng.random(N)<follow,pred,np.where(rng.random(N)<acc,T,~T))
    return T,pred,ai
def est(T,pred,strata,alloc):
    """Stratified estimate; alloc = share of the human budget per stratum."""
    tp=fn=fl=0
    for s,m in alloc.items():
        idx=np.flatnonzero(strata==s); n=len(idx)
        if n==0: continue
        m=min(n,max(2,int(round(m))))
        rate=T[rng.choice(idx,m,replace=False)].mean()
        if s[0]=='1': tp+=n*rate; fl+=n
        else: fn+=n*rate
    return tp/max(fl,1), tp/max(tp+fn,1e-9)
def ideal(sizes,rates,B):
    w={s:sizes[s]*np.sqrt(max(rates[s]*(1-rates[s]),.02)) for s in sizes}
    t=sum(w.values()); return {s:B*w[s]/t for s in sizes}
for P,R in ((.90,.60),(.92,.72)):
  for name,acc,fol in (('AI 90% right, independent',.9,0.),('AI repeats program 25%',.9,.25),('AI repeats program 50%',.9,.5)):
    print(f'--- program {P:.0%}/{R:.0%}, {name}')
    for B in (60,100,150,200,300):
        out={k:[] for k in ('random','by program','program x AI','AI labels only')}
        for _ in range(REP//4):
            T,pred,ai=world(P,R,acc,fol)
            tp,tr=(pred&T).sum()/pred.sum(),(pred&T).sum()/T.sum()
            i=rng.choice(N,B,replace=False)
            p=T[i][pred[i]].mean() if pred[i].any() else np.nan
            r=pred[i][T[i]].mean() if T[i].any() else np.nan
            out['random'].append((p-tp,r-tr))
            s1=np.array(['1' if x else '0' for x in pred])
            out['by program'].append(np.subtract(est(T,pred,s1,{'1':B*.35,'0':B*.65}),(tp,tr)))
            s2=np.array([('1' if x else '0')+('1' if y else '0') for x,y in zip(pred,ai)])
            sizes={s:(s2==s).sum() for s in ('11','10','01','00')}
            guess={'11':.93,'10':.6,'01':.5,'00':.08}
            a=ideal(sizes,guess,B)
            out['program x AI'].append(np.subtract(est(T,pred,s2,a),(tp,tr)))
            out['AI labels only'].append(((pred&ai).sum()/pred.sum()-tp,(pred&ai).sum()/ai.sum()-tr))
        row=[]
        for k,v in out.items():
            v=np.array(v)*100; row.append('%s: P±%.1f R±%.1f (bias %.1f/%.1f)'%(k,1.96*np.nanstd(v[:,0]),1.96*np.nanstd(v[:,1]),np.nanmean(v[:,0]),np.nanmean(v[:,1])))
        print(B,' | '.join(row))
