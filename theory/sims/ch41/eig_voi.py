import numpy as np, itertools
Y=['S','B','O']
def c(y,yh):
    if y==yh: return 0
    if y=='S' and yh=='B': return 3
    return 1
def H(p):
    p=np.array([x for x in p if x>0]); return -(p*np.log2(p)).sum()
def dist(alpha,beta):
    # returns dict over (a,b) -> prob, conclusion
    d={}
    for a in (0,1):
        for b in (0,1):
            pa=alpha if a else 1-alpha; pb=beta if b else 1-beta
            y='O' if a==0 else ('S' if b else 'B')
            d[(a,b)]=(pa*pb,y)
    return d
def bayes(py):
    return min(sum(py[y]*c(y,yh) for y in Y) for yh in Y)
def py_of(d,cond=lambda k:True):
    tot=sum(p for k,(p,y) in d.items() if cond(k))
    py={y:0 for y in Y}
    for k,(p,y) in d.items():
        if cond(k): py[y]+=p/tot
    return py,tot
def analyze(alpha,beta):
    d=dist(alpha,beta)
    py,_=py_of(d); r0=bayes(py); h0=H(py.values())
    res={}
    for j,name in [(0,'a'),(1,'b')]:
        r=0;h=0
        for v in (0,1):
            pyv,t=py_of(d,lambda k:k[j]==v)
            r+=t*bayes(pyv); h+=t*H(pyv.values())
        res[name]=(r0-r,h0-h)
    return r0,h0,res
for alpha,beta in [(0.5,0.2),(0.6,0.2),(0.5,0.15),(0.55,0.2),(0.5,0.3),(0.6,0.15)]:
    r0,h0,res=analyze(alpha,beta)
    print(alpha,beta,'r0',round(r0,4),'H',round(h0,4),{k:(round(v[0],4),round(v[1],4)) for k,v in res.items()})
