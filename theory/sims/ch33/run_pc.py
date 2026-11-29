from dsep import *
# X cold chain -> M temp -> R rot -> C review <- P broken
G={'X':set(),'M':{'X'},'R':{'M'},'P':set(),'C':{'R','P'}}
nodes=['X','M','R','P','C']
adj,sep,arrows,log=pc(nodes, lambda a,b,S: dsep(G,{a},{b},S))
for l in log: print('removed',l)
print('adj',adj); print('arrows',arrows)
ec=equiv_class(G)
print('class size',len(ec))
for H in ec: print({k:sorted(v) for k,v in H.items()})
# Simpson graph checks
G1={'b':set(),'T':{'b'},'Y':{'T','b'}}
print('backdoor Y,T|b in G_underline T', dsep({'b':set(),'T':{'b'},'Y':{'b'}},{'T'},{'Y'},{'b'}))
# invariance: b->Y->u<-E
G2={'b':set(),'E':set(),'Y':{'b'},'u':{'Y','E'}}
print('Y indep E | b',dsep(G2,{'Y'},{'E'},{'b'}))
print('Y indep E | u',dsep(G2,{'Y'},{'E'},{'u'}))
print('Y indep E | b,u',dsep(G2,{'Y'},{'E'},{'b','u'}))
print('Y indep E | {}',dsep(G2,{'Y'},{'E'},set()))
# unfaithful PC: T->M->Y, T->Y but T indep Y marginally
G3={'T':set(),'M':{'T'},'Y':{'T','M'}}
def ind3(a,b,S):
    if {a,b}=={'T','Y'} and not S: return True
    return dsep(G3,{a},{b},S)
adj,sep,arrows,log=pc(['T','M','Y'],ind3)
print('unfaithful PC',log,adj,arrows)
