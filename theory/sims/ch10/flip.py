import lib; lib.MINSPLIT[0]=1
from lib import *
def mk(tab):
    d=[]
    for (b,q,p),(s,bb) in tab.items():
        d+= [({'a':1,'b':b,'q':q,'p':p,'r':0},'S')]*s + [({'a':1,'b':b,'q':q,'p':p,'r':0},'B')]*bb
    return d
def gains(data):
    idx=range(len(data)); ys=[data[i][1] for i in idx]; out={}
    for j in 'bqp':
        L=[data[i][1] for i in idx if data[i][0][j]==0]; R=[data[i][1] for i in idx if data[i][0][j]==1]
        if L and R: out[j]=round(H(ys)-(len(L)*H(L)+len(R)*H(R))/len(ys),4)
    return out
tab={(1,1,0):(5,1),(1,0,0):(3,0),(0,1,0):(2,2),(0,0,0):(1,6),(0,0,1):(2,0),(1,0,1):(0,0)}
tab={k:v for k,v in tab.items() if sum(v)}
d=mk(tab); print(len(d),gains(d)); T=grow(d,list(range(len(d))),preds='bqp',maxdepth=2); print(show(T,d))
tab2=dict(tab); tab2[(0,1,0)]=(3,1)  # one case label changed B->S
d2=mk(tab2); print(gains(d2)); T2=grow(d2,list(range(len(d2))),preds='bqp',maxdepth=2); print(show(T2,d2))
import itertools
diff=0
for b,q,p in itertools.product([0,1],repeat=3):
    x={'a':1,'b':b,'q':q,'p':p,'r':0}
    print((b,q,p),predict(T,x),predict(T2,x))
