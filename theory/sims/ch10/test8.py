from lib import *
raw=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
data=[({'a':a,'b':b,'p':p,'q':0,'r':0},y) for a,b,p,y in raw]
T=grow(data,list(range(8)),preds='abp')
print(show(T,data))
for a,t in ccp(T,8): print(a, len(leaves(t)), Rsub(t)/8)
