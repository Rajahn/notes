import numpy as np
from fractions import Fraction as F
L=np.array([(1,1,1),(1,1,1),(1,1,1),(1,0,1),(0,1,1),(0,0,1),(0,0,1),(0,1,0),(0,0,0),(0,0,0)])
n,m=L.shape
g1=L.mean(1)
print('init gamma',g1)
# exact first M-step
gf=[F(int(L[i].sum()),3) for i in range(n)]
S1=sum(gf); S0=n-S1
print('pi1',S1/n, float(S1/n))
for j in range(3):
    sens=sum(gf[i] for i in range(n) if L[i,j]==1)/S1
    spec=sum(1-gf[i] for i in range(n) if L[i,j]==0)/S0
    print('ann',j,'sens',sens,float(sens),'spec',spec,float(spec))
def run(g1,T):
    rows=[]
    for t in range(1,T+1):
        pi1=g1.mean()
        sens=np.array([(g1*(L[:,j]==1)).sum()/g1.sum() for j in range(3)])
        spec=np.array([((1-g1)*(L[:,j]==0)).sum()/(1-g1).sum() for j in range(3)])
        l1=np.full(n,pi1); l0=np.full(n,1-pi1)
        for j in range(3):
            l1=l1*np.where(L[:,j]==1,sens[j],1-sens[j]); l0=l0*np.where(L[:,j]==1,1-spec[j],spec[j])
        ll=np.log(l1+l0).sum(); g1=l1/(l1+l0)
        rows.append((t,ll,pi1,sens,spec,g1.copy(),l1[4],l0[4]))
    return rows
rows=run(g1.copy(),400)
for r in rows:
    t=r[0]
    if t in (1,2,3,5,10,20,50,100,200,400):
        print(t,round(r[1],4),round(r[2],3),np.round(r[3],3),np.round(r[4],3),'g5',round(r[5][4],3),'g4',round(r[5][3],3),'g8',round(r[5][7],3), 'g6', round(r[5][5],3))
r=rows[0]; print('item5 l1,l0',r[6],r[7], r[6]/(r[6]+r[7]))
lls=[r[1] for r in rows]
for t in range(1,len(lls)):
    if lls[t]-lls[t-1]<1e-6: print('first iter with increase<1e-6:',t+1); break
print('monotone', all(np.diff(lls)>=-1e-12))
# label-switched mirror: start from 1-g
rows2=run(1-g1,400); r=rows2[-1]; print('mirror',round(r[1],4),round(r[2],3),np.round(r[3],3),np.round(r[4],3))
# hard MV init
mv=(L.sum(1)>=2).astype(float); rows3=run(mv,50); r=rows3[-1]; print('hardMV init',round(r[1],4),round(r[2],3),np.round(r[3],3),np.round(r[4],3),np.round(r[5],3))
print('C-oracle?'); 
for j in range(3):
    rows4=run(L[:,j].astype(float),300); r=rows4[-1]; print('init=ann',j,round(r[1],4),round(r[2],3),np.round(r[3],3),np.round(r[4],3))
