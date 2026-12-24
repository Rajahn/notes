# check the dual rule: which side needs an alpha split. exact enumeration, 2 clauses x 3 facts, 2 readings each, TPR .9 FPR .1
import itertools, math, random
random.seed(3)
a,b=.9,.1
def lrT(net): return (a/b)**net      # evidence against "false"
def lrF(net): return (a/b)**(-net)   # evidence against "true"
def sample(t,n=3): return sum(1 if random.random()<(a if t else b) else -1 for _ in range(n))
N=200000
def run(state,alpha=.05):
    J=len(state); fm=fn=fn_nosplit=0
    for _ in range(N):
        nets=[[sample(t) for t in c] for c in state]
        M=any(min(lrT(x) for x in c)>=J/alpha for c in nets)             # split over clauses
        NN=all(max(lrF(x)/len(c) for x in c)>=1/alpha for c in nets)     # split over facts inside clause
        N0=all(max(lrF(x) for x in c)>=1/alpha for c in nets)
        fm+=M; fn+=NN; fn_nosplit+=N0
    return fm/N,fn/N,fn_nosplit/N
print("near-miss both clauses (one false each): P(M),P(N split),P(N no split)=",run([[0,1,1],[1,0,1]]))
print("clause 1 satisfied, clause 2 all false:  P(M),P(N split),P(N no split)=",run([[1,1,1],[0,0,0]]))
# bound with worst-case fact count
for m in (3,10,30):
    p=.01+0  # P(net=-2 with 2 readings | true)
    print(m,"facts, all true, 2 readings, no split: P(some fact falsely refuted)=%.3f"%(1-(1-p)**m))
