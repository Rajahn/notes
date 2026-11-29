from dsep import *
from fractions import Fraction as F
G={'X':set(),'M':{'X'},'R':{'M'},'P':set(),'C':{'R','P'}}
for q in [({'X'},{'P'},set()),({'X'},{'P'},{'C'}),({'X'},{'P'},{'C','R'}),({'M'},{'C'},{'R'}),({'X'},{'C'},set()),({'R'},{'P'},{'C'}),({'X'},{'R'},{'C'})]:
    print(q, dsep(G,*q))
# ex 33.4
cells={(1,1):(270,54),(1,0):(30,12),(0,1):(70,7),(0,0):(630,63)}
N=sum(n for n,c in cells.values())
for t in (1,0):
    n=sum(cells[(b,t)][0] for b in (0,1)); c=sum(cells[(b,t)][1] for b in (0,1)); print('T',t,n,c,c/n)
Pb={b:F(sum(cells[(b,t)][0] for t in (0,1)),N) for b in (0,1)}
print(Pb)
for t in (1,0):
    print('adj',t,float(sum(Pb[b]*F(cells[(b,t)][1],cells[(b,t)][0]) for b in (0,1))))
# triangle equivalence class
T3={'T':set(),'M':{'T'},'Y':{'T','M'}}
print('triangle class',len(equiv_class(T3)))
# ex 33.6 general formula check
pR,pP=F(1,5),F(1,10)
print(pR/(1-(1-pR)*(1-pP)))
