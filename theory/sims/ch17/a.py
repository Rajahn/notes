from fractions import Fraction as F
import math
# cases: gold, l1..l6
A = [
 (+1, [+1,0,0,+1,+1,+1]),
 (+1, [+1,0,0,0,+1,+1]),
 (+1, [0,+1,0,-1,+1,+1]),
 (+1, [+1,+1,0,+1,0,+1]),
 (+1, [0,0,0,+1,-1,-1]),
 (-1, [+1,0,0,-1,-1,-1]),
 (-1, [0,-1,-1,-1,-1,-1]),
 (-1, [0,0,0,0,0,0]),
 (-1, [0,-1,0,0,0,0]),
 (-1, [0,-1,0,+1,+1,0]),
 (-1, [0,0,0,0,+1,+1]),
 (+1, [0,0,-1,0,+1,+1]),
]
n=len(A); m=6
for j in range(m):
    cov=sum(1 for y,l in A if l[j]!=0)
    ov=sum(1 for y,l in A if l[j]!=0 and any(l[k]!=0 for k in range(m) if k!=j))
    cf=sum(1 for y,l in A if l[j]!=0 and any(l[k]!=0 and l[k]!=l[j] for k in range(m) if k!=j))
    cor=sum(1 for y,l in A if l[j]!=0 and l[j]==y)
    print(f"LF{j+1}: cov {cov}/{n}={cov/n:.3f} overlap {ov}/{n} conflict {cf}/{n} acc {cor}/{cov}={cor/cov:.3f}")
tot=sum(1 for y,l in A if any(l)); print("total cov",tot)
print("S count", sum(1 for y,l in A if y==1))
# MV
def mv(l):
    s=sum(l); return (1 if s>0 else -1 if s<0 else 0)
for i,(y,l) in enumerate(A): print(i+1,y,l,sum(l),mv(l))
c=sum(1 for y,l in A if mv(l)==y); t=sum(1 for y,l in A if mv(l)==0); print("MV correct",c,"ties",t)
print("---weighted")
accs=[]
for j in range(m):
    cov=sum(1 for y,l in A if l[j]!=0); cor=sum(1 for y,l in A if l[j]!=0 and l[j]==y)
    a=(cor+1)/(cov+2); accs.append(a); print(j+1,cor,cov,round(a,3),round(math.log(a/(1-a)),3))
pi=0.5
for i,(y,l) in enumerate(A):
    s=sum(math.log(accs[j]/(1-accs[j]))*l[j] for j in range(m))
    print(i+1,y,round(s,3), 1 if s>0 else -1, "mv",mv(l))
print(sum(1 for y,l in A if (1 if sum(math.log(accs[j]/(1-accs[j]))*l[j] for j in range(m))>0 else -1)==y))
