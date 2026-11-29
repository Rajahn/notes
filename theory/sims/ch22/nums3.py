from math import *
w=[0.8,0.2]; r=[0.02,0.9]
m=sum(a*b for a,b in zip(w,r)); e2=sum(a*b*b for a,b in zip(w,r)); v=e2-m*m
print('mean',m,'bias',m-0.16,'var',v,'mse70',(m-0.16)**2+v/70,'label mse70',0.1344/70,'eta mse', 0.0484/70)
print('n 1 rule',log(1/0.01)/(2*0.02**2),'5 rules',log(5/0.01)/(2*0.02**2))
kc=6650*0.6; kr=350*0.2; kb=3000*0.05; print(kc,kr,kb,kc+kr+kb,(kc+kr)/(kc+kr+kb),kr/(kc+kr))
# check prop 22.1(3) inequality numerically random
import random
for _ in range(100000):
    K=random.randint(2,4); x=[random.random() for _ in range(K)]; s=sum(x); p=[t/s for t in x]
    mx=max(p); A=sum(t*t for t in p)
    assert (1-A)/2 <= 1-mx+1e-12 and 1-mx <= 1-A+1e-12
print('ok ineq')
# teacher binary with flip q
q=0.045; print('A',(1-q)**2+q*q,'1-A',1-((1-q)**2+q*q))
print('1-Ahat',34/400, 34/800)
# triangle on audit with route B? student B vs gold not needed
# ln of decision lists? Occam for rule A: not needed
print('CP lower 190/200 95% one-sided computed earlier 0.9167')
print('ref acc student', 1-41/300, 'teacher',1-36/300)
