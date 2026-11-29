import itertools, math
from math import comb, log, lgamma
from fractions import Fraction as F
def H(counts):
    n=sum(counts); return -sum(c/n*math.log2(c/n) for c in counts if c)
def gini(counts):
    n=sum(counts); return 1-sum((c/n)**2 for c in counts)
# XOR scenario: cases 9-16: (u,v) each combo twice, label S iff u!=v
cases=[]
for u,v in [(0,0),(0,1),(1,0),(1,1)]:
    for _ in range(2): cases.append((u,v,'S' if u!=v else 'B'))
print(cases)
def split(cases, idx):
    res={}
    for c in cases: res.setdefault(c[idx],[]).append(c[2])
    return res
def cnt(lbls): return [lbls.count('S'), lbls.count('B')]
root=cnt([c[2] for c in cases]); print('root',root,H(root),gini(root))
for idx,name in [(0,'u'),(1,'v')]:
    s=split(cases,idx)
    hg=H(root)-sum(len(l)/8*H(cnt(l)) for l in s.values())
    gg=gini(root)-sum(len(l)/8*gini(cnt(l)) for l in s.values())
    print(name,{k:cnt(l) for k,l in s.items()},'IG',hg,'Gini',gg)
# cost: c(S,B)=3 (true S predicted B), c(B,S)=1
def leafcost(lbls):
    s,b=cnt(lbls); return min(s*3, b*1)  # predict B costs 3 per S; predict S costs 1 per B
print('root cost', leafcost([c[2] for c in cases]))
for idx in [0,1]:
    s=split(cases,idx); print('split cost', sum(leafcost(l) for l in s.values()))
# w = u xor v
w=[(c[0]^c[1],c[2]) for c in cases]
s={}
for x,l in w: s.setdefault(x,[]).append(l)
print('IG w', H(root)-sum(len(l)/8*H(cnt(l)) for l in s.values()))

# Fourier: encoding 0->+1, 1->-1 ; output true -> -1
def fourier(f,m):
    pts=list(itertools.product([1,-1],repeat=m))
    co={}
    for r in range(m+1):
        for A in itertools.combinations(range(m),r):
            s=F(0)
            for x in pts:
                chi=1
                for j in A: chi*=x[j]
                s+=f(x)*chi
            co[A]=s/len(pts)
    return co
enc=lambda t: -1 if t else 1
AND=lambda x: enc(x[0]==-1 and x[1]==-1)
XOR=lambda x: enc((x[0]==-1)!=(x[1]==-1))
OR=lambda x: enc(x[0]==-1 or x[1]==-1)
MAJ=lambda x: enc(sum(1 for t in x if t==-1)>=2)
for name,f,m in [('AND',AND,2),('OR',OR,2),('XOR',XOR,2),('MAJ3',MAJ,3)]:
    co=fourier(f,m); print(name,{k:str(v) for k,v in co.items() if v!=0}, 'parseval',sum(v*v for v in co.values()))
# S rule: a and (b or p), vars (a,b,p)
SR=lambda x: enc(x[0]==-1 and (x[1]==-1 or x[2]==-1))
co=fourier(SR,3); print('a&(b|p)',{k:str(v) for k,v in co.items() if v!=0}, sum(v*v for v in co.values()))
# check MAJ3 expansion = 1/2(x1+x2+x3) - 1/2 x1x2x3 ? signs
