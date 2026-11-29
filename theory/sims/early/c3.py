from math import *
import numpy as np
rng=np.random.default_rng(2)
G=600; r=3; N=G*r; T=360
pb=(T-1)/(N-1)*(T-2)/(N-2)
print('P both siblings in test',pb,'P >=1 sibling in train',1-pb)
acc=(1-pb)*0.97+pb*0.78; print('random-split acc',acc)
# simulate
accs=[]
for t in range(2000):
    perm=rng.permutation(N); test=np.zeros(N,bool); test[perm[:T]]=True
    grp=np.arange(N)//r
    intrain=np.zeros(G,int); np.add.at(intrain,grp[~test],1)
    near=intrain[grp[test]]>0
    a=np.where(near, rng.random(T)<0.97, rng.random(T)<0.78)
    accs.append(a.mean())
print('sim',np.mean(accs))
# feature selection leakage: n=100 random labels, 500 random binary features
def run(n=100,p=500,top=10,inside=False,reps=300):
    out=[]
    for t in range(reps):
        y=rng.integers(0,2,n); X=rng.integers(0,2,(n,p))
        def select(Xs,ys):
            c=np.abs(((Xs==ys[:,None]).mean(0))-0.5); return np.argsort(-c)[:top]
        if not inside: sel=select(X,y)
        folds=rng.permutation(n)%10; correct=0
        for f in range(10):
            tr=folds!=f; te=~tr
            s=select(X[tr],y[tr]) if inside else sel
            agree=(X[tr][:,s]==y[tr][:,None]).mean(0)  # agreement rate
            sign=np.where(agree>=0.5,1,-1)
            # vote: feature value 1 votes for label 1 if sign +1
            votes=((X[te][:,s]*2-1)*sign).sum(1)
            pred=(votes>0).astype(int)
            pred[votes==0]=rng.integers(0,2,(votes==0).sum())
            correct+=(pred==y[te]).sum()
        out.append(correct/n)
    return np.mean(out),np.std(out)
print('outside',run(inside=False))
print('inside',run(inside=True))
print('n200 p300 out',run(n=200,p=300,inside=False,reps=200))
print('n200 p300 in',run(n=200,p=300,inside=True,reps=200))
