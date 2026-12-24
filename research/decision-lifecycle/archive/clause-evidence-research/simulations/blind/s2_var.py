import numpy as np, json, s2, sys, time
ms=lambda a:(np.mean(a),np.std(a,ddof=1)/np.sqrt(len(a)))
A=s2.ALPHA
# (i) hill-climb step size, n=600, same seeds as the main run
for rel in (.05,.5):
    V=np.array([s2.one([202,600,s],600,rel=rel,do=['a'])['a'] for s in range(150)],float)
    print('n=600 hill-climb step rel=%.2f: false share %.3f±%.3f  >2x %.2f recall %.3f accepted %.1f'%(rel,*ms(V[:,0]),(V[:,0]>2*A).mean(),V[:,1].mean(),V[:,4].mean()))
# (ii) stream, literal reading: from batch 2 on ALL n labelled tickets (also the initial training half) are counted as hidden again
for n,runs in ((600,150),(1000,100)):
    S=[]
    for s in range(runs):
        rng=np.random.default_rng([202,n,s]); sh=rng.uniform(.5,.95); X,y=s2.draw(rng,n,sh); k=n//2; car=None; row=[]
        for b in range(8):
            Xn,yn=s2.draw(rng,1000,sh)
            r,rev,_=s2.screen(X,y,k if b==0 else 0,Xn,yn,10.,10,carried=car)
            car=rev if car is None else car|rev; row.append(r)
        S.append(row)
    S=np.array(S,float)
    print('n=%d hide-all stream: false share by batch'%n,' '.join('%.3f'%v for v in S[:,:,0].mean(0)),'se',round(ms(S[:,1,0])[1],3),'| >2x',' '.join('%.2f'%v for v in (S[:,:,0]>2*A).mean(0)),'| recall',' '.join('%.2f'%v for v in S[:,:,1].mean(0)))
