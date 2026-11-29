"""QuickXplain + HS-DAG for model M1/M2."""
from model import *
import sys
calls=[0]
def make_checker(C, **kw):
    Cset=set(C)
    def ok_consistent(okset):
        calls[0]+=1
        return consistent(Cset-set(okset), **kw)
    return ok_consistent
def quickxplain(B, C, isc):
    """minimal X subset of C with B∪X inconsistent (B,C lists). Returns None if B∪C consistent."""
    if isc(B+C): return None
    if not C: return []
    return qxp(B, True, C, isc)
def qxp(B, delta_nonempty, C, isc):
    if delta_nonempty and not isc(B): return []
    if len(C)==1: return list(C)
    k=len(C)//2
    C1,C2=C[:k],C[k:]
    D2=qxp(B+C1, True, C2, isc)
    D1=qxp(B+D2, len(D2)>0, C1, isc)
    return D1+D2
def hsdag(C, isc):
    """Greiner et al. HS-DAG with minimal conflicts from QuickXplain (no pruning needed)."""
    conflicts=[]; diags=[]
    level=[frozenset()]
    seen=set([frozenset()])
    while level:
        nxt=[]
        for H in level:
            if any(d<=H for d in diags): continue   # closed
            lab=None
            for cf in conflicts:
                if not (cf & H): lab=cf;break
            if lab is None:
                okset=[c for c in C if c not in H]
                x=quickxplain([], okset, isc)
                if x is None:
                    diags.append(H); continue
                lab=frozenset(x); conflicts.append(lab)
            for c in sorted(lab,key=str):
                H2=H|{c}
                if H2 not in seen:
                    seen.add(H2); nxt.append(H2)
        level=nxt
    return conflicts, diags
if __name__=='__main__':
    withF = len(sys.argv)>1 and sys.argv[1]=='F'
    C=comps(withF)
    isc=make_checker(C)
    cf,ds=hsdag(C,isc)
    print('minimal conflicts',len(cf)); print(show(cf))
    print('minimal diagnoses',len(ds)); print(show(ds))
    print('consistency checks',calls[0])
