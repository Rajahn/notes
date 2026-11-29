from itertools import combinations
# generic: responsibility in a world = faulty set D and function err(repaired_set)->bool
def resp(D, err):
    out={}
    # actual causes (modified HP in layered model): minimal X subset D whose repair removes error
    causes=[]
    for r in range(1,len(D)+1):
        for X in combinations(D,r):
            if not err(set(X)) and not any(not err(set(Y)) for k in range(1,r) for Y in combinations(X,k)):
                causes.append(X)
    for c in D:
        others=[d for d in D if d!=c]; best=None
        for k in range(len(others)+1):
            for Wc in combinations(others,k):
                W=set(Wc)
                if err(W) and not err(W|{c}): best=k;break
            if best is not None: break
        out[c]=0 if best is None else 1/(best+1)
    return causes,out
wu=lambda a,b,p: 'O' if not a else ('S' if (b or p) else 'B')
jia=lambda a,b,p: 'O' if not a else ('S' if b else 'B')
# scenario i: z=(1,1,1) y=S, R_b faulty (read 0), rule jia (L faulty) ; repair L -> wu
def err_i(rep):
    a,b,p=1,(1 if 'R_b' in rep else 0),1
    g=wu if 'L' in rep else jia
    return g(a,b,p)!='S'
# scenario ii: z=(1,1,0), R_a,R_b faulty read 0, rule wu
def err_ii(rep):
    a=1 if 'R_a' in rep else 0; b=1 if 'R_b' in rep else 0
    return wu(a,b,0)!='S'
# scenario iii: z=(1,0,1), F faulty (p not read, rule jia on a,b), R_a faulty
def err_iii(rep):
    a=1 if 'R_a' in rep else 0
    if 'F' in rep: return wu(a,0,1)!='S'
    return jia(a,0,0)!='S'
for nm,D,e in [('i',['R_b','L'],err_i),('ii',['R_a','R_b'],err_ii),('iii',['F','R_a'],err_iii)]:
    print(nm,'error now',e(set()),resp(D,e))
# blame on ch31 31.1 single case: reading (1,0,0), recorded S, rule wu -> B
pR,pL,pF=0.1,0.05,0.05
comps={'Ra':pR,'Rb':pR,'Rp':pR,'LO':pL,'LS1':pL,'LS2':pL,'LB':pL,'F':pF}
def prior(D):
    r=1
    for c,pc in comps.items(): r*= pc if c in D else 1-pc
    return r
worlds={('Rb',):None,('Rp',):None,('LB',):None,('F',):None,('Ra','LO'):None}
# world Ra,LO: true a=0, policy at a=0 cell (0,0,0)=S. repair Ra -> reading(0,0,0) rule wu->O; repair LO-> rule at a=0 cell gives S but reading a=1 -> B
def err_RaLO(rep):
    a=0 if 'Ra' in rep else 1
    if a==0: out='S' if 'LO' in rep else 'O'
    else: out='B'
    return out!='S'
single=lambda c:(lambda rep: c not in rep)
P={D:prior(D) for D in worlds}; Z=sum(P.values())
post={D:P[D]/Z for D in worlds}
for D in worlds: print(D, 'prior %.3e post %.4f'%(P[D],post[D]))
R={}
for D in worlds:
    e=err_RaLO if D==('Ra','LO') else single(D[0])
    R[D]=resp(list(D),e)[1]
for c in comps:
    marg=sum(post[D] for D in worlds if c in D); bl=sum(post[D]*R[D].get(c,0) for D in worlds)
    if marg>0: print(c,'P(faulty|obs)=%.4f blame=%.4f'%(marg,bl))
print(R[('Ra','LO')])
