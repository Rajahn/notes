from fractions import Fraction as F
from math import factorial, log, sqrt, exp
from itertools import combinations
y='SSBBBS'
col={'b':'111000','p':'000001','r':'101000','s':'011000','a':'111111'}
def ml(cs):
    g={}
    for i in range(6):
        key=tuple(col[c][i] for c in cs)
        g.setdefault(key,[0,0])[y[i]=='S']+=1
    v=F(1)
    for k0,k1 in g.values(): v*=F(factorial(k0)*factorial(k1),factorial(k0+k1+1))
    return v
for cs in [(),('b',),('p',),('r',),('s',),('b','p'),('b','r'),('b','s'),('p','r'),('p','s'),('r','s'),('b','r','s'),('b','p','r','s'),('p','r','s')]:
    print(cs, ml(cs), float(ml(cs)))
prior={'b':F(4,10),'p':F(2,10),'r':F(1,10),'s':F(1,10),'z':F(2,10)}  # z = other
pairs=list(combinations(['b','p','r','s'],2))
tot=sum(prior[a]*prior[b]*ml((a,b)) for a,b in pairs)
for a,b in pairs:
    w=prior[a]*prior[b]*ml((a,b)); print('post',a,b,float(w/tot))
