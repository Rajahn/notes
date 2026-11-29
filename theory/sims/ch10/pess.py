from math import comb, exp, log, sqrt
def cdf(E,N,p): return sum(comb(N,i)*p**i*(1-p)**(N-i) for i in range(E+1))
def U(E,N,CF=0.25):
    lo,hi=E/N,1.0
    for _ in range(200):
        m=(lo+hi)/2
        if cdf(E,N,m)>CF: lo=m
        else: hi=m
    return lo
for E,N in [(0,1),(0,2),(1,3),(0,3),(1,6),(2,6),(0,6),(3,6),(1,2)]:
    print(E,N,round(U(E,N),4),round(N*U(E,N),4))
Coeff=(0.84+(0.25-0.84)*(0.05/0.2))**2
def addc45(N,e,CF=0.25):
    if e<1e-6: return N*(1-exp(log(CF)/N))
    if e<0.9999:
        v0=N*(1-exp(log(CF)/N)); return v0+e*(addc45(N,1.0)-v0)
    if e+0.5>=N: return 0.67*(N-e)
    Pr=(e+0.5+Coeff/2+sqrt(Coeff*((e+0.5)*(1-(e+0.5)/N)+Coeff/4)))/(N+Coeff)
    return N*Pr-e
for E,N in [(0,1),(0,2),(1,3),(1,6),(2,6)]:
    print('c45',E,N,round(E+addc45(N,E),4))
