import sys, lib
lib.MINSPLIT[0]=int(sys.argv[3])
from exp import *
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    o=run(seed); data=o['data']; n=len(data)
    A1=[i for i in range(n) if data[i][0]['a']==1]; ys=[data[i][1] for i in A1]
    g={}
    for j in 'bqp':
        L=[data[i][1] for i in A1 if data[i][0][j]==0]; R=[data[i][1] for i in A1 if data[i][0][j]==1]
        g[j]=round(H(ys)-(len(L)*H(L)+len(R)*H(R))/len(ys),3)
    k=min(range(len(o['cv'])),key=lambda k:o['cv'][k])
    print(seed,'leaves',o['nleaves'],'cv',[round(c,3) for c in o['cv']],'true',[round(t,3) for t in o['true']],'pick',k,'rows',len(table(data)),g)
