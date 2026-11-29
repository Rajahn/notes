from fractions import Fraction as F
from itertools import combinations
import math
cases=[(1,1),(1,1),(1,1),(1,0),(1,0),(1,0),(0,1),(0,0)]
f=lambda x: int(x[0] and x[1])
def v(x,T):
    return F(sum(f(tuple(x[i] if i in T else z[i] for i in range(2))) for z in cases),8)
x=(1,1)
print([str(v(x,set(T))) for T in [(),(0,),(1,),(0,1)]])
pa=F(1,2)*((v(x,{0})-v(x,set()))+(v(x,{0,1})-v(x,{1})))
pb=F(1,2)*((v(x,{1})-v(x,set()))+(v(x,{0,1})-v(x,{0})))
print(pa,pb,pa+pb)
# ex 8.5
Pb=0.5; PS={1:0.85,0:0.15}; Pl={1:0.8,0:0.2}
Rg=sum(Pb*(PS[b]*(3 if b==0 else 0)+(1-PS[b])*(1 if b==1 else 0)) for b in [0,1])
Rf=0;Rf01=0;dS=0;dB=0
for b in [0,1]:
    for l in [0,1]:
        pl=Pl[b] if l==1 else 1-Pl[b]
        pr=Pb*pl
        pred='S' if l else 'B'
        Rf+=pr*(PS[b]*(3 if pred=='B' else 0)+(1-PS[b])*(1 if pred=='S' else 0))
        Rf01+=pr*(PS[b]*(pred=='B')+(1-PS[b])*(pred=='S'))
        if b!=l: dS+=pr*PS[b]; dB+=pr*(1-PS[b])
Rg01=0.15
print('Rg',Rg,'Rf',Rf,'diff',Rf-Rg,'Rf01',Rf01,'dS',dS,'dB',dB,'refined',3*dS+dB)
# strategic
for g in [0,0.3]:
    print(g,0.05+0.5*(0.1+0.9*g))
print((0.15-0.1)/0.9,(0.25-0.1)/0.9, 0.5*0.3+0.5*0.05)
print('fairness group fid',1-0.05/0.1)
