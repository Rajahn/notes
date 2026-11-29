from model import *
import qx
C=[('R',i,1) for i in range(N)]+[('L',l) for l in ('LO','LS','LB')]
cnt=[0]
log=[]
def isc(okset):
    cnt[0]+=1
    r=consistent(set(C)-set(okset))
    log.append((sorted(map(nm,okset)),r))
    return r
X=qx.quickxplain(list(C),isc)
print('conflict',sorted(map(nm,X)),'checks',cnt[0])
for l in log: print(l)
# reversed order
cnt[0]=0; log.clear()
X=qx.quickxplain(list(reversed(C)),isc); print('reversed order conflict',sorted(map(nm,X)),'checks',cnt[0])
# deletion
cnt[0]=0
X=qx.deletion(list(C),isc); print('deletion',sorted(map(nm,X)),cnt[0])
