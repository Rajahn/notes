import numpy as np
c=np.array([[0,3,1],[1,0,1],[1,1,0]]); lab='SBO'
q=np.array([[.90,.10,0],[.80,.20,0],[.45,.55,0],[.40,.60,0],[.35,.65,0],[.15,.85,0],[.02,.03,.95],[.01,.02,.97]])
ab=[(1,1)]*3+[(1,0)]*3+[(0,1),(0,0)]
hist='SSBBBSOO'
cells={'(1,1)':[0,1,2],'(1,0)':[3,4,5],'(0,*)':[6,7]}
for nm,ids in cells.items():
    Q=q[ids].sum(0); soft=Q@c
    hard=[int(np.argmax(q[i])) for i in ids]; N=np.bincount(hard,minlength=3); hc=N@c
    # cost-aware hard labels: per-case argmin q_i c
    ca=[int(np.argmin(q[i]@c)) for i in ids]; Nc=np.bincount(ca,minlength=3); cc=Nc@c
    zo=Q@(1-np.eye(3))
    print(nm,'Q',np.round(Q,2),'soft cost',np.round(soft,2),'->',lab[np.argmin(soft)],
          '| hard',''.join(lab[h] for h in hard),'cost',hc,'->',lab[np.argmin(hc)],
          '| costaware',''.join(lab[h] for h in ca),cc,'->',lab[np.argmin(cc)],'| 0-1 soft',np.round(zo,2),lab[np.argmin(zo)])
def rule(name,x):
    a,b=x
    if a==0: return 2
    if name=='jia': return 0 if b==1 else 1
    return 0
for name in ['jia','yi']:
    soft=np.mean([q[i]@c[:,rule(name,ab[i])] for i in range(8)])
    hl=np.mean([c[int(np.argmax(q[i])),rule(name,ab[i])] for i in range(8)])
    hi=np.mean([c['SBO'.index(hist[i]),rule(name,ab[i])] for i in range(8)])
    print(name,'soft expected cost',round(soft,4),'*8=',round(soft*8,3),'hard-label cost',hl,'*8',hl*8,'historic',hi*8)
# exercise: decide-then-vote vs average-then-decide
qq=np.array([[.2,.8,0]]*4+[[.9,.1,0]])
Q=qq.sum(0); print('ex soft',Q@c, lab[np.argmin(Q@c)])
ca=[int(np.argmin(r@c)) for r in qq]; N=np.bincount(ca,minlength=3); print('ex costaware',ca,N@c,lab[np.argmin(N@c)])
