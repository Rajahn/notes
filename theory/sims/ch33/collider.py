from fractions import Fraction as F
from itertools import product
pR,pP=F(1,5),F(1,10)
J={}
for r,p in product((0,1),(0,1)):
    J[(r,p)]=(pR if r else 1-pR)*(pP if p else 1-pP)
C=lambda r,p: r|p
PC=sum(v for k,v in J.items() if C(*k))
print('P(C)',PC)
PRC=sum(v for k,v in J.items() if C(*k) and k[0])/PC
print('P(R|C)',PRC,float(PRC))
for p in (0,1):
    num=sum(v for k,v in J.items() if C(*k) and k[0] and k[1]==p)
    den=sum(v for k,v in J.items() if C(*k) and k[1]==p)
    print('P(R|C,P=%d)'%p,num/den)
PPC=sum(v for k,v in J.items() if C(*k) and k[1])/PC
print('P(P|C)',PPC,float(PPC))
# joint in C=1
for k,v in J.items():
    if C(*k): print('in C: R,P',k, v/PC, float(v/PC))
# correlation in reviewed
import math
EX=PRC;EY=PPC;EXY=J[(1,1)]/PC
cov=EXY-EX*EY; print('cov',float(cov),'corr',float(cov)/math.sqrt(float(EX*(1-EX)*EY*(1-EY))))
# selection depending on Y
pb=F(1,2); qS={1:F(85,100),0:F(15,100)}
for sel in [('onY',{1:F(6,10),0:F(2,10)}),]:
    name,s=sel
    for b in (1,0):
        num=qS[b]*s[1]; den=qS[b]*s[1]+(1-qS[b])*s[0]
        print(name,'P(S|b=%d,sel)'%b,num/den,float(num/den))
# selection on b only: unchanged trivially
