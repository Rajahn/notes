import numpy as np, itertools
# 2^2
cells={(-1,-1):.80,(1,-1):.82,(-1,1):.86,(1,1):.94}
A=np.array([k[0] for k in cells]);B=np.array([k[1] for k in cells]);y=np.array(list(cells.values()))
eff=lambda c: y[c>0].mean()-y[c<0].mean()
print('2^2 A',eff(A),'B',eff(B),'AB',eff(A*B),'mean',y.mean())
# 4-factor true model (effects = 2*beta)
E={'A':.05,'B':.09,'C':.02,'D':0.0,'AB':.03,'CD':.02}
b0=.855
def truey(x):
    d=dict(zip('ABCD',x))
    v=b0
    for k,e in E.items():
        v+=e/2*np.prod([d[ch] for ch in k])
    return v
full=list(itertools.product([-1,1],repeat=4))
yf=np.array([truey(x) for x in full]); X=np.array(full)
def col(X,word):
    return np.prod([X[:,'ABCD'.index(ch)] for ch in word],axis=0)
def effe(X,y,word):
    c=col(X,word); return y[c>0].mean()-y[c<0].mean()
words=['A','B','C','D','AB','AC','AD','BC','BD','CD']
print('full:',{w:round(effe(X,yf,w),4) for w in words})
# half fraction D=ABC
half=[x for x in full if x[3]==x[0]*x[1]*x[2]]
Xh=np.array(half); yh=np.array([truey(x) for x in half])
print('runs',len(half)); print(Xh)
print('half:',{w:round(effe(Xh,yh,w),4) for w in words})
# check alias: columns identical
for w in ['AB','CD','AC','BD','AD','BC','A','BCD']:
    print(w,col(Xh,w))
# OFAT k=3 comparison
for k in [3,4,5]:
    print(k,'ofat runs/ factorial runs ratio',(k+1)/2)
