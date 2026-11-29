import data
from itertools import combinations
L=data.LITS
C=[()]+[c for k in (1,2,3) for c in combinations(L,k) if len({l[0] for l in c})==k]
data.CANDS=C
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import seq
seq.CANDS=C
import seq as s2
from seq import cn2, ent, evalist
import seq
seq.CANDS=C
lst,d,rem=cn2(lambda c: ent(c),thr=5.99)
print(lst,d,'errors',evalist(lst,d))
