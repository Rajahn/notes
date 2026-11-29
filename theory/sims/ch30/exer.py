INF=10**9
def join(a,b): return (min(a[0],b[0]),max(a[1],b[1]))
def meet(a,b):
    l,u=max(a[0],b[0]),min(a[1],b[1]); return None if l>u else (l,u)
A=(0,0);it=[A]
while True:
    g=meet(A,(-INF,44)); nxt=join((0,0),(g[0]+10,g[1]+10)); it.append(nxt)
    if nxt==A:break
    A=nxt
print(it,'exit',meet(A,(45,INF)))
h=0;R=[0]
while h<45: h+=10;R.append(h)
print(R)
# ex 30.2 predicates x<=3, x=5 on mod 8
key=lambda x:(x<=3,x==5)
bl={}
for x in range(8): bl.setdefault(key(x),[]).append(x)
print(bl)
# ex Craig
from itertools import product
def A(a,c,q,r,t): return (a or c) and ((not a) or q) and ((not c) or r) and ((not t) or q)
def B(q,r,t,d): return (not q) and ((not r) or d) and (not d) and t
print('unsat',not any(A(a,c,q,r,t) and B(q,r,t,d) for a,c,q,r,t,d in product([0,1],repeat=6)))
projA={(q,r,t) for a,c,q,r,t in product([0,1],repeat=5) if A(a,c,q,r,t)}
projB={(q,r,t) for q,r,t,d in product([0,1],repeat=4) if B(q,r,t,d)}
print('projA',sorted(projA),'projB',sorted(projB))
strong=lambda q,r,t:(q or r) and ((not t) or q)
weak=lambda q,r,t: q or r or (not t)
mid=lambda q,r,t: q or r
allv=list(product([0,1],repeat=3))
print('strong==projA',{v for v in allv if strong(*v)}==projA,'weak==not projB',{v for v in allv if weak(*v)}==set(allv)-projB)
for nm,I in [('strong',strong),('mid',mid),('weak',weak)]:
    print(nm,'A->I',all(I(*v) for v in projA),'I&B unsat',not any(I(*v) for v in projB))
# ex over-refinement n=1000 m=30
n=1000; print((n-1)/2**31)
m=0
while (999)/2**(m+1)>0.01: m+=1
print('min m',m)
