"""Same program (truly 80%/65% or 90%/60%), three ways to read its score. Fast, cell-based."""
import numpy as np
rng=np.random.default_rng(3)
N,prev=1000,.33
def cells(P,R,acc,follow):
    fp=R*prev*(1-P)/P/(1-prev); size,rate={},{}
    for pred in (1,0):
        for ai in (1,0):
            a=prev*(R if pred else 1-R); b=(1-prev)*(fp if pred else 1-fp)
            g=lambda t: follow*(ai==pred)+(1-follow)*(acc if ai==t else 1-acc)
            m,n=a*g(1),b*g(0); size[pred,ai]=N*(m+n); rate[pred,ai]=m/(m+n)
    return size,rate
for P,R in ((.80,.65),(.90,.60)):
    for acc,fol in ((.9,0.),(.9,.25),(.9,.5)):
        size,rate=cells(P,R,acc,fol); keys=list(size)
        aiP=size[1,1]/(size[1,1]+size[1,0]); aiR=size[1,1]/(size[1,1]+size[0,1])
        guess={(1,1):.93,(1,0):.6,(0,1):.5,(0,0):.08}
        w=np.array([size[k]*np.sqrt(guess[k]*(1-guess[k])) for k in keys]); sz=np.array([size[k] for k in keys]); rt=np.array([rate[k] for k in keys])
        line=[f'true {P:.0%}/{R:.0%} follow {fol}: AI labels alone read {aiP*100:.0f}/{aiR*100:.0f}']
        for B in (60,100,150,200):
            m=np.maximum(2,np.rint(B*w/w.sum())).astype(int); m=np.minimum(m,np.maximum(1,sz.astype(int)))
            x=rng.binomial(m,rt,(40000,4))/m*sz
            tp=x[:,0]+x[:,1]; fn=x[:,2]+x[:,3]
            p=tp/(sz[0]+sz[1]); r=tp/(tp+fn)
            line.append('B=%d -> %.0f±%.0f / %.0f±%.0f'%(B,p.mean()*100,1.96*p.std()*100,r.mean()*100,1.96*r.std()*100))
        print(' | '.join(line))
