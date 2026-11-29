import math
from math import comb, log, sqrt
ln2=log(2); ln20=log(20)
print("ln20",ln20)
# naive enumeration totals up to size 9 (from enum.py output)
Cc=[3,3,21,57,327,1263,6753,30621,160779]; Rc=[3,0,0,27,27,189,999,3915,18657]
print("naive C<=9",sum(Cc),"R<=9",sum(Rc),"total",sum(Cc)+sum(Rc))
# code lengths
L9=5*2+4*3; L10=7*2+3*3; print("bits",L9,L10)
for n in (8,50,200):
    print("realizable occam n",n,(L9*ln2+ln20)/n,(L10*ln2+ln20)/n)
# agnostic thm 2.11 for comparison n=200
print("agnostic n=200",sqrt((L9*ln2+ln20)/400))
# n needed for realizable bound 0.05
print("n for 0.05",(L9*ln2+ln20)/0.05)
# pass@k
def passk(n,c,k):
    if n-c<k: return 1.0
    return 1-comb(n-c,k)/comb(n,k)
for (n,c) in [(200,10),(200,2)]:
    for k in (1,10,100):
        print("pass@k n",n,"c",c,"k",k, passk(n,c,k), "naive",1-(1-c/n)**k)
# bias of naive: true p, n samples, k
def Enaive(p,n,k):
    return sum(comb(n,c)*p**c*(1-p)**(n-c)*(1-(1-c/n)**k) for c in range(n+1))
def Eunb(p,n,k):
    return sum(comb(n,c)*p**c*(1-p)**(n-c)*passk(n,c,k) for c in range(n+1))
for p,n,k in [(0.05,20,10),(0.05,200,100),(0.02,20,10)]:
    print("p",p,"n",n,"k",k,"true",1-(1-p)**k,"E naive",Enaive(p,n,k),"E unb",Eunb(p,n,k))
# filtering guarantee: realizable over N fixed samples, m tests
for N in (100,1000):
    for m in (10,100,200):
        print("filter N",N,"m",m,(log(N)+ln20)/m)
print("m for 0.05 N=1000",(log(1000)+ln20)/0.05)
# posterior: q correct, beta = prob wrong passes all visible tests
for q,beta in [(0.02,0.1),(0.02,0.01),(0.2,0.1)]:
    print("q",q,"beta",beta,"P(wrong|pass)",(1-q)*beta/(q+(1-q)*beta))
# N samples: prob at least one correct
for q in (0.02,):
    for N in (10,100,1000):
        print("P(some correct) N",N,1-(1-q)**N)
# library learning compression
uses=6; sub=5
print("library saving", uses*sub - (sub + uses*1))
# halving bounds
print("log2 1936",math.log2(1936),"log2 121",math.log2(121))
# proposal prior bits for program 300 bits m tests
