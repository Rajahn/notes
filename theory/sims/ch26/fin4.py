import random
from fin3 import sample, em_grouped, initB
from toy import *
from collections import Counter
# gold only
for k in [10,30,100]:
    rb=[];rp=[]
    for seed in range(20):
        rng=random.Random(1000+seed); d=sample(5000,rng); g=sample(k,rng)
        nb=Counter(); tb=Counter(); np_=Counter(); tp=Counter()
        for a,b,p,u,v in g: nb[(u,v)]+=b; tb[(u,v)]+=1; np_[(u,v)]+=p; tp[(u,v)]+=1
        thb={(u,v):(nb[(u,v)]/tb[(u,v)] if tb[(u,v)] else 0.0) for u in U for v in V}
        thp={(u,v):(np_[(u,v)]/tp[(u,v)] if tp[(u,v)] else 0.0) for u in U for v in V}
        rb.append(acc(thb,wide,2)); rp.append(acc(thp,wide,3))
    print('gold only',k,round(sum(rb)/20,3),round(sum(rp)/20,3))
