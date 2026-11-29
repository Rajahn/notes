from irep import *
import itertools, random
def full(ps,pos,pool,verbose=False):
    rules=[]
    pool=list(pool)
    while any(D[i][4]==pos for i in pool):
        P=[i-1 for i in ps if i-1 in pool]; G=[i for i in pool if i not in P]
        if not any(D[i][4]==pos for i in G): break
        c=grow(G,pos,verbose)
        if not c: break
        v,cp,p,nn=prune(P,pos,c,verbose)
        # IREP stop: accuracy on prune set < 50%
        if p+nn==0 or p<nn: 
            rules.append(('STOP',cname(c),cname(cp),p,nn)); break
        rules.append((cname(c),cname(cp),p,nn))
        pool=[i for i in pool if not sat(D[i],cp)]
    return rules
pool=[i for i in range(len(D)) if D[i][0]==1]
random.seed(1)
ids=[i+1 for i in pool]
seen=0
for ps in itertools.combinations(ids,6):
    r=full(ps,'S',pool)
    if len(r)>=2 and r[1][0]!=r[1][1]:
        print(ps,r); seen+=1
        if seen>8: break
