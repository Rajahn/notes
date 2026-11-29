"""Model M1/M2 for the 10-case example: a readings reliable (timestamp).
M1: components R_ib, R_ip (cases 1..10), leaves LO, LS, LB of rule 甲. Fact set assumed adequate.
M2: M1 + F_v per cell (fact-set adequacy at cell v).
Consistency check: exists true facts z_i and policy g*: cells->Y.
"""
import itertools
Y=['S','B','O']
CELLS=list(itertools.product([0,1],repeat=3))
cases=[((1,1,0),'S'),((1,1,0),'S'),((1,1,0),'B'),((1,0,0),'B'),((1,0,0),'B'),
       ((1,0,1),'S'),((0,1,0),'O'),((0,0,0),'O'),((1,0,0),'S'),((1,0,1),'S')]
truth=[(1,1,0),(1,1,0),(1,1,0),(1,0,0),(1,0,0),(1,0,1),(0,1,0),(0,0,0),(1,1,0),(1,0,1)]
def leaf(v):
    a,b,p=v
    if a==0: return 'LO'
    if b==1: return 'LS'
    return 'LB'
LAB={'LO':'O','LS':'S','LB':'B'}
N=len(cases)
def comps(withF):
    c=[('R',i,j) for i in range(N) for j in (1,2)]+[('L',l) for l in ('LO','LS','LB')]
    if withF: c+= [('F',v) for v in CELLS]
    return c
def nm(c):
    if c[0]=='R': return 'R%d%s'%(c[1]+1,'abp'[c[2]])
    if c[0]=='L': return c[1]
    return 'F'+''.join(map(str,c[1]))
def consistent(ab, obs=None, cases=cases, strongF=False):
    """ab: set of abnormal comps. obs: dict (i,j)->verified true value."""
    ab=set(ab); obs=obs or {}
    fixed={};free=[]
    for v in CELLS:
        if ('L',leaf(v)) in ab: free.append(v)
        else: fixed[v]=LAB[leaf(v)]
    allowed=[]
    for i,(rd,y) in enumerate(cases):
        opts=[[rd[0]]]
        for j in (1,2):
            if (i,j) in obs:
                if ('R',i,j) not in ab and obs[(i,j)]!=rd[j]: return False
                opts.append([obs[(i,j)]])
            elif ('R',i,j) in ab: opts.append([0,1])
            else: opts.append([rd[j]])
        allowed.append(list(itertools.product(*opts)))
    for assign in itertools.product(Y,repeat=len(free)):
        g=dict(fixed); g.update(zip(free,assign))
        if not strongF:
            if all(any((('F',z) in ab) or g[z]==y for z in allowed[i]) for i,(rd,y) in enumerate(cases)):
                return True
        else:
            # strong model for F_v: AB(F_v) -> cell v contains a collision (two cases with different y);
            # need joint choice of z's: brute force over z choices
            choices=[allowed[i] for i in range(len(cases))]
            for zs in itertools.product(*choices):
                ok=True
                for i,(rd,y) in enumerate(cases):
                    z=zs[i]
                    if ('F',z) not in ab and g[z]!=y: ok=False;break
                if not ok: continue
                for v in CELLS:
                    if ('F',v) in ab:
                        ys={cases[i][1] for i in range(len(cases)) if zs[i]==v}
                        if len(ys)<2: ok=False;break
                if ok: return True
    return False
def mindiag(compl, maxsize, **kw):
    found=[]
    for k in range(maxsize+1):
        for D in itertools.combinations(compl,k):
            Ds=frozenset(D)
            if any(f<=Ds for f in found): continue
            if consistent(Ds,**kw): found.append(Ds)
    return found
def show(ds):
    return ['{'+','.join(sorted(map(nm,d)))+'}' for d in sorted(ds,key=lambda s:(len(s),sorted(map(nm,s))))]
