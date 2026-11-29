import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from irep2 import *
import itertools
res=[]
for ps in itertools.combinations(ids,6):
    r=full(ps,'S',pool)
    good=[x for x in r if x[0]!='STOP' and x[0]!=x[1]]
    if good: res.append((ps,r))
print(len(res))
for ps,r in res[:15]: print(ps,r)
print('----')
Spos=[i for i in ids if D[i-1][4]=='S']
for ps,r in res:
    nS=sum(1 for i in ps if i in Spos)
    if nS==3 and len(r)>=2:
        print(ps,r)
