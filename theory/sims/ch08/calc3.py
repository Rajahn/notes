from fractions import Fraction as F
import itertools
cases=[(1,1,0),(1,1,0),(1,1,0),(1,0,0),(1,0,0),(1,0,1),(0,1,0),(0,0,0)]
def wu(x):
    a,b,p=x
    if a==0: return 'O'
    return 'S' if (b or p) else 'B'
Z=list(itertools.product([0,1],repeat=3))
pa=F(6,8);pb=F(4,8);pp=F(1,8)
def prod(z):
    m=[pa,pb,pp]; r=F(1)
    for zi,mi in zip(z,m): r*= mi if zi else 1-mi
    return r
emp={z:F(cases.count(z),8) for z in Z}
uni={z:F(1,8) for z in Z}
x=(1,0,1); y=wu(x)
names='abp'
for k in [1,2]:
  for idx in itertools.combinations(range(3),k):
    A=lambda z: all(z[i]==x[i] for i in idx)
    out=[]
    for nm,D in [('emp',emp),('prod',{z:prod(z) for z in Z}),('uni',uni)]:
        cov=sum(D[z] for z in Z if A(z))
        prec=sum(D[z] for z in Z if A(z) and wu(z)==y)/cov if cov else None
        out.append((nm,str(prec),str(cov)))
    print([names[i]+'='+str(x[i]) for i in idx],out)
