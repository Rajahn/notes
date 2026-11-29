import lib; lib.MINSPLIT[0]=6
from exp import *
o=run(3); data=o['data']; n=60; seq=o['seq']
al=[a for a,_ in seq]
mids=[0.0]+[sqrt(al[k]*al[k+1]) for k in range(1,len(al)-1)]+[10.0]
print('mids',mids)
def sig(nd): return 'L'+nd.label if nd.kids is None else nd.split+'('+sig(nd.kids[0])+','+sig(nd.kids[1])+')'
cv=[0]*len(mids); pc=[[0]*n for _ in mids]
for v in range(5):
    te=[i for i in range(n) if i%5==v]; tr=[i for i in range(n) if i%5!=v]
    sub=[data[i] for i in tr]; Tv=grow(sub,list(range(48))); sv=ccp(Tv,48)
    print('fold',v+1,[(round(a,4),sig(t)) for a,t in sv])
    for k,m in enumerate(mids):
        t=seqpick(sv,m)
        for i in te:
            c=C[(data[i][1],predict(t,data[i][0]))]; cv[k]+=c; pc[k][i]=c
    print('   fold costs',[sum(pc[k][i] for i in te) for k in range(len(mids))])
cvm=[c/n for c in cv]
se=[(sum((x-cvm[k])**2 for x in pc[k])/(n-1)/n)**0.5 for k in range(len(mids))]
print('cv',[round(c,4) for c in cvm],'sums',cv); print('se',[round(s,4) for s in se])
