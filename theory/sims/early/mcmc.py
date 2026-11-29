import numpy as np
from fractions import Fraction as F
w=[F(4),F(2),F(1),F(1)]; Z=sum(w); pi=[x/Z for x in w]
P=[[F(0)]*4 for _ in range(4)]
for i in range(4):
    for j in range(4):
        if i!=j: P[i][j]=F(1,3)*min(F(1),w[j]/w[i])
    P[i][i]=1-sum(P[i][j] for j in range(4) if j!=i)
for r in P: print([str(x) for x in r])
print("piP",[str(sum(pi[i]*P[i][j] for i in range(4))) for j in range(4)])
print("DB", all(pi[i]*P[i][j]==pi[j]*P[j][i] for i in range(4) for j in range(4)))
# distribution after t steps from state 3 (index 2)
Pf=np.array([[float(x) for x in r] for r in P]); d=np.array([0,0,1.0,0])
for t in range(1,21):
    d=d@Pf
    if t in (1,2,5,10,20): print(t,np.round(d,4))
# hand run: start h3 (idx2). propose uniformly among others using U1, accept with U2
rng_list=[(0.10,0.62),(0.55,0.31),(0.80,0.70),(0.40,0.95),(0.20,0.45),(0.90,0.15)]
x=2; names=['h1','h2','h3','h4']
for (u1,u2) in rng_list:
    others=[j for j in range(4) if j!=x]; y=others[int(u1*3)]
    a=min(1,float(w[y]/w[x])); acc=u2<a
    print(names[x],"propose",names[y],"A=",a,"U2=",u2,"accept" if acc else "reject")
    if acc: x=y
print("end",names[x])
# long simulation
rng=np.random.default_rng(0); x=2; cnt=np.zeros(4); T=100000
wf=np.array([4,2,1,1.])
for t in range(T):
    others=[j for j in range(4) if j!=x]; y=others[rng.integers(3)]
    if rng.random()<min(1,wf[y]/wf[x]): x=y
    cnt[x]+=1
print("freq",cnt/T)
