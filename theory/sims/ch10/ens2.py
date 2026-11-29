import sys, lib; lib.MINSPLIT[0]=int(sys.argv[2]); N=int(sys.argv[1])
import exp
from exp import *
from ens import single_min, single_1se
import statistics
res={'T0':[],'min':[],'1se':[]}
for seed in range(100):
    o=exp.run(seed,n=N); 
    res['T0'].append(o['true'][0]); res['min'].append(single_min(o)); res['1se'].append(single_1se(o))
for k,v in res.items(): print(N,sys.argv[2],k, round(statistics.mean(v),4), round(statistics.pstdev(v),4))
