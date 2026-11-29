import itertools
y = ['S','S','B','B','B','S','O','O']
pairs=[(i,j) for i in range(8) for j in range(i+1,8) if y[i]!=y[j]]
base={'a':[1,1,1,1,1,1,0,0],'b':[1,1,1,0,0,0,1,0],'p':[0,0,0,0,0,1,0,0],'g':[1,None,1,0,None,0,1,None]}
def P(v): return frozenset((i,j) for (i,j) in pairs if v[i] is not None and v[j] is not None and v[i]!=v[j])
res=[]
for r456 in itertools.product([0,1],repeat=3):
  for r78 in itertools.product([0,1],repeat=2):
    r=[1,0,1,*r456,*r78]
    for s48 in itertools.product([0,1],repeat=5):
      s=[0,1,1,*s48]
      F=dict(base); F['r']=r; F['s']=s
      PP={t:P(v) for t,v in F.items()}
      G=[];cov=set();trace=[]
      ok=True
      while True:
        gains={t:len(PP[t]-cov) for t in F if t not in G}
        mx=max(gains.values())
        if mx==0: break
        arg=[t for t in gains if gains[t]==mx]
        trace.append((tuple(arg),mx))
        G.append(arg[0]); cov|=PP[arg[0]]
      if [t[0] for t in trace[:3]]==[('a',),('b',),('p',)]:
        res.append((r,s,trace,{t:len(PP[t]) for t in F}))
for x in res: print(x)
print(len(res))
