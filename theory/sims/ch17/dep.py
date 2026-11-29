import json, math, random
from collections import Counter
D=json.load(open('B.json')); n=1000
cases=[]
for p,c,s in D:
    cases += [(1,tuple(p))]*s + [(-1,tuple(p))]*(c-s)
rng=random.Random(6)
D4=Counter(); S4=Counter()
for y,p in cases:
    if rng.random()<0.9: l6=p[2]
    else:
        l6 = (y if rng.random()<0.85 else -y) if rng.random()<0.8 else 0
    q=p+(l6,); D4[q]+=1
    if y==1: S4[q]+=1
D4l=[[list(k),D4[k],S4[k]] for k in D4]
exec(open('emfun.py').read())
for data,mm,name in [(D,3,'3LF'),(D4l,4,'4LF dep'),([[p+[p[2]],c,s] for p,c,s in D],4,'perfect copy')]:
    pi,al,be,h=em(data,mm)
    corr=0; br=0; ll=0
    for p,c,s in data:
        q=post(p,pi,al); corr+= s if q>0.5 else c-s
        br += s*(1-q)**2 + (c-s)*q**2
        qq=min(1-1e-12,max(1e-12,q)); ll += -(s*math.log(qq)+(c-s)*math.log(1-qq))
    print(name, round(pi,3),[round(a,3) for a in al],[round(b,3) for b in be],"acc",corr,"brier",round(br/n,4),"logloss",round(ll/n,4))
# agreement l5 l6
agree=sum(D4[k] for k in D4 if k[2]==k[3]); print("l5=l6",agree)
# MV brier
br=0
for p,c,s in D:
    sm=sum(p); q=1.0 if sm>0 else 0.0 if sm<0 else 0.5
    br+= s*(1-q)**2+(c-s)*q**2
print("MV brier",br/n)
# double counting posterior example: pattern l2=0,l4=-1,l5=+1 (and l6=+1)
pi=0.4
def lo(p,al): 
    return math.log(pi/(1-pi))+sum(math.log(a/(1-a))*v for v,a in zip(p,al))
x=lo([0,-1,1],[0.92,0.72,0.85]); y=lo([0,-1,1,1],[0.92,0.72,0.85,0.85])
print(x, 1/(1+math.exp(-x)), y, 1/(1+math.exp(-y)))
print(math.log(0.4/0.6), math.log(.92/.08), math.log(.72/.28), math.log(.85/.15))
