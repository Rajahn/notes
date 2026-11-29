from math import comb
def err(m,p):
    q=1-p
    s=0
    for k in range(m+1):
        pr=comb(m,k)*p**k*q**(m-k)
        if 2*k<m: s+=pr
        elif 2*k==m: s+=pr/2
    return s
p=0.8
for rho in [0,0.3,0.5]:
    print(rho,[round(rho*(1-p)+(1-rho)*err(m,p),4) for m in [1,3,5,9,15,101]], 'floor',rho*(1-p))
for rho in [0.3,0.5]:
    print('meff',rho,[round(m/(1+(m-1)*rho),2) for m in [1,3,5,9,15]], 1/rho)
# posterior when all 5 agree
pi=.5
for rho in [0,0.3,0.5]:
    for m in [3,5]:
        num=rho*p+(1-rho)*p**m; den=rho*(1-p)+(1-rho)*(1-p)**m
        print('post all agree',rho,m,round(num/(num+den),4))
# heterogeneous: text p=.8 sampled 3 times rho=.5 vs text+image(.8)+other model(.75) independent
def mv3(ps):
    from itertools import product
    a=0
    for v in product([1,0],repeat=3):
        pr=1
        for pp,x in zip(ps,v): pr*=pp if x else 1-pp
        if sum(v)>=2:a+=pr
    return 1-a
print('3 indep hetero .8,.8,.75 err',round(mv3((.8,.8,.75)),4), ' .8 .85 .75', round(mv3((.8,.85,.75)),4))
