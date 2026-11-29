# 36.5 recourse SCM: actions C (ice pack), K (rigid outer box). in-time shipments.
# b := 1[U_b < 0.4 - 0.3C]; p := 1[U_p < 0.1 + 0.4*C*(1-K)]; rule wu: S iff b or p
from fractions import Fraction as F
def PS(C,K):
    pb=F(4,10)-F(3,10)*C; pp=F(1,10)+F(4,10)*C*(1-K)
    return pb,pp,1-(1-pb)*(1-pp)
for C in [0,1]:
    for K in [0,1]:
        pb,pp,ps=PS(C,K); print("C=%d K=%d P(b)=%s P(p)=%s P(S)=%s=%.3f"%(C,K,pb,pp,ps,float(ps)))
# unit: U_b=0.2, U_p=0.3
def unit(C,K,Ub=F(2,10),Up=F(3,10)):
    b=int(Ub<F(4,10)-F(3,10)*C); p=int(Up<F(1,10)+F(4,10)*C*(1-K)); return b,p,('S' if b or p else 'B')
for C in [0,1]:
    for K in [0,1]: print(C,K,unit(C,K))
# among units currently S with b=1,p=0 : fraction for which C alone gives B
# U_b<0.4, U_p>=0.1 . C alone: b=1 iff U_b<0.1 ; p=1 iff U_p<0.5
num=(F(4,10)-F(1,10))*(1-F(5,10)); den=F(4,10)*(1-F(1,10))
print("P(C alone flips | b=1,p=0) =",num/den, float(num/den))
num2=(F(4,10)-F(1,10))*(1-F(1,10)); print("P(C+K flips | b=1,p=0)=",num2/den,float(num2/den))
