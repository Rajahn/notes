import random
def formula(s,eps,rho,k0=1.0):
    num=s*k0*eps+(1-s)*eps*rho
    den=s*k0+(1-s)*((1-eps)*(1-rho)+eps*rho)
    return num/den, den
for s,eps,rho in [(0.3,0.15,0.1),(0,0.15,0.1),(0.3,0.15,0.0),(0.6,0.15,0.1),(0.3,0.3,0.1)]:
    r,d=formula(s,eps,rho); print(s,eps,rho,'err|kept=%.4f keep=%.4f'%(r,d))
# pivotal only
eps,rho=0.15,0.1
print('pivotal only %.4f'%(eps*rho/((1-eps)*(1-rho)+eps*rho)))
# simulation check
random.seed(1);N=10**6;kept=wrong=0;kp=wp=0
for _ in range(N):
    piv=random.random()>0.3
    err=random.random()<eps
    inc=random.random()<rho
    correct = True if not piv else (err==inc)
    if correct:
        kept+=1; wrong+=err
        if piv: kp+=1; wp+=err
print('sim',wrong/kept,kept/N,'piv',wp/kp)
