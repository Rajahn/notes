import lib; lib.MINSPLIT[0]=6
from exp import *
from collections import Counter
o=run(3); data=o['data']; n=len(data)
def gains(idx):
    ys=[data[i][1] for i in idx]; out={}
    for j in PRED:
        L=[data[i][1] for i in idx if data[i][0][j]==0]; R=[data[i][1] for i in idx if data[i][0][j]==1]
        if L and R: out[j]=round(H(ys)-(len(L)*H(L)+len(R)*H(R))/len(idx),4)
    return out
root=list(range(n)); A1=[i for i in root if data[i][0]['a']==1]
B0=[i for i in A1 if data[i][0]['b']==0]; B1=[i for i in A1 if data[i][0]['b']==1]
print('root',gains(root)); print('A1',gains(A1)); print('A1b0',gains(B0)); print('A1b1',gains(B1))
# bootstrap
rng=random.Random(2026)
cnt=Counter(); structs=Counter(); risks=[]
for rep in range(1000):
    bs=[data[rng.randrange(n)] for _ in range(n)]
    T=grow(bs,list(range(n)))
    s1=T.split
    s2=None
    if T.kids:
        k=T.kids[1] if T.split=='a' else None
        s2=k.split if k else None
    cnt[(s1,s2)]+=1
    seq=ccp(T,n)
    # structure of T(alpha) for alpha = 0.025 
    t=seqpick(seq,0.025)
    def sig(nd): return 'L'+nd.label if nd.kids is None else nd.split+'('+sig(nd.kids[0])+','+sig(nd.kids[1])+')'
    structs[sig(t)]+=1
    risks.append(risk(lambda x:predict(t,x)))
print(cnt.most_common())
print(structs.most_common(8))
print('mean true risk pruned at 0.025',sum(risks)/len(risks))
