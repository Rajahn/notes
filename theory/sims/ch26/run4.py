from toy import *
R={v:postp(v) for v in V}
tb={u:postb(u) for u in U}
def stats(thb, noise, kb=wu):
    inc=0; inc_noise=0; fixed=0; broke=0; allright_inc=0; nrev_facts=0
    for w,a,b,p,u,v in CASES:
        z=(a,b,p); yt=wu(a,b,p)
        for y,py in ylist(yt,noise):
            q=(float(a),thb[u],R[v]); zt=tuple(int(x>=.5) for x in q)
            if kb(*zt)==y: continue
            m=w*py; inc+=m
            if y!=yt: inc_noise+=m
            if zt==z: allright_inc+=m
            zs=list(abduce(q,y,kb,'hard'))[0]
            for j in range(3):
                if zs[j]!=zt[j]:
                    nrev_facts+=m
                    if zs[j]==z[j]: fixed+=m
                    else: broke+=m
    return dict(inc=inc,inc_noise=inc_noise,allright=allright_inc,revised_facts=nrev_facts,fixed=fixed,broke=broke)
for noise in [0,0.05]:
    s=stats(tb,noise); print(noise,{k:round(x,4) for k,x in s.items()}, 'share broke',round(s['broke']/s['revised_facts'],3),'share allright',round(s['allright']/s['inc'],3))
# perfect perception: thb = indicator of b? perception can't be perfect via u; emulate: consider zt=z
inc=sum(c[0]*0.05 for c in CASES); print('perfect perception inconsistent share',inc)
# soft with noise: learning outcome
for rho in [0.0,0.05]:
    thb={'霉':.45,'软':.7,'好':.1}; thp=dict(R)
    for t in range(60):
        nb={k:[0,0] for k in thb}
        for w,a,b,p,u,v in CASES:
            for y,py in ylist(wu(a,b,p),0.05):
                q=(float(a),thb[u],R[v])
                pz={z:lik(z,q)*((1-rho) if wu(*z)==y else rho/2) for z in ALLZ}
                s=sum(pz.values())
                if s==0: pz={tuple(int(x>=.5) for x in q):1.0}; s=1.0
                for z,r in pz.items():
                    nb[u][0]+=w*py*r/s*z[1]; nb[u][1]+=w*py*r/s
        thb={k:x/y for k,(x,y) in nb.items()}
    print('noise .05 rho',rho,{k:round(x,4) for k,x in thb.items()},'acc',round(acc(thb,narrow,2),4))
