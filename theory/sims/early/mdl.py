from math import *
from itertools import product
data=[((1,1),'S'),((1,1),'S'),((1,1),'B'),((1,0),'B'),((1,0),'B'),((1,0),'S'),((0,1),'O'),((0,0),'O')]
def trees(depth):
    for c in 'SBO': yield ('leaf',c)
    if depth>0:
        for j in (0,1):
            for l in trees(depth-1):
                for r in trees(depth-1):
                    yield ('node',j,l,r)
def L(t):
    if t[0]=='leaf': return 1+log2(3)
    return 1+1+L(t[2])+L(t[3])
def pred(t,x):
    while t[0]=='node': t = t[3] if x[t[1]]==1 else t[2]
    return t[1]
res=[]
for rep,n in ((1,8),(10,80)):
  best=[]
  for t in trees(2):
    k=sum(pred(t,x)!=y for x,y in data)*rep
    tot=L(t)+log2(n+1)+log2(comb(n,k))+k
    best.append((round(tot,2),k,round(L(t),2),t))
  best.sort(key=lambda z:z[0]); print(n,best[:6])
jia=('node',0,('leaf','O'),('node',1,('leaf','B'),('leaf','S')))
yi=('node',0,('leaf','O'),('leaf','S'))
for rep,n in ((1,8),(10,80)):
  allt=[]
  for t in trees(2):
    k=sum(pred(t,x)!=y for x,y in data)*rep
    allt.append(L(t)+log2(n+1)+log2(comb(n,k))+k)
  k=2*rep; v=L(jia)+log2(n+1)+log2(comb(n,k))+k
  print(n,'jia',round(v,2),'rank',sorted(allt).index(min(allt,key=lambda z:abs(z-v)))+1, 'better than jia:',sum(a<v-1e-9 for a in allt))
# per-leaf enumerative code
def leaves(t,x):
    path=[]
    while t[0]=='node':
        b=x[t[1]]; path.append(b); t=t[3] if b==1 else t[2]
    return tuple(path)
def perleaf(t,rep):
    from collections import Counter,defaultdict
    g=defaultdict(Counter)
    for x,y in data: g[leaves(t,x)][y]+=rep
    tot=0
    for c in g.values():
        nl=sum(c.values())
        tot+=log2(comb(nl+2,2))+log2(factorial(nl)/prod(factorial(v) for v in c.values()))
    # leaves w/o data cost log2 C(0+2,2)=0
    return tot
def Lstruct(t):  # no leaf labels needed
    if t[0]=='leaf': return 1
    return 2+Lstruct(t[2])+Lstruct(t[3])
for rep,n in ((1,8),(10,80)):
  for nm,t in (('jia',jia),('yi',yi),('constB',('leaf','B'))):
    print(n,nm,round(Lstruct(t)+perleaf(t,rep),2))
  best=min(trees(2),key=lambda t:Lstruct(t)+perleaf(t,rep)); print(' best',best,round(Lstruct(best)+perleaf(best,rep),2))
print('----')
for t in trees(2):
    k=sum(pred(t,x)!=y for x,y in data)*10
    v=L(t)+log2(81)+log2(comb(80,k))+k
    if v<99.71: print(k, round(L(t),2), round(v,2))
print('==== variant log2K per error')
for rep,n in ((1,8),(10,80)):
  r=[]
  for t in trees(2):
    k=sum(pred(t,x)!=y for x,y in data)*rep
    r.append((round(L(t)+log2(n+1)+log2(comb(n,k))+k*log2(3),2),k,round(L(t),2),t))
  r.sort(key=lambda z:z[0]); print(n,r[:3])
  for nm,t in (('jia',jia),('yi',yi),('B',('leaf','B'))):
    k=sum(pred(t,x)!=y for x,y in data)*rep; print(nm,round(L(t)+log2(n+1)+log2(comb(n,k))+k*log2(3),2))
