# FlashFill-like DSL: Concat(atom_1..atom_k), atom = Const(s) | Sub(P1,P2); P = Pos(k) (k>=0 from left) | Pos(-k) (k>=1 from right)
import itertools
def positions(s, i):
    L=len(s); out=[('L',i)]
    if i<L or True:
        if L-i>=1: out.append(('R',L-i))
    return out  # expressions evaluating to i
def evalpos(P,s):
    t,k=P; L=len(s)
    v = k if t=='L' else L-k
    return v if 0<=v<=L else None
def atoms_for(inp, piece):
    """atoms producing piece on inp"""
    res=[('C',piece)]
    L=len(inp)
    for i in range(L+1):
        j=i+len(piece)
        if j<=L and inp[i:j]==piece:
            for P1 in positions(inp,i):
                for P2 in positions(inp,j):
                    res.append(('S',P1,P2))
    return res
def eval_atom(a,s):
    if a[0]=='C': return a[1]
    i=evalpos(a[1],s); j=evalpos(a[2],s)
    if i is None or j is None or i>j: return None
    return s[i:j]
def dag(inp,out):
    L=len(out)
    return {(i,j):atoms_for(inp,out[i:j]) for i in range(L) for j in range(i+1,L+1)}
def count_paths(edges,L):
    cnt=[0]*(L+1); cnt[0]=1
    for j in range(1,L+1):
        cnt[j]=sum(cnt[i]*len(edges[(i,j)]) for i in range(j))
    return cnt[L]
def all_programs(edges,L):
    progs=[]
    def rec(i,acc):
        if i==L: progs.append(tuple(acc)); return
        for j in range(i+1,L+1):
            for a in edges[(i,j)]: rec(j,acc+[a])
    rec(0,[]); return progs
ex1=("36小时","36"); ex2=("120小时","120"); test=("8小时","8")
e1=dag(*ex1)
print("edges",len(e1),"atoms total",sum(len(v) for v in e1.values()))
for k,v in e1.items(): print(k,len(v),v)
P1=all_programs(e1,len(ex1[1])); print("consistent with ex1:",len(P1), count_paths(e1,2))
def run(p,s):
    out=''
    for a in p:
        r=eval_atom(a,s)
        if r is None: return None
        out+=r
    return out
P12=[p for p in P1 if run(p,ex2[0])==ex2[1]]
print("consistent with both:",len(P12))
for p in P12: print(p, "->", run(p,test[0]), run(p,"4417小时"))
# general: output length L -> segmentations 2^(L-1), edges L(L+1)/2
for L in (2,3,10,20):
    print(L, 2**(L-1), L*(L+1)//2)
