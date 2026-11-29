import numpy as np
from scipy import integrate, stats
def ek(k):
    f=lambda z: z*k*stats.norm.pdf(z)*stats.norm.cdf(z)**(k-1)
    return integrate.quad(f,-12,12,limit=200)[0]
if __name__=='__main__':
    for k in [2,5,10,20,50,100,1000]:
        print(k, round(ek(k),3), round(np.sqrt(2*np.log(k)),3))
    # example: k=20 prompts, dev n=200, all true acc 0.80
    n=200;p=0.8;k=20
    s=np.sqrt(p*(1-p)/n); print('sigma',s, 'bias normal',s*ek(k),'bound',np.sqrt(np.log(k)/(2*n)))
    rng=np.random.default_rng(1)
    R=200000
    X=rng.binomial(n,p,size=(R,k))/n
    print('sim best mean',X.max(1).mean(), 'bias',X.max(1).mean()-p)
    # correlated: candidates share base decisions; each candidate re-draws correctness on fraction f of cases
    for f in [1.0,0.3,0.1]:
        base=rng.random((20000,n))<p
        acc=[]
        for j in range(k):
            mask=rng.random((20000,n))<f
            new=rng.random((20000,n))<p
            c=np.where(mask,new,base)
            acc.append(c.mean(1))
        A=np.array(acc).T
        rho=np.corrcoef(A[:,0],A[:,1])[0,1]
        print('f',f,'rho',round(rho,3),'bias sim',round(A.max(1).mean()-p,4),'formula',round(np.sqrt(1-rho)*s*ek(k),4) if rho<1 else 0)
