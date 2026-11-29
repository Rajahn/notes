import itertools
def ji(x):
    a,b,p=x
    if a==0: return 'O'
    return 'S' if (b^p) else 'B'
def wu(x):
    a,b,p=x
    if a==0: return 'O'
    return 'S' if (b or p) else 'B'
viol=0;edges=0
for x in itertools.product([0,1],repeat=3):
    if x[0]==0: continue
    for j in [1,2]:
        if x[j]==0:
            y=list(x);y[j]=1;y=tuple(y);edges+=1
            if ji(x)=='S' and ji(y)=='B': viol+=1; print('viol',x,y)
print(viol,edges)
x=(1,0,0)
for tgt in 'SO':
    best=min(sum(a!=b for a,b in zip(x,z)) for z in itertools.product([0,1],repeat=3) if wu(z)==tgt)
    print(tgt,best,[z for z in itertools.product([0,1],repeat=3) if wu(z)==tgt and sum(a!=b for a,b in zip(x,z))==best])
# f model in 8.6: fidelity
print(0.5*0.8+0.5*0.8)
