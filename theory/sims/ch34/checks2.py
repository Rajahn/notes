from fractions import Fraction as F
from world_scm import prob, ALL_U, prior, solve
# 等敏感度 0.6 两组，独立耦合
pb=F(1,2); s=F(6,10); sp=F(95,100)
post=pb*(1-s)/(pb*(1-s)+(1-pb)*sp)
print('equal sens: post', float(post), 'indep CF', float(post*s+(1-post)*(1-sp)))
# 孪生网络独立性检验：C_{P=0} 与 P
for pv in [0,1]:
    print('P(C_{P=0}=1 | P=%d)'%pv, float(prob(lambda v,f,u: v['C']==1, do={'P':0}, given=lambda f,u: f['P']==pv)))
for bv in [0,1]:
    print('P(C_{B=0}=1 | B=%d)'%bv, float(prob(lambda v,f,u: v['C']==1, do={'B':0}, given=lambda f,u: f['B']==bv)))
    for pv in [0,1]:
        print('   given P=%d:'%pv, float(prob(lambda v,f,u: v['C']==1, do={'B':0}, given=lambda f,u: f['B']==bv and f['P']==pv)))
# B_{P=0} 与 B 相关
for bv in [0,1]:
    print('P(B_{P=0}=1 | B=%d)'%bv, float(prob(lambda v,f,u: v['B']==1, do={'P':0}, given=lambda f,u: f['B']==bv)))
# U2 与 U5 在 C=1 条件下相关？
g=lambda f,u: f['C']==1
pu2=prob(lambda v,f,u:u['U2']==1,given=g); pu5=prob(lambda v,f,u:u['U5']==1,given=g)
pj=prob(lambda v,f,u:u['U2']==1 and u['U5']==1,given=g)
print('given C=1: P(U2)',float(pu2),'P(U5)',float(pu5),'joint',float(pj),'prod',float(pu2*pu5))
g2=lambda f,u: f['P']==1 and f['B']==1 and f['C']==1
a=prob(lambda v,f,u:u['U2']==1 and u['U3']==1,given=g2); b=prob(lambda v,f,u:u['U5']==1,given=g2)
j=prob(lambda v,f,u:u['U2']==1 and u['U3']==1 and u['U5']==1,given=g2)
print('ev P=B=C=1: P(U2U3)',float(a),'P(U5)',float(b),'joint',float(j),'prod',float(a*b))
