import lib; lib.MINSPLIT[0]=6
from exp import *
import itertools
o=run(3); data=o['data']; n=len(data)
A1=[i for i in range(n) if data[i][0]['a']==1]
def g(d,idx,j):
    ys=[d[i][1] for i in idx]
    L=[d[i][1] for i in idx if d[i][0][j]==0]; R=[d[i][1] for i in idx if d[i][0][j]==1]
    return H(ys)-(len(L)*H(L)+len(R)*H(R))/len(ys)
dis=[i for i in A1 if data[i][0]['b']!=data[i][0]['q']]
print('disagree cases', [(i+1,data[i]) for i in dis])
for k in (1,2):
    for comb in itertools.combinations(dis,k):
        d=list(data)
        for i in comb: d[i]=(d[i][0],'B' if d[i][1]=='S' else 'S')
        gb,gq=g(d,A1,'b'),g(d,A1,'q')
        if gq>gb:
            T=grow(d,list(range(n))); s=ccp(T,n)
            print(k,[c+1 for c in comb],round(gb,4),round(gq,4)); print(show(s[0][1],d)); 
            for a,t in s: print(round(a,4),len(leaves(t)),round(risk(lambda x:predict(t,x)),4))
            break
    else: continue
    break
# also removal of cases
for k in (1,2,3):
    found=False
    for comb in itertools.combinations(A1,k):
        keep=[i for i in range(n) if i not in comb]; d=[data[i] for i in keep]
        idx=[j for j,i in enumerate(keep) if data[i][0]['a']==1]
        if g(d,idx,'q')>g(d,idx,'b'):
            print('remove',k,[c+1 for c in comb],[data[c] for c in comb]); found=True; break
    if found: break
