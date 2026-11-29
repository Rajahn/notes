from math import log, sqrt, ceil
from fractions import Fraction as F
print("ex4 bound k=50 n=100:", sqrt(log(50)/200))
print("ex4 n for bias<=0.02 k=50:", log(50)/(2*0.02**2))
print("ex5 n: Delta=0.03,k=10,delta=0.1:", 2*log(9/0.1)/0.03**2)
# ex6 regret-weighted objective
D0=F(2,5); D1=F(12,5)
# R1 = b|p : P(b=0,bh=1)=1/12, P(b=1,bh=0)=0
J1=F(1,12)*D0
# R2: P(b=1,bh=0)=0.075*5/6 ; P(b=0,bh=1)=0.075+0.425/6
J2=F(75,1000)*F(5,6)*D1+(F(75,1000)+F(425,1000)/6)*D0
print("J_meas R1",J1,float(J1),"R2",J2,float(J2))
# ex8
d=0.05;n=500
print("n' =", n*log(81*5000/d)/log(81/d))
print("margin check", sqrt(log(81*5000/d)/(2*n*log(81*5000/d)/log(81/d))))
