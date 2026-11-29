import math, itertools
from math import comb, factorial, log, sqrt, pi, e
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
p=[0,0,0,0,0,1,0,0]
def mask(f): return sum(1<<i for i in range(8) if f(i))
A=mask(lambda i:cases[i][0]==1); Bm=mask(lambda i:cases[i][1]==1); P=mask(lambda i:p[i]==1)
LS=mask(lambda i:cases[i][2]=='S'); LB=mask(lambda i:cases[i][2]=='B'); LO=mask(lambda i:cases[i][2]=='O')
ALL=0xFF
def s(x): return ''.join('1' if x>>i&1 else '0' for i in range(8))  # case1 first
for n,v in [('A',A),('Bm',Bm),('P',P),('LS',LS),('LB',LB),('LO',LO)]: print(n,s(v),v)
groups={'11':A&Bm,'10':A&~Bm&ALL,'01':~A&Bm&ALL,'00':~A&~Bm&ALL}
tot=0;sep=0
for k,g in groups.items():
    cnt={l:bin(g&L).count('1') for l,L in [('S',LS),('B',LB),('O',LO)]}
    opp=cnt['S']*cnt['B']+cnt['S']*cnt['O']+cnt['B']*cnt['O']
    gp=g&P; gn=g&~P&ALL
    sp=0
    Ls=[LS,LB,LO]
    for i,L1 in enumerate(Ls):
        for j,L2 in enumerate(Ls):
            if i!=j: sp+=bin(gp&L1).count('1')*bin(gn&L2).count('1')
    print(k,s(g),g,cnt,'opp',opp,'gp',s(gp),'gn',s(gn),'sep',sp)
    tot+=opp;sep+=sp
print('total opp',tot,'sep by p',sep)
# also b separates opposite pairs within group of a only?
# union-find example: case3 b unknown
facts=[(1,1,0),(1,1,0),(1,None,0),(1,0,0),(1,0,0),(1,0,1),(0,1,0),(0,0,0)]
def dist(x,y): return any(u is not None and v is not None and u!=v for u,v in zip(x,y))
pairs=[(i+1,j+1) for i in range(8) for j in range(i+1,8) if not dist(facts[i],facts[j])]
print('indist pairs',pairs)
parent=list(range(9)); rank=[0]*9
def find(x):
    path=[]
    while parent[x]!=x: path.append(x); x=parent[x]
    for q in path: parent[q]=x
    return x
def union(x,y):
    rx,ry=find(x),find(y)
    if rx==ry: return 'same'
    if rank[rx]<rank[ry]: rx,ry=ry,rx
    parent[ry]=rx
    if rank[rx]==rank[ry]: rank[rx]+=1
    return f'{ry}->{rx}'
for (x,y) in [(4,5),(1,2),(3,4),(2,3),(1,3),(3,5)]:
    print('union',x,y,union(x,y),parent[1:],rank[1:])
print('find5',find(5),parent[1:])
comps={}
for i in range(1,9): comps.setdefault(find(i),[]).append(i)
print(comps)
# Bell numbers, Catalan
def bell(n):
    B=[1]
    for k in range(n): B.append(sum(comb(k,i)*B[i] for i in range(k+1)))
    return B
print('bell',bell(8))
cat=[comb(2*k,k)//(k+1) for k in range(10)]
print('catalan',cat)
print('kraft partial',[sum(cat[L-1]*2**-(2*L-1) for L in range(1,N+1)) for N in (5,10,100,1000)] if False else '')
cat2=[1]
for k in range(1,2001): cat2.append(cat2[-1]*2*(2*k-1)//(k+1))
for N in (5,10,100,1000,2000): print(N, sum(cat2[L-1]/2**(2*L-1) for L in range(1,N+1)))
# Stirling
for n in (5,10,20):
    st=sqrt(2*pi*n)*(n/e)**n
    print(n,factorial(n),st,st/factorial(n),factorial(n)/st,math.exp(1/(12*n+1)),math.exp(1/(12*n)))
def H(q): return -q*log(q)-(1-q)*log(1-q)
for n,k in [(100,10),(100,50),(20,3),(1000,10)]:
    lc=log(comb(n,k))
    print(n,k,comb(n,k),round(lc,3),'nH',round(n*H(k/n),3),'klnn/k',round(k*log(n/k),3),'klnen/k',round(k*log(e*n/k),3),'lower nH-ln(n+1)',round(n*H(k/n)-log(n+1),3))
print('ln C(100,50) approx', 100*log(2)-0.5*log(pi*100/2), log(comb(100,50)))
# pascal / sauer sum
print(sum(comb(10,i) for i in range(3)), (e*10/2)**2)
# hashing birthday
for N,b in [(10**6,32),(10**6,64),(10**5,32),(77163,32)]:
    M=2**b; pairs=N*(N-1)/2
    print(N,b,'expected pairs',pairs/M,'Pr(no coll)<=',math.exp(-N*(N-1)/(2*M)))
print('words for 10000 cases', math.ceil(10000/64))
