import lib; lib.MINSPLIT[0]=6
import exp
from exp import *
rng=random.Random(3); data=canon(sample(60,rng))
data[19]=(data[19][0],'B')
n=60
T=grow(data,list(range(n))); seq=ccp(T,n)
al=[a for a,_ in seq]; mids=[0.0]+[sqrt(al[k]*al[k+1]) for k in range(1,len(al)-1)]+[10.0]
cv=[0]*len(mids); pc=[[0]*n for _ in mids]
for v in range(5):
    te=[i for i in range(n) if i%5==v]; tr=[i for i in range(n) if i%5!=v]
    sub=[data[i] for i in tr]; Tv=grow(sub,list(range(48))); sv=ccp(Tv,48)
    for k,m in enumerate(mids):
        t=seqpick(sv,m)
        for i in te:
            c=C[(data[i][1],predict(t,data[i][0]))]; cv[k]+=c; pc[k][i]=c
cvm=[c/n for c in cv]; se=[(sum((x-cvm[k])**2 for x in pc[k])/(n-1)/n)**0.5 for k in range(len(mids))]
print([len(leaves(t)) for a,t in seq],[round(a,4) for a in al],[round(c,4) for c in cvm],[round(s,4) for s in se],[round(risk(lambda x:predict(t,x)),4) for a,t in seq])
