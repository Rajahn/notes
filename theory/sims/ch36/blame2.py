from blame import resp, wu, comps, pR,pL,pF
# observation: reading (0,0,0) -> O, recorded S, a verified =1 (Ra faulty for sure). unknown truth of b,p, leaves, F
# candidate worlds: other faults besides Ra
def mk(truth_b,truth_p,extra):
    def err(rep):
        a=1 if 'Ra' in rep else 0
        b=truth_b if 'Rb' in rep else 0
        p=truth_p if 'Rp' in rep else 0
        if a==0: out='O'  # LO assumed fine
        else:
            cell=(b,p); out=wu(1,b,p)
            if cell==(0,0) and 'LB' in extra and 'LB' in rep: out='S'
            if cell==(0,0) and 'F' in extra and 'F' in rep: out='S'
        return out!='S'
    return err
worlds={('Ra','Rb'):mk(1,0,[]),('Ra','Rp'):mk(0,1,[]),('Ra','Rb','Rp'):mk(1,1,[]),('Ra','LB'):mk(0,0,['LB']),('Ra','F'):mk(0,0,['F'])}
def prior(D):
    r=1
    for c,pc in comps.items():
        if c=='Ra': continue
        r*= pc if c in D else 1-pc
    return r
P={D:prior(D) for D in worlds}; Z=sum(P.values())
R={}
for D,e in worlds.items():
    assert e(set()), D
    cs,rr=resp(list(D),e); R[D]=rr; print(D,'post %.4f'%(P[D]/Z),'causes',cs,rr)
for c in ['Ra','Rb','Rp','LB','F']:
    marg=sum(P[D]/Z for D in worlds if c in D); bl=sum(P[D]/Z*R[D].get(c,0) for D in worlds)
    print(c,'P(faulty)=%.4f blame=%.4f'%(marg,bl))
