from model import *
C=comps(False)
ds=mindiag(C,5)
print(len(ds)); 
for k in range(6): print(k,show([d for d in ds if len(d)==k]))
