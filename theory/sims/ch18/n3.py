from math import comb, exp, sqrt
def tail(m,e):  # P(Bin(m,e) > m/2)
    return sum(comb(m,k)*e**k*(1-e)**(m-k) for k in range(m+1) if k> m/2)
print("== position bias")
beta,s=0.2,0.3
o1=(1-beta)*s+beta; o2=(1-beta)*s; print(o1,o2,(o1+o2)/2, (1-beta)*s+beta/2)
# recover s by affine inverse
avg=(o1+o2)/2; print("recovered", (avg-beta/2)/(1-beta))
# 3 options cyclic
print("== shared component")
rho,eps=0.06,0.10
single=rho+(1-rho)*eps; print("single",single)
for m in [1,3,5,9,15,101]:
    print(m, round(rho+(1-rho)*tail(m,eps),5), "hoeff bound tail", round(exp(-2*m*(0.5-eps)**2),4), "exact tail", round(tail(m,eps),5))
both=rho+(1-rho)*eps**2; print("both wrong",both,"indep",single**2)
corr=(both-single**2)/(single*(1-single)); print("err corr",corr)
for m in [3,5]:
    print("indep m",m, tail(m,single))
print("== diverse ensemble")
rho0=0.02; e2=(single-rho0)/(1-rho0); print("eps'",e2)
print("diverse 3 majority", rho0+(1-rho0)*tail(3,e2))
print("same reader 3 samples", rho+(1-rho)*tail(3,eps))
both2=rho0+(1-rho0)*e2**2; print("diverse both wrong", both2, "corr",(both2-single**2)/(single*(1-single)))
