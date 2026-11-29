import itertools, numpy as np
# ex5
pi,se,sp,e1,e0=0.2,0.9,0.95,0.9,0.1
p1=pi*se+(1-pi)*(1-sp); ppv=pi*se/p1; npv=(1-pi)*sp/(1-p1)
et1=ppv*e1+(1-ppv)*e0; et0=(1-npv)*e1+npv*e0
print('p1',p1,'ppv',ppv,'npv',npv,'et1',et1,'et0',et0,'diff',et1-et0,'factor',ppv+npv-1)
# ex6
r1,r0=0.2,0.1;D=0.7
a=(1-r0)*3/D; b=-r0*3/D; print(a,b,0.8*a+0.2*b,0.9*b+0.1*a)
# ex8 kripp
def kripp(data):
    o=np.zeros((2,2))
    for row in data:
        v=[x for x in row if x is not None]; m=len(v)
        if m<2: continue
        for i,j in itertools.permutations(range(m),2): o[v[i],v[j]]+=1/(m-1)
    nc=o.sum(1); n=nc.sum()
    return o,nc,n,1-(o[0,1]+o[1,0])/((2*nc[0]*nc[1])/(n-1))
print(kripp([[1,1,None],[0,0,0],[1,0,1],[0,None,0],[1,None,None]]))
# ex3
print((0.25-0.2)/0.6, 0.2+0.6*0.25)
# ex4
print(0.5/np.sqrt(0.5*0.45))
