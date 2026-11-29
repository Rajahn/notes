import sys, lib
lib.MINSPLIT[0]=int(sys.argv[2])
from exp import *
seed=int(sys.argv[1]); o=run(seed); data=o['data']
rows=table(data)
for k in sorted(rows,reverse=True): print(k,rows[k])
print(len(rows),'rows')
print('FULL GROWN'); print(show(o['T'],data))
for (a,t),m,cv,se,tr,trn,nl in zip(o['seq'],o['mids'],o['cv'],o['se'],o['true'],o['train'],o['nleaves']):
    print(f'alpha={a:.4f} mid={m:.4f} leaves={nl} train={trn:.4f} cv={cv:.4f} se={se:.4f} true={tr:.4f}')
    print(show(t,data))
