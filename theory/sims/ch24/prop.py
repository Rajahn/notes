import itertools
def structs(L,M):
    # A: path p0..pL, start p0, end pL ; B: p0..pM start p0 ; q0..qM end qM
    A=dict(nodes=[f'p{i}' for i in range(L+1)], link={(f'p{i}',f'p{i+1}') for i in range(L)}, start={'p0'}, end={f'p{L}'})
    Bn=[f'p{i}' for i in range(M+1)]+[f'q{i}' for i in range(M+1)]
    B=dict(nodes=Bn, link={(f'p{i}',f'p{i+1}') for i in range(M)}|{(f'q{i}',f'q{i+1}') for i in range(M)}, start={'p0'}, end={f'q{M}'})
    return A,B
def masks(S,k,atoms):
    ms=set()
    for asg in itertools.product(S['nodes'],repeat=k):
        m=0
        for idx,(p,args) in enumerate(atoms):
            if p=='link': ok=(asg[args[0]],asg[args[1]]) in S['link']
            else: ok=asg[args[0]] in S[p]
            if ok: m|=1<<idx
        ms.add(m)
    return ms
def check(k,L,M):
    atoms=[('link',(i,j)) for i in range(k) for j in range(k)]+[('start',(i,)) for i in range(k)]+[('end',(i,)) for i in range(k)]
    A,B=structs(L,M)
    mA=masks(A,k,atoms); mB=masks(B,k,atoms)
    # maximal masks only
    def maxi(ms): return [m for m in ms if not any((m|o)==o and o!=m for o in ms)]
    mA=maxi(mA); mB=maxi(mB)
    diff=0; ex=None
    for q in range(1<<len(atoms)):
        a=any(q&m==q for m in mA); b=any(q&m==q for m in mB)
        if a!=b:
            diff+=1
            if ex is None: ex=[atoms[i] for i in range(len(atoms)) if q>>i&1]
    return diff,ex
for k,L,M in [(3,4,3),(3,3,3),(3,4,2),(2,3,2),(3,2,3)]:
    print(k,L,M,check(k,L,M))
print('---')
for k,L,M in [(3,3,2),(3,3,1),(2,2,1),(2,1,1),(2,2,0)]:
    print(k,L,M,check(k,L,M)[0])
