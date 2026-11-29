import random, math, itertools
from collections import Counter, defaultdict
from world import *
from scipy.stats import beta
def cp_upper(k,n,alpha):
    return 1.0 if k==n else beta.ppf(1-alpha,k+1,n-k)

def sample_case(rng, J_items, cum):
    r=rng.random()
    lo,hi=0,len(cum)-1
    while lo<hi:
        mid=(lo+hi)//2
        if cum[mid]<r: lo=mid+1
        else: hi=mid
    k=J_items[lo][0]
    py=py_given(*k[:4]); r2=rng.random(); acc=0
    for y in LABELS:
        acc+=py[y]
        if r2<acc: return k,y
    return k,LABELS[-1]

def prep(J):
    items=list(J.items()); cum=[]; s=0
    for k,p in items: s+=p; cum.append(s)
    cum[-1]=1.0
    return items,cum

def emp_cells(data):
    cell=defaultdict(Counter)
    for z,y in data: cell[z][y]+=1
    return cell
def L(data):
    cell=emp_cells(data); return sum(sum(c.values())-max(c.values()) for c in cell.values())/len(data)
def erm(data):
    cell=emp_cells(data); return {z:c.most_common(1)[0][0] for z,c in cell.items()}
def emp_risk(data,rule): return sum(rule(z)!=y for z,y in data)/len(data)

def greedy_depth2(data):
    # 顶向下贪心，按训练错误下降选分裂，深度≤2
    def leaf(d):
        c=Counter(y for _,y in d); return c.most_common(1)[0][0] if c else 'B', (len(d)-max(c.values()) if c else 0)
    def best_split(d,used):
        base=leaf(d)[1]; best=None
        for j in range(3):
            if j in used: continue
            d0=[t for t in d if t[0][j]==0]; d1=[t for t in d if t[0][j]==1]
            e=leaf(d0)[1]+leaf(d1)[1]
            if best is None or e<best[0]: best=(e,j,d0,d1)
        return best
    e,j,d0,d1=best_split(data,set())
    tree={'j':j}
    for side,dd in ((0,d0),(1,d1)):
        bs=best_split(dd,{j})
        if bs and bs[0]<leaf(dd)[1]:
            _,j2,e0,e1=bs; tree[side]={'j':j2,0:leaf(e0)[0],1:leaf(e1)[0]}
        else: tree[side]=leaf(dd)[0]
    def rule(z):
        node=tree
        while isinstance(node,dict): node=node[z[node['j']]]
        return node
    return tree,rule

if __name__=='__main__':
    J=world(); items,cum=prep(J)
    rng=random.Random(46)
    n=3000
    S=[sample_case(rng,items,cum) for _ in range(n)]
    data=[(vv(k),y) for k,y in S]
    Lv=L(data); g=erm(data); gr=lambda z:g.get(z,'B')
    tree,gh=greedy_depth2(data)
    print('L_phi_v(S)',Lv,'tree',tree)
    print('emp risk greedy',emp_risk(data,gh),'emp jia',emp_risk(data,jia),'gamma',emp_risk(data,gh)-Lv)
    print('true R(gERM∘v)',risk(J,gr,vv),'est term',risk(J,gr,vv)-bayes(J,vv)[0])
    print('true R(ghat∘v)',risk(J,gh,vv))
    # 泛化余量
    lnG=8*math.log(3); b=8*math.log2(5); d=0.05
    eps=math.sqrt((lnG+b*math.log(2)+math.log(2/d))/(2*n)); eps0=math.sqrt((lnG+math.log(2/d))/(2*n))
    print('lnG',lnG,'b',b,'bln2',b*math.log(2),'eps',eps,'2eps',2*eps,'eps0',eps0,'2eps0',2*eps0)
    # 推论 46.4: 总体下限
    m1=math.sqrt((8*math.log(3)+b*math.log(2)+math.log(1/d))/(2*n))
    print('floor margin',m1,'floor',Lv-m1)
    # 审计与锚定
    rng2=random.Random(7)
    nr=300; aud=[sample_case(rng2,items,cum)[0] for _ in range(nr)]
    Kr=sum(star(k)!=vv(k) for k in aud)
    n2=400; anc=[sample_case(rng2,items,cum)[0] for _ in range(n2)]
    K2=sum(jia(vv(k))!=jia(vv2(k)) for k in anc)
    print('audit Kr',Kr,'anchors K2',K2)
    for dd in (0.05/4,0.05/3,0.05/2):
        print(dd,'U(Kr)',cp_upper(Kr,nr,dd),'U(K2)',cp_upper(K2,n2,dd))
    # TV 读数边际
    J2=world(pp=0.3)
    def marg(J):
        D=defaultdict(float)
        for k,pr in J.items(): D[vv2(k)]+=pr
        return D
    M1,M2=marg(J),marg(J2); print('TV marginal', 0.5*sum(abs(M1[z]-M2[z]) for z in M1))
    # 重复模拟：估计项的分布
    ests=[];gams=[];Ls=[]
    Rb=bayes(J,vv)[0]
    for rep in range(200):
        Sx=[sample_case(rng,items,cum) for _ in range(n)]
        dx=[(vv(k),y) for k,y in Sx]
        gx=erm(dx); ests.append(risk(J,lambda z:gx.get(z,'B'),vv)-Rb); Ls.append(L(dx))
    print('est term mean',sum(ests)/len(ests),'max',max(ests),'L mean',sum(Ls)/len(Ls),'R*_v',Rb)
