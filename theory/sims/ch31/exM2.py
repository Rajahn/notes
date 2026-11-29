from model import *
import hs
C=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]+[('F',v) for v in CELLS]
allobs={(i,1):truth[i][1] for i in range(N)}
for label,obs,strong in [('M2 weak, all b verified',allobs,False),('M2 strong F, all b verified',allobs,True),
                         ('M2 strong F, nothing verified',{},True),
                         ('M2 weak, b of 3 and 9 verified',{(2,1):1,(8,1):1},False)]:
    isc=lambda okset,obs=obs,strong=strong: consistent(set(C)-set(okset),obs=obs,strongF=strong)
    if strong:
        # strong model: supersets not necessarily consistent -> brute force minimal by size
        found=[]
        import itertools
        for k in range(0,6):
            for D in itertools.combinations(C,k):
                if consistent(set(D),obs=obs,strongF=True): found.append(frozenset(D))
            if len(found)>0 and k>=4: break
        mins=[d for d in found if not any(e<d for e in found)]
        print(label,'consistent sets up to size',k,':',len(found),'minimal:',show(mins))
    else:
        cf,ds=hs.hsdag(C,isc)
        print(label,'diagnoses',show(ds))
        print('   conflicts',show(cf))
