import random
from fin import *
from collections import Counter
for mode in ['hard','soft']:
    res=[]
    for seed in range(20):
        rng=random.Random(seed); d=sample(2000,rng)
        thb,_=em(d,[], {'霉':.45,'软':.7,'好':.1}, R, narrow, onlyv, False, iters=30, mode=mode)
        res.append(round(acc(thb,narrow,2),3))
    print(mode,Counter(res))
