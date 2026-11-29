import model
from model import *
import hs
def comps_b(withF):
    c=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]
    if withF: c+=[('F',v) for v in CELLS]
    return c
for withF in (False,True):
    C=comps_b(withF)
    hs.calls[0]=0
    isc=hs.make_checker(C)
    cf,ds=hs.hsdag(C,isc)
    print('withF',withF)
    print(' conflicts',len(cf),show(cf))
    print(' diagnoses',len(ds),show(ds))
    print(' checks',hs.calls[0])
