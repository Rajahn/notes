from math import log2
from fractions import Fraction as F
cases = {1:(1,1,0,'S'),2:(1,1,0,'S'),3:(1,1,0,'B'),4:(1,0,0,'B'),5:(1,0,0,'B'),6:(1,0,1,'S'),7:(0,1,0,'O'),8:(0,0,0,'O')}
K='SBO'
C={('S','S'):0,('S','B'):3,('S','O'):1,('B','S'):1,('B','B'):0,('B','O'):1,('O','S'):1,('O','B'):1,('O','O'):0}
def dist(s):
    n=len(s); return [sum(1 for i in s if cases[i][3]==k)/n for k in K]
def ent(s): return -sum(p*log2(p) for p in dist(s) if p>0)
def gini(s): return 1-sum(p*p for p in dist(s))
def mis(s): return 1-max(dist(s))
def costimp(s): # min avg cost
    return min(sum(C[(cases[i][3],l)] for i in s) for l in K)/len(s)
def split(s,j):
    g={}
    for i in s: g.setdefault(cases[i][j],[]).append(i)
    return list(g.values())
def dec(f,s,j):
    return f(s)-sum(len(c)/len(s)*f(c) for c in split(s,j))
root=list(range(1,9)); A1=[1,2,3,4,5,6]
for name,f in [('ent',ent),('gini',gini),('mis',mis),('cost',costimp)]:
    print(name,'root',round(f(root),4),'A1',round(f(A1),4))
    for j,nm in [(0,'a'),(1,'b'),(2,'p')]:
        print('   ',nm,'root dec',round(dec(f,root,j),4),'A1 dec', round(dec(f,A1,j),4) if nm!='a' else '-')
# fractions for gini
from fractions import Fraction
def gf(s):
    n=len(s); return 1-sum(Fraction(sum(1 for i in s if cases[i][3]==k),n)**2 for k in K)
def decf(f,s,j): return f(s)-sum(Fraction(len(c),len(s))*f(c) for c in split(s,j))
print('gini fr root',gf(root),[decf(gf,root,j) for j in range(3)],'A1',gf(A1),[decf(gf,A1,j) for j in (1,2)])
# gain ratio
def H(ws):
    n=sum(ws); return -sum(w/n*log2(w/n) for w in ws if w>0)
for j,nm in [(0,'a'),(1,'b'),(2,'p')]:
    si=H([len(c) for c in split(root,j)]); ig=dec(ent,root,j)
    print(nm,'IG',round(ig,4),'SI',round(si,4),'GR',round(ig/si,4))
ig_id=ent(root); print('id IG',round(ig_id,4),'SI',3,'GR',round(ig_id/3,4))
print('avg gain', (dec(ent,root,0)+dec(ent,root,1)+dec(ent,root,2)+ig_id)/4)
print('avg gain without id', (dec(ent,root,0)+dec(ent,root,1)+dec(ent,root,2))/3)
# A1 node gain ratio
for j,nm in [(1,'b'),(2,'p')]:
    si=H([len(c) for c in split(A1,j)]); ig=dec(ent,A1,j); print('A1',nm,round(ig,4),round(si,4),round(ig/si,4))
