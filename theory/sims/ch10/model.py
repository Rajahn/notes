import itertools, random
from lib import *
PA=0.8; PB=0.4; PQ={1:0.85,0:0.1}; PP=0.15; PR=0.5
def etaS(x):
    if x['a']==0: return None
    if x['b']==1: return 0.85
    if x['p']==1: return 0.8
    return 0.1
def px(x):
    pr=(PA if x['a'] else 1-PA)*(PB if x['b'] else 1-PB)
    pr*=PQ[x['b']] if x['q'] else 1-PQ[x['b']]
    pr*=(PP if x['p'] else 1-PP)*(PR if x['r'] else 1-PR)
    return pr
def eta(x):
    if x['a']==0: return {'S':0,'B':0,'O':1}
    s=etaS(x); return {'S':s,'B':1-s,'O':0}
ALLX=[dict(zip(PRED,v)) for v in itertools.product([0,1],repeat=5)]
def risk(f):
    return sum(px(x)*sum(eta(x)[k]*C[(k,f(x))] for k in K) for x in ALLX)
def sample(n,rng):
    out=[]
    for _ in range(n):
        x={'a':int(rng.random()<PA),'b':int(rng.random()<PB)}
        x['q']=int(rng.random()<PQ[x['b']]); x['p']=int(rng.random()<PP); x['r']=int(rng.random()<PR)
        e=eta(x); u=rng.random(); acc=0
        for k in K:
            acc+=e[k]
            if u<acc: y=k; break
        out.append((x,y))
    return out
bayes=lambda x: min(K,key=lambda l: sum(eta(x)[k]*C[(k,l)] for k in K))
if __name__=='__main__':
    print('Bayes risk',risk(bayes))
    print('rule yi',risk(lambda x:'O' if x['a']==0 else 'S'))
    print('const S',risk(lambda x:'S'))
    print('rule jia',risk(lambda x:'O' if x['a']==0 else ('S' if x['b'] else 'B')))
