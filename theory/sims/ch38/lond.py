from math import pi
ps=[0.0004,0.30,0.004,0.0008,0.45,0.02,0.06,0.003,0.70,0.03,0.002,0.15]
a=0.05
g=lambda t: 6/(pi**2*t**2)
D=0;Ds=0;naive=0
for t,p in enumerate(ps,1):
    at=a*g(t)*(D+1); spend=a*g(t)
    r=p<=at; D+=r; Ds+= p<=spend; naive+=p<=a
    print(t,p,'gamma=%.4f'%g(t),'alpha_t=%.5f'%at,'spend=%.5f'%spend,int(r),D)
print('LOND',D,'spending',Ds,'naive',naive, 'sum gamma 12', sum(g(t) for t in range(1,13)))
