import sys, lib
lib.MINSPLIT[0]=int(sys.argv[3])
from exp import *
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    o=run(seed)
    k=min(range(len(o['cv'])),key=lambda k:o['cv'][k])
    print(seed,'leaves',o['nleaves'],'cv',[round(c,3) for c in o['cv']],'true',[round(t,3) for t in o['true']],'pick',k,'nrows',len(table(o['data'])))
