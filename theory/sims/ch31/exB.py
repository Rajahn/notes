from diag import *
import time
cases = [((1,1,0),'S'),((1,1,0),'S'),((1,1,0),'B'),((1,0,0),'B'),((1,0,0),'B'),
         ((1,0,1),'S'),((0,1,0),'O'),((0,0,0),'O'),((1,0,0),'S'),((1,0,1),'S')]
truth = [(1,1,0),(1,1,0),(1,1,0),(1,0,0),(1,0,0),(1,0,1),(0,1,0),(0,0,0),(1,1,0),(1,0,1)]
fails = [i+1 for i,(r,y) in enumerate(cases) if LABEL_JIA[leaf_jia(r)]!=y]
print('failing under 甲:', fails)
for singleF in [True, False]:
    s = System(cases, leaf_jia, LABEL_JIA, single_F=singleF)
    t=time.time()
    ds = s.minimal_diagnoses(maxsize=4)
    print('singleF',singleF,'n=',len(ds),'time',round(time.time()-t,1))
    for k in range(5):
        print(k, show([d for d in ds if len(d)==k]))
