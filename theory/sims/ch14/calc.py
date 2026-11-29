import itertools, math
from collections import Counter
y = ['S','S','B','B','B','S','O','O']
hours=[30,6,36,12,40,20,60,52]
N=None
F = {
 'a':[1,1,1,1,1,1,0,0],
 'b':[1,1,1,0,0,0,1,0],
 'p':[0,0,0,0,0,1,0,0],
 'r':[int(h>25) for h in hours],
 's':[0,1,1,1,0,1,0,1],
 'g':[1,None,1,0,None,0,1,None],
 'a2':[int(h<=50) for h in hours],
}
for k,v in F.items(): print(k,v)
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
print('opp pairs',len(pairs))
def P(t):
    v=F[t]; return {(i,j) for (i,j) in pairs if v[i] is not None and v[j] is not None and v[i]!=v[j]}
for t in F: print(t,len(P(t)),sorted((i+1,j+1) for i,j in P(t)))
def f(S):
    u=set()
    for t in S: u|=P(t)
    return len(u)
# greedy
names=['a','b','p','r','s','g','a2']
G=[];
for step in range(6):
    gains={t:f(G+[t])-f(G) for t in names if t not in G}
    print('step',step,'f',f(G),gains)
    best=max(gains,key=lambda t:gains[t])
    if gains[best]==0: break
    G.append(best)
print('greedy',G,f(G))
# optimum per k
for k in range(1,6):
    best=max(itertools.combinations(names,k),key=f)
    allbest=[c for c in itertools.combinations(names,k) if f(c)==f(best)]
    print(k,f(best),allbest[:6])
# minimal full cover
full=f(names)
print('full',full)
for k in range(1,7):
    cs=[c for c in itertools.combinations(names,k) if f(c)==full]
    if cs: print('min cover size',k,cs); break
