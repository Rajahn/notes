import numpy as np, math
from scipy import stats
L2=math.log(2)
def marg(b,k,n,d=0.05): return math.sqrt((b*L2+math.log(2*k/d))/(2*n))
print("nonadaptive k=100 n=1000",math.sqrt(math.log(2*100/0.05)/2000), math.log(4000))
print("1bit k=100 n=1000",marg(100,100,1000))
print("exact k=100 n=1000 b",100*math.log2(1001),marg(100*math.log2(1001),100,1000))
print("1bit k=1000 n=1000",marg(1000,1000,1000))
print("1bit k=100 n=10000",marg(100,100,10000), "nonad", math.sqrt(math.log(4000)/20000))
print("round 2 decimals: values 101, k=100, b",100*math.log2(101))
# Ladder
def ladder(n,k,eta,d=0.05):
    g=round(1/eta)+1; b=g*(1+math.log2(k+1)); e=marg(b,k,n,d); return g,b,e,eta+e
for n,k in [(10000,1000),(10000,10**6),(100000,1000),(100000,10**6)]:
    best=min((ladder(n,k,eta)[3],eta) for eta in [1/m for m in range(2,400)])
    print(n,k,"best",best, ladder(n,k,best[1]))
for eta in [0.02,0.05,0.1]:
    print("n=1e4 k=1e3 eta",eta,ladder(10000,1000,eta))
    print("n=1e5 k=1e3 eta",eta,ladder(100000,1000,eta))
print("(ln k/n)^(1/3)",(math.log(1000)/10000)**(1/3),(math.log(1000)/100000)**(1/3))
# selective
z=2.2;c=1.645
print("naive p",stats.norm.sf(z),"sel p",stats.norm.sf(z)/stats.norm.sf(c),"sf c",stats.norm.sf(c))
z=1.9
print("z=1.9 naive",stats.norm.sf(z),"sel",stats.norm.sf(z)/stats.norm.sf(c))
# critical value for selective test at 0.05: sf(z)=0.05*sf(c)
print("sel crit",stats.norm.isf(0.05*stats.norm.sf(c)))
# LLM system
print("LLM exact",marg(100*math.log2(1001),100,1000))
print("LLM adopt",20*math.log2(6),marg(20*math.log2(6),100,1000),marg(20*math.log2(6),100,5000))
print("LLM nonadaptive",math.sqrt(math.log(2*100/0.05)/2000))
print("batch 250",marg(5*math.log2(6),25,250))
print("sealed test n=1000",math.sqrt(math.log(2/0.05)/2000), "one-sided", math.sqrt(math.log(1/0.05)/2000))
print("e^0.1",math.exp(0.1), "laplace sd scale .01", math.sqrt(2)*0.01)
