import sys; sys.argv=['x']
exec(open('vsa.py').read().split("ex1=(")[0])
ex=("4417小时","4417")
e=dag(*ex); print("4417 consistent", count_paths(e,4), {k:len(v) for k,v in e.items()})
P=all_programs(e,4)
P2=[p for p in P if run(p,"36小时")=="36"] if False else None
from math import comb
def passk(n,c,k): return 1.0 if n-c<k else 1-comb(n-c,k)/comb(n,k)
import numpy as np
for k in (1,5,10):
    print("n20 c3 k",k,passk(20,3,k),"naive",1-(1-3/20)**k, "prod", 1-np.prod([1-k/i for i in range(20-3+1,21)]))
