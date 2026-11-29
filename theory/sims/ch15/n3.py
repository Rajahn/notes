from fractions import Fraction as F
cases=[(1,1,'S'),(1,1,'S'),(1,1,'B'),(1,0,'B'),(1,0,'B'),(1,0,'S'),(0,1,'O'),(0,0,'O')]
def c01(y,l): return 0 if y==l else 1
def cm(y,l):
    if y==l: return 0
    if (y,l)==('S','B'): return 3
    return 1
def L(cs,c):
    g={}
    for a,b,y in cs: g.setdefault((a,b),[]).append(y)
    return F(sum(min(sum(c(y,l) for y in ys) for l in 'SBO') for ys in g.values()),len(cs))
print('true',L(cases,c01),L(cases,cm))
for i in [3,5,2]:
    cs=list(cases); a,b,y=cs[i]; cs[i]=(a,1-b,y)
    print('misread case',i+1,L(cs,c01),L(cs,cm))
