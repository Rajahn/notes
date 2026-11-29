import numpy as np, math
from math import log2, log
print("== population ==")
# cells: name, mass, refcounts S,B,O ; teacher rule label; ref-trained label
cells = {'A':(250,(0,0,250)),'B1':(300,(240,60,0)),'B2':(50,(45,5,0)),'B3':(400,(40,360,0))}
idx={'S':0,'B':1,'O':2}
f  = {'A':'O','B1':'S','B2':'B','B3':'B'}
h2 = {'A':'O','B1':'S','B2':'S','B3':'B'}
h3 = {'A':'O','B1':'B','B2':'B','B3':'B'}
def risk(h): return sum(c[1][[0,1,2][idx[h[k]]]]*0+ (c[0]-c[1][idx[h[k]]]) for k,c in cells.items())/1000
for nm,h in [('f',f),('h2',h2),('h3',h3)]:
    dis=sum(cells[k][0] for k in cells if h[k]!=f[k])/1000
    A=sum(cells[k][1][idx[f[k]]] for k in cells if h[k]!=f[k])/1000
    B=sum(cells[k][1][idx[h[k]]] for k in cells if h[k]!=f[k])/1000
    print(nm,'R',risk(h),'dis',dis,'A',A,'B',B,'R(f)+A-B',risk(f)+A-B,'tri',risk(f)+dis)
# cost-matrix risk
c=np.array([[0,3,1],[1,0,1],[1,1,0]])
def crisk(h): return sum(sum(cells[k][1][t]*c[t,idx[h[k]]] for t in range(3)) for k in cells)/1000
print('cost risks f,h2,h3',crisk(f),crisk(h2),crisk(h3))
print("== variance ==")
mass={'A':.25,'B1':.3,'B2':.05,'B3':.4}
eta={k:np.array(cells[k][1])/cells[k][0] for k in cells}
ls={k:1-eta[k][idx[f[k]]] for k in cells}
R=sum(mass[k]*ls[k] for k in cells); El2=sum(mass[k]*ls[k]**2 for k in cells)
vs=El2-R**2; vh=R*(1-R); ev=sum(mass[k]*ls[k]*(1-ls[k]) for k in cells)
print('R',R,'var soft',vs,'var hard',vh,'E var',ev,vs+ev,'ratio',vh/vs)
for n in [100]: print('sd hard',math.sqrt(vh/n),'sd soft',math.sqrt(vs/n))
# simulation
rng=np.random.default_rng(0)
keys=list(cells); p=np.array([mass[k] for k in keys])
est_h=[];est_s=[]
for r in range(20000):
    xs=rng.choice(4,size=100,p=p)
    lh=[];lsft=[]
    for x in xs:
        k=keys[x]; y=rng.choice(3,p=eta[k])
        lh.append(float(y!=idx[f[k]])); lsft.append(ls[k])
    est_h.append(np.mean(lh)); est_s.append(np.mean(lsft))
print('sim mean/sd hard',np.mean(est_h),np.std(est_h),'soft',np.mean(est_s),np.std(est_s))
print("== teacher blind to p ==")
qS=85/450; print('qS merged',qS)
q={'A':np.array([0,0,1.]),'B1':np.array([.8,.2,0]),'B2':np.array([qS,1-qS,0]),'B3':np.array([qS,1-qS,0])}
for nm,h in [('f',f),('h2',h2)]:
    est=sum(mass[k]*(1-q[k][idx[h[k]]]) for k in cells)
    print(nm,'teacher-distilled risk',est,'true',risk(h))
tv=sum(mass[k]*0.5*np.abs(q[k]-eta[k]).sum() for k in cells); print('E TV',tv)
