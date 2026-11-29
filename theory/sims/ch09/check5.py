import itertools
exec(open('check1.py').read().split("def fk")[0])
fS=lambda x: int(x[0] and (x[1] or x[2]))
print('min leaves fS', min_tree_leaves(fS,3))
# min DNF terms for fS by brute force over sets of terms
lits=[]
m=3
terms=[]
for assign in itertools.product([None,0,1],repeat=m):
    terms.append(assign)
def sat(t,x): return all(v is None or x[j]==v for j,v in enumerate(t))
pts=list(itertools.product([0,1],repeat=m))
imp=[t for t in terms if all(fS(x) for x in pts if sat(t,x))]
best=None
for r in range(1,4):
    for combo in itertools.combinations(imp,r):
        if all(any(sat(t,x) for t in combo)==bool(fS(x)) for x in pts):
            best=(r,combo);break
    if best:break
print('min DNF',best)
# influences
def infl(f,m,i):
    c=0
    for x in itertools.product([0,1],repeat=m):
        if x[i]==0:
            y=list(x);y[i]=1
            c+= f(x)!=f(tuple(y))
    return c/2**(m-1)
maj=lambda x:int(sum(x)>=2)
print('maj infl',[infl(maj,3,i) for i in range(3)])
print('fS infl',[infl(fS,3,i) for i in range(3)])
# conditional diffs
# skewed XOR check
q=0.8
print('P(Y=1|u=0)',q,'P(Y=1|u=1)',1-q,'P(Y=1|v=1)', 0.5*1+0.5*0)
# Rivest k=2 on XOR cases
