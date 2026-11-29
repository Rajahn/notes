from toy import *
R={v:postp(v) for v in V}
tw={(u,v):postb(u) for u in U for v in V}
thb,thp=dict(tw),dict(R)
for t in range(30): thb,thp=step(thb,thp,wide,onlyv,kb=jia,mode='hard')
# agreement of reader decision with abduced labels (hard) under jia
agree=0
for w,a,b,p,u,v in CASES:
    q=(float(a),thb[(u,v)],R[v]); z=list(abduce(q,wu(a,b,p),jia,'hard'))[0]
    agree+=w*(int(thb[(u,v)]>=.5)==z[1])
print('agree with abduced (jia hard)',round(agree,4),'true acc',round(acc(thb,wide,2),4))
# per round under jia hard from truth
thb,thp=dict(tw),dict(R)
for t in range(4):
    print(t,round(acc(thb,wide,2),4),round(vacc(thb,thp,wide,onlyv,jia),4),{k:round(x,3) for k,x in thb.items()})
    thb,thp=step(thb,thp,wide,onlyv,kb=jia,mode='hard')
# narrow reader under jia soft from truth
tb={u:postb(u) for u in U}; thb=dict(tb)
for t in range(40): thb,_=step(thb,R,narrow,onlyv,kb=jia,mode='soft')
print('narrow jia soft',{k:round(x,4) for k,x in thb.items()},round(acc(thb,narrow,2),4))
# noise soft rho=0 with dropping inconsistent-with-all
for rho in [0.0,0.05]:
    thb={'霉':.45,'软':.7,'好':.1}
    for t in range(80):
        nb={k:[0,0] for k in thb}
        for w,a,b,p,u,v in CASES:
            for y,py in ylist(wu(a,b,p),0.05):
                q=(float(a),thb[u],R[v])
                pz={z:lik(z,q)*((1-rho) if wu(*z)==y else rho/2) for z in ALLZ}
                s=sum(pz.values())
                if s==0: continue
                for z,r in pz.items():
                    nb[u][0]+=w*py*r/s*z[1]; nb[u][1]+=w*py*r/s
        thb={k:x/y for k,(x,y) in nb.items()}
    print('noise rho',rho,{k:round(x,4) for k,x in thb.items()},round(acc(thb,narrow,2),4))
# dropped mass under rho=0
print('a=1 cases given O by noise', 0.8*0.025)
