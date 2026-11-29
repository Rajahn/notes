from shap import *
from itertools import combinations
for vn,v in [('int',v_int),('obs',v_obs)]:
    print(vn,[( ''.join(names[i] for i in T) or '0', str(v(wu,x,list(T)))) for r in range(4) for T in combinations(N,r)])
# f' over players {b,q}: E[Y|b,q]
from world import J as JJ
def fprime(b,q):
    num=sum(w*eta[(k[0],k[1])] for k,w in JJ.items() if k[0]==b and k[2]==q); den=sum(w for k,w in JJ.items() if k[0]==b and k[2]==q); return num/den
Pq=F(1,5)
def vint2(T):
    s=0
    for bb in [0,1]:
        for qq in [0,1]:
            if 'b' in T and bb!=0: continue
            if 'q' in T and qq!=1: continue
            pr=1
            if 'b' not in T: pr*= Pb if bb else 1-Pb
            if 'q' not in T: pr*= Pq if qq else 1-Pq
            s+=pr*fprime(bb,qq)
    return s
vb=vint2(['b'])-vint2([]); vq=vint2(['q'])-vint2([])
phib=(vb+ (vint2(['b','q'])-vint2(['q'])))/2; phiq=(vq+(vint2(['b','q'])-vint2(['b'])))/2
print("f'(0,1)",float(fprime(0,1)),"E",float(vint2([])),'phi_b',float(phib),'phi_q',float(phiq))
# exercise: shorter transit T: b prob 0.2
print('T only P(S)',1-0.8*0.9, 'unit success', 0.2/0.4)
