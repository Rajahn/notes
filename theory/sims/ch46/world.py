# 46.3 节的模拟世界：精确枚举
import itertools, math
from collections import defaultdict
LABELS=['S','B','O']
def c01(y,yh): return 0.0 if y==yh else 1.0
CM={('S','B'):3.0}
def cmat(y,yh): return 0.0 if y==yh else CM.get((y,yh),1.0)

def py_given(a,b,p,u):
    if a==0: return {'O':0.98,'B':0.02,'S':0.0}
    if b==1:
        s=0.95 if u==1 else 0.40
    else:
        s=0.80 if p==1 else 0.08
    return {'S':s,'B':1-s,'O':0.0}

def world(pp=0.1, pa=0.85, pb=0.4, pu=0.5, eb=0.05, ep=0.03, xi=0.01):
    """返回联合分布: key=(a,b,p,u, bv,pv, bv2) -> prob, 以及 y 条件分布"""
    J={}
    for a,b,p,u,bv,pv,x in itertools.product([0,1],repeat=7):
        pr=(pa if a else 1-pa)*(pb if b else 1-pb)*(pp if p else 1-pp)*(pu if u else 1-pu)
        pr*= (eb if bv!=b else 1-eb)*(ep if pv!=p else 1-ep)*(xi if x else 1-xi)
        bv2=bv^x
        key=(a,b,p,u,bv,pv,bv2)
        J[key]=J.get(key,0)+pr
    return J

def risk(J, rule, view, cost=c01):
    # view: function(key)->facts tuple; rule: facts->label
    r=0
    for k,pr in J.items():
        a,b,p,u=k[:4]
        py=py_given(a,b,p,u)
        yh=rule(view(k))
        r+=pr*sum(py[y]*cost(y,yh) for y in LABELS)
    return r

def bayes(J, view, cost=c01):
    cell=defaultdict(lambda: defaultdict(float))
    for k,pr in J.items():
        a,b,p,u=k[:4]; py=py_given(a,b,p,u); z=view(k)
        for y in LABELS: cell[z][y]+=pr*py[y]
    tot=0; g={}
    for z,d in cell.items():
        best=min(LABELS,key=lambda l: sum(d[y]*cost(y,l) for y in LABELS))
        g[z]=best; tot+=sum(d[y]*cost(y,best) for y in LABELS)
    return tot,g

raw=lambda k:(k[0],k[1],k[2],k[3])
star=lambda k:(k[0],k[1],k[2])     # 理想事实 a,b,p
vv=lambda k:(k[0],k[4],k[5])       # 读取器 v
vv2=lambda k:(k[0],k[6],k[5])      # 读取器 v'
def jia(z):
    a,b,p=z
    if a==0: return 'O'
    return 'S' if b==1 else 'B'
def full(z):
    a,b,p=z
    if a==0: return 'O'
    return 'S' if (b==1 or p==1) else 'B'

if __name__=='__main__':
    J=world()
    Rstar,_=bayes(J,raw); Rphi,gphi=bayes(J,star)
    print('R*',Rstar,'R*_phi*',Rphi, 'rep',Rphi-Rstar)
    print('g* on phi*',gphi)
    Rv,gv=bayes(J,vv); print('R*_phi_v',Rv,'read term',Rv-Rphi, gv)
    # rho for g°
    rho=sum(pr for k,pr in J.items() if full(star(k))!=full(vv(k)))
    rho_all=sum(pr for k,pr in J.items() if star(k)!=vv(k))
    print('rho_g',rho,'rho_all',rho_all)
    print('R(jia∘v)',risk(J,jia,vv),'R(full∘v)',risk(J,full,vv),'R(full∘phi*)',risk(J,full,star))
    print('opt term (true, jia vs best on v):',risk(J,jia,vv)-Rv)
    d=sum(pr for k,pr in J.items() if jia(vv(k))!=jia(vv2(k)))
    print('drift d',d,'drift term',risk(J,jia,vv2)-risk(J,jia,vv))
    J2=world(pp=0.3)
    sh=risk(J2,jia,vv2)-risk(J,jia,vv2)
    # TV of (phi_v', Y) joint
    def joint(J):
        D=defaultdict(float)
        for k,pr in J.items():
            py=py_given(*k[:4])
            for y in LABELS: D[(vv2(k),y)]+=pr*py[y]
        return D
    D1,D2=joint(J),joint(J2)
    tv=0.5*sum(abs(D1[z]-D2[z]) for z in set(D1)|set(D2))
    print('shift term',sh,'TV joint',tv)
    tot=risk(J2,jia,vv2)
    print('deployed risk',tot,'excess',tot-Rstar)
    # after fix: rule full
    sh2=risk(J2,full,vv2)-risk(J,full,vv2)
    print('full rule: R_D v',risk(J,full,vv),'drift',risk(J,full,vv2)-risk(J,full,vv),'shift',sh2,'deployed',risk(J2,full,vv2))
    dfull=sum(pr for k,pr in J.items() if full(vv(k))!=full(vv2(k))); print('d full',dfull)
    # cost matrix versions
    print('cost matrix: R*',bayes(J,raw,cmat)[0],'R*phi',bayes(J,star,cmat)[0])
