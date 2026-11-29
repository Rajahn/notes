from data import *
from collections import Counter
n=len(D); print('n',n, Counter(y for *_,y in D))
for i,x in enumerate(D,1): print(i,x)
for cond,k in [(((1,1),(3,1)),'S'),(((2,1),),'S'),(((0,1),(1,1)),'S'),(((0,0),),'O')]:
    cov=[i for i,x in enumerate(D,1) if sat(x,cond)]
    cor=[i for i in cov if D[i-1][4]==k]
    print(cname(cond),k,'cover',cov,'support',len(cov)/n,'prec',len(cor),len(cov))
