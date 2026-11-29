from base import *
from fractions import Fraction as F
from functools import lru_cache
lam=F(2,5)
hours={1:5,2:12,3:30,4:20,5:40,6:46,7:60,8:75}
vals=sorted(hours.values())
th=[(vals[i]+vals[i+1])/2 for i in range(len(vals)-1)]
print('thresholds',th)
preds={}
for t in th: preds[f'h<={t}']=lambda i,t=t: int(hours[i]<=t)
preds['b']=lambda i: data[i][1]; preds['p']=lambda i: data[i][2]
def solve(predset,D):
    @lru_cache(None)
    def v(s,d):
        best=(leafcost(s)[0]+lam,leafcost(s)[1])
        if d==0: return best
        for f in predset:
            s1=frozenset(i for i in s if preds[f](i)); s0=s-s1
            if s0 and s1:
                a=v(s1,d-1); b_=v(s0,d-1)
                if a[0]+b_[0]<best[0]: best=(a[0]+b_[0],f'{f}?({a[1]}|{b_[1]})')
        return best
    return v(frozenset(range(1,9)),D)
allp=list(preds)
for D in [1,2,3]:
    print(D,'all',solve(tuple(allp),D))
    print(D,'h<=53,b,p',solve(('h<=53.0','b','p'),D))
