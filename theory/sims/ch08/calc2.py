import numpy as np, itertools
def wu(x):
    a,b,p=x
    if a==0: return 'O'
    return 'S' if (b or p) else 'B'
f=lambda x: 1.0 if wu(x)=='S' else 0.0
Z=list(itertools.product([0,1],repeat=3))
def lime(x,sig):
    W=[];A=[];y=[]
    for z in Z:
        d=sum(zi!=xi for zi,xi in zip(z,x))
        W.append(np.exp(-d**2/sig**2)); A.append([1,*z]); y.append(f(z))
    W=np.diag(W);A=np.array(A,float);y=np.array(y)
    coef=np.linalg.solve(A.T@W@A,A.T@W@y)
    return coef
for x in [(1,0,1),(1,1,0)]:
  for s in [0.5,0.75,1,2,100]:
    print(x,s,np.round(lime(x,s),3))
# "fidelity" of local linear model at x: prediction
