import sys, lib; lib.MINSPLIT[0]=6
from exp import *
from collections import Counter
seed=int(sys.argv[1]); o=run(seed); data=o['data']; n=len(data)
rng=random.Random(2026)
cnt=Counter(); structs=Counter(); risks=[]; preds=Counter()
def sig(nd): return 'L'+nd.label if nd.kids is None else nd.split+'('+sig(nd.kids[0])+','+sig(nd.kids[1])+')'
for rep in range(1000):
    bs=[data[rng.randrange(n)] for _ in range(n)]
    T=grow(bs,list(range(n)))
    s2=T.kids[1].split if (T.split=='a' and T.kids) else ('root='+str(T.split))
    cnt[s2]+=1
    t=T
    structs[sig(ccp(T,n)[0][1])]+=1
print(cnt.most_common()); print(len(structs)); print(structs.most_common(6))
