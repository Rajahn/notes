"""What happens to the measured score when labels are 'cleaned', program unchanged.

384 tickets, a third truly M. Recorded labels are wrong at random. The program has a fixed true
precision/recall. A reviewer re-judges a set of tickets; the label is replaced by the review.
follow = chance that the reviewer simply repeats the program's answer (same model family, or the
program's answer is visible); otherwise the reviewer is right with prob acc.
"""
import numpy as np
rng=np.random.default_rng(20261224)
N,REP=384,20000
def run(P,R,prev=.33,miss=.12,false=.05,acc=1.,follow=0.,mode='disagree',sticky=0.):
    T=rng.random((REP,N))<prev
    fp_rate=R*prev*(1-P)/P/(1-prev)
    pred=np.where(T,rng.random((REP,N))<R,rng.random((REP,N))<fp_rate)
    lab=np.where(T,rng.random((REP,N))>=miss,rng.random((REP,N))<false)
    right=np.where(rng.random((REP,N))<acc,T,~T)
    rev=np.where(rng.random((REP,N))<follow,pred,right)
    if mode=='none': L=lab
    elif mode=='disagree': L=np.where(pred!=lab,rev,lab)
    elif mode=='all': L=rev
    elif mode=='truth': L=T
    tp=(pred&L).sum(1); p=tp/np.maximum(pred.sum(1),1); r=tp/np.maximum(L.sum(1),1)
    return p.mean()*100,r.mean()*100,((p>=.9)&(r>=.7)).mean()*100
print('columns: precision, recall, % of runs that read as reaching 90/70')
for P,R in ((.80,.65),(.85,.60),(.90,.70),(.92,.46)):
    print(f'--- program true {P:.0%}/{R:.0%}')
    print('  truth               ','%.1f %.1f %.0f'%run(P,R,mode='truth'))
    print('  recorded labels     ','%.1f %.1f %.0f'%run(P,R,mode='none'))
    for name,acc,fol in (('perfect reviewer',1.,0.),('AI 90% right, independent',.9,0.),
                         ('AI repeats program 25%',.9,.25),('AI repeats program 50%',.9,.5),('AI repeats program 75%',.9,.75)):
        a=run(P,R,acc=acc,follow=fol); b=run(P,R,acc=acc,follow=fol,mode='all')
        print('  %-26s disagreements only %.1f %.1f %.0f | every ticket %.1f %.1f %.0f'%((name,)+a+b))
