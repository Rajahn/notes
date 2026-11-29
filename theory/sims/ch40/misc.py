import math, numpy as np
K=5; d=0.05
g=np.array([0.1,0.1,0.15,0.2,0.3])
tb=16/g**2*np.log(1024*K/(d*g**4)); print("thm bound t_i",tb.round(0),"sum",tb.sum().round(0))
print("ex4 per arm", 2*math.log(2*K/d)/0.05**2)
H=np.sum(g**-2); H2=max((i+1)*g[i]**-2 for i in range(5)); print("H",H,"H2",H2,[(i+1)*g[i]**-2 for i in range(5)],"sum1/i",sum(1/i for i in range(1,6)))
# SPRT lines
u=math.log(0.9/0.8); v=math.log(0.1/0.2); A=19
sl=-v/(u-v); ic=math.log(A)/(u-v); print("slope",sl,"intercept",ic, "min n accept H1", math.ceil(ic/(1-sl)) , ic/(1-sl))
for n in [25,26]: print(n, n*u - math.log(A))
# certification threshold
d0=0.01; d1=0.004; a=math.log((1-d1)/(1-d0)); b=math.log(d0/d1)
print("a",a,"b",b,"ln20",math.log(20),"n0",math.log(20)/a)
for n in [500,1000,2000,3000]: print(n,(n*a-math.log(20))/(a+b))
def kl(p,q): return p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
print("ex8", 1/kl(0.9,0.8)+1/kl(0.8,0.9), (1/kl(0.9,0.8)+1/kl(0.8,0.9))*kl(0.01,0.99), kl(0.01,0.99), math.log(1/0.024))
# SH bound T for 0.05 with 8 arms H2=800
print("SH T for bound 0.05:", 8*800*3*math.log(3*3/0.05))
# Hoeffding uniform n with c(u)
print("c(1000)",math.sqrt(math.log(4*K*1e6/d)/2000), "ln(4K u^2/d) at u=2000",math.log(4*K*4e6/d), "ln(1/d)",math.log(1/d))
# composite slope
print("E_d M one step at d=0.012:",0.012*d1/d0+(1-0.012)*(1-d1)/(1-d0))
# fixed n peeking ratio ... normal mixture radius formula check at n=1000 rho=30.44
rho=30.443; n=1000; print(math.sqrt((n/4+rho)*math.log((n/4+rho)/(rho*0.05**2)))/n)
