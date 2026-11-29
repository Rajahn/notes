import itertools, math
from scipy.stats import beta, binom
exec(open('curve2.py').read().split("rng =")[0])
def cp(k,n,a=0.05):
    lo = 0 if k==0 else beta.ppf(a/2,k,n-k+1)
    hi = 1 if k==n else beta.ppf(1-a/2,k+1,n-k)
    return lo,hi
print('CP 1933/2000',cp(1933,2000))
print('hoeff k=1',math.sqrt(math.log(2/0.05)/(2*2000)), 'k=14', math.sqrt(math.log(2*14/0.05)/(2*2000)), 'k=100',math.sqrt(math.log(2*100/0.05)/(2*2000)))
print('one-sided hoeff k=1',math.sqrt(math.log(1/0.05)/(2*2000)))
# group of 200
print('CP 100/200',cp(100,200),'CP 190/200',cp(190,200), 'hoeff n=200', math.sqrt(math.log(40)/400))
# rare region
print('0.99^300',0.99**300, 'P(<=2)', binom.cdf(2,300,0.01), 'expected',3)
# TV
print('TV', sum(abs(P[x]-P2[x]) for x in cells)/2)
# collision ceiling: student sees subset of facts
def ceiling(idx, D=P):
    g={}
    for x in cells:
        key=tuple(x[i] for i in idx)
        g.setdefault(key,{}); g[key][T[x]]=g[key].get(T[x],0)+D[x]
    return sum(max(v.values()) for v in g.values())
print('ceiling ab', ceiling([0,1]), 'abp', ceiling([0,1,3]), 'abpq',ceiling([0,1,3,2]), 'abpqu', ceiling([0,1,3,2,4]), 'all but r', ceiling([0,1,2,3,4]),'all',ceiling(range(6)))
# k=4 tree
g4 = lambda x: 'O' if not x[0] else ('S' if x[1] or x[3] else 'B')
dis = [x for x in cells if g4(x)!=T[x]]
print('k4 disagreements:'); 
for x in dis: print(x, T[x], g4(x), P[x])
print('dis mass', sum(P[x] for x in dis), 'in r=1', sum(P[x] for x in dis if x[5]==1), 'in r=0', sum(P[x] for x in dis if x[5]==0))
# how often r changes teacher decision
flip = sum(P[x] for x in cells if x[5]==0 and T[x]!=T[x[:5]+(1,)])
print('Pr teacher changes when r toggled (mass of r=0 cells *2 )', flip*2)
# per class fidelity k=4: Pr(g=f|f=S), Pr(g=f|g=S)
for k in 'SBO':
    a1=sum(P[x] for x in cells if T[x]==k); a2=sum(P[x] for x in cells if T[x]==k and g4(x)==k)
    b1=sum(P[x] for x in cells if g4(x)==k)
    print(k,'teacher mass',a1,'recall-fid',a2/a1,'precision-fid',a2/b1)
# cost weighted disagreement E[c(f,g)] with c(S,B)=3
c=lambda y,l: 0 if y==l else (3 if (y,l)==('S','B') else 1)
print('cost-weighted E c(f,g)', sum(P[x]*c(T[x],g4(x)) for x in cells))
cbar=lambda u,v: max(abs(c(y,u)-c(y,v)) for y in 'SBO')
print('cbar', {(u,v):cbar(u,v) for u in 'SBO' for v in 'SBO'})
print('E cbar', sum(P[x]*cbar(T[x],g4(x)) for x in cells))
def risk(g): return sum(P[x]*sum(pk*c(k,g(x)) for k,pk in truth(x).items()) for x in cells)
print('cost risk teacher', risk(lambda x:T[x]), 'k4', risk(g4))
print('0-1 ref err teacher', 1-refacc(lambda x:T[x]), 'k4', 1-refacc(g4))
# exact identity R(s)=R(t)+Pr(s!=t,t=Y)-Pr(s!=t,s=Y)
a=sum(P[x]*truth(x).get(T[x],0) for x in cells if g4(x)!=T[x]); b=sum(P[x]*truth(x).get(g4(x),0) for x in cells if g4(x)!=T[x])
print('Pr(dis, t right)',a,'Pr(dis, s right)',b, 'check', (1-refacc(lambda x:T[x]))+a-b, 1-refacc(g4))
