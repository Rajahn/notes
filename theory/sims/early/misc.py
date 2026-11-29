import math
f=lambda w: ((w-1)**2*2+w**2)/3
df=lambda w: 2*w-4/3
w=0.0
for t in range(7):
    print(t,round(w,4),round(f(w),4),round(df(w),4))
    w=w-0.25*df(w)
print('min',f(2/3))
# nonconvex
import numpy as np
g=lambda w:(w*w-1)**2+0.3*w
xs=np.linspace(-2,2,400001); ys=g(xs)
# local minima
idx=[i for i in range(1,len(xs)-1) if ys[i]<ys[i-1] and ys[i]<ys[i+1]]
for i in idx: print('locmin',xs[i],ys[i])
# GD on g from w=1.5 and -1.5
for w0 in [1.5,-1.5]:
    w=w0
    for t in range(200): w-=0.05*(4*w*(w*w-1)+0.3)
    print(w0,'->',w,g(w))
# random search
for N in [100,300,459,460]: print(N,1-0.99**N)
print(math.log(0.01)/math.log(0.99))
# Jensen example
print('jensen')
# growth
f0=1
for k in range(1,11): f0=1+2*k*f0
print('nomemo calls m=10',f0, 3**10)
print(2**64, 64**3, 2**64/1e9/3600/24/365.25, 64**3/1e9)
