import numpy as np
from scipy.stats import fisher_exact
def bonf(p,a): m=len(p); return [x<=a/m for x in p]
def sidak(p,a): m=len(p); t=1-(1-a)**(1/m); return [x<=t for x in p],t
def holm(p,a):
    m=len(p); o=np.argsort(p); rej=[False]*m
    for j,i in enumerate(o):
        if p[i]<=a/(m-j): rej[i]=True
        else: break
    return rej
def hoch(p,a):
    m=len(p); o=np.argsort(p); k=0
    for j in range(m,0,-1):
        if p[o[j-1]]<=a/(m-j+1): k=j;break
    rej=[False]*m
    for j in range(k): rej[o[j]]=True
    return rej
def bh(p,a,by=False):
    m=len(p); o=np.argsort(p); c=sum(1/i for i in range(1,m+1)) if by else 1
    k=0
    for j in range(1,m+1):
        if p[o[j-1]]<=j*a/(m*c): k=j
    rej=[False]*m
    for j in range(k): rej[o[j]]=True
    return rej,k
