import math, itertools
# MNIST addition
p1={3:0.6,5:0.3,8:0.1}; p2={5:0.5,3:0.4,0:0.1}
P=sum(p1[i]*p2[j] for i in p1 for j in p2 if i+j==8); print('P(sum=8)',P, -math.log(P))
for i in p1:
    g=sum(p2[j] for j in p2 if i+j==8); print('d(-lnP)/dp1',i, -g/P)
for j in p2:
    g=sum(p1[i] for i in p1 if i+j==8); print('d(-lnP)/dp2',j, -g/P)
# all sums distribution
from collections import Counter
c=Counter()
for i in p1:
    for j in p2: c[i+j]+=p1[i]*p2[j]
print(sorted(c.items()))
# semantic loss exactly one
def eo(p):
    s=0
    for i in range(3):
        t=p[i]
        for j in range(3):
            if j!=i: t*=1-p[j]
        s+=t
    return s
p=[0.7,0.4,0.1]; W=eo(p); print('WMC',W,'SL',-math.log(W))
for k in range(3):
    a=list(p);a[k]=1;b=list(p);b[k]=0
    g=eo(a)-eo(b); print('dW/dp',k,round(g,4),'dSL/dp',round(-g/W,4))
print('uniform',eo([.5]*3),-math.log(eo([.5]*3)))
# compare with softmax? cross-entropy for literal
# t-norm gradients
x=[0.9,0.7]
print('min grad',[1 if v==min(x) else 0 for v in x],'prod',x[0]*x[1],'grad',[x[1],x[0]],'luk',max(0,sum(x)-1))
for n in [5,10]:
    v=[0.9]*n
    print(n,'min',min(v),'prod',0.9**n,'gradprod',0.9**(n-1),'luk',max(0,sum(v)-(n-1)))
# implication gradients batch
nb, b0,s0 = 90,0.1,0.15
nr, b1,s1 = 10,0.9,0.3
# Reichenbach 1-x+xy
MT = nb*(1-s0)+nr*(1-s1); MP = nb*b0+nr*b1
print('Reich MT(sum |d/dx|)',MT,'MP(sum d/dy)',MP)
# Lukasiewicz min(1,1-x+y): violated if x>y
print('Luk: violated rot cases',nr,'each dx=-1 dy=+1; nonrot b0<=s0',b0<=s0)
# Godel: 1 if x<=y else y
print('Goedel: violated',nr,'dy=1 dx=0')
# Frechet example
pb=0.7; pr=0.7; pbr=0.65
print('prod',pb*pr,'min',min(pb,pr),'luk',max(0,pb+pr-1),'true',pbr)
print('b and not b: prod',0.7*0.3,'min',0.3,'luk',max(0,0.7+0.3-1))
print('luk b and b',max(0,1.4-1))
# top-k
pa,pb_,pm,pp=0.9,0.7,0.5,0.4
full=pa*(1-(1-pb_)*(1-pm)*(1-pp)); top2=pa*(1-(1-pb_)*(1-pm)); top1=pa*pb_
print('full',full,'top2',top2,'top1',top1,'addmult',pa*pb_+pa*pm+pa*pp,'minmax',max(min(pa,pb_),min(pa,pm),min(pa,pp)))
# MLN
w=1.5; Z=3*math.exp(w)+1; print('MLN P(b=1,s=0)',1/Z,'P(s|b)',math.exp(w)/(math.exp(w)+1), 'P(b=1)',(math.exp(w)+1)/Z)
# PSL squared
print('psl p=2 s*', 0.7-1/(4))
# LTN pME
v=[0.9,0.9,0.2]; pexp=2; n=3
m=sum((1-t)**pexp for t in v)/n; A=1-m**(1/pexp); print('pME',A, [ (1-t)/(n*math.sqrt(m)) for t in v])
print('mean',sum(v)/3,'min',min(v))
# domain neural predicate
q=0.7; PS=q+(1-q)*0.4; print('PS',PS,'grad',-0.6/PS,'PB',(1-q)*0.6,'gradB',1/(1-q))
