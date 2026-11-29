import random, math, itertools
from collections import Counter
rng=random.Random(2017)
pi=0.4; P=[(0.35,0.92),(1.0,0.72),(0.8,0.85)]  # (beta, alpha) for l2,l4,l5
n=1000
data=[]
for i in range(n):
    y=1 if rng.random()<pi else -1
    l=[]
    for b,a in P:
        if rng.random()<b:
            l.append(y if rng.random()<a else -y)
        else: l.append(0)
    data.append((y,tuple(l)))
cnt=Counter(); cntS=Counter()
for y,l in data:
    cnt[l]+=1
    if y==1: cntS[l]+=1
pats=sorted(cnt, key=lambda t:(-t[0],-t[1],-t[2]))
for p in pats: print(p, cnt[p], cntS[p])
print(len(pats), sum(cnt.values()), sum(cntS.values()))
import json; json.dump([[list(p),cnt[p],cntS[p]] for p in pats], open('B.json','w'))
