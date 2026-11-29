import itertools
from abl import *
def acc(th, key):
    return sum(c[0] for c in cases if int(th[key(c[4],c[5])] >= 0.5) == c[2])
def run2(th0, key, kb=wu, mode='hard', use_a0=True, iters=40, noise=0.0, learn_p=False, rp0=None):
    th = dict(th0); rp = dict(rp0) if rp0 else dict(R); hist=[]
    for it in range(iters+1):
        hist.append((acc(th,key), dict(th), dict(rp)))
        if it==iters: break
        num={k:0.0 for k in th}; den={k:0.0 for k in th}
        nump={v:0.0 for v in V}; denp={v:0.0 for v in V}
        for pr,a,b,p,u,v in cases:
            ytrue=wu(a,b,p)
            ys=[(ytrue,1-noise)]
            if noise>0: ys+=[(x,noise/2) for x in 'SBO' if x!=ytrue]
            for y,py in ys:
                if a==0 and not use_a0: continue
                q=(float(a), th[key(u,v)], rp[v])
                for z,w in abduce(q,y,kb,mode).items():
                    k=key(u,v); num[k]+=pr*py*w*z[1]; den[k]+=pr*py*w
                    nump[v]+=pr*py*w*z[2]; denp[v]+=pr*py*w
        th={k:(num[k]/den[k] if den[k]>0 else th[k]) for k in th}
        if learn_p: rp={v:nump[v]/denp[v] for v in V}
    return hist
narrow=lambda u,v:u
wide=lambda u,v:(u,v)
if __name__=='__main__':
    tn={u:post_b(u) for u in U}
    print('bayes narrow', acc(tn,narrow))
    th0={'霉':.4,'软':.7,'好':.1}
    print('init', acc(th0,narrow))
    for name,kw in [('hard',{}),('hard_noa0',{'use_a0':False}),('soft',{'mode':'soft'}),('jia_hard',{'kb':jia}),('jia_soft',{'kb':jia,'mode':'soft'})]:
        h=run2(th0,narrow,**kw)
        print(name,[round(x[0],4) for x in h[:6]], {k:round(v,4) for k,v in h[1][1].items()},{k:round(v,4) for k,v in h[-1][1].items()})
    print('--- jia from truth narrow')
    for name,kw in [('jia_hard',{'kb':jia}),('jia_soft',{'kb':jia,'mode':'soft'}),('wu_hard',{}),('wu_soft',{'mode':'soft'})]:
        h=run2(tn,narrow,**kw)
        print(name,[round(x[0],4) for x in h[:6]], {k:round(v,4) for k,v in h[-1][1].items()})
    tw={(u,v):post_b(u) for u in U for v in V}
    print('--- from truth wide')
    for name,kw in [('jia_hard',{'kb':jia}),('jia_soft',{'kb':jia,'mode':'soft'}),('wu_hard',{}),('wu_soft',{'mode':'soft'})]:
        h=run2(tw,wide,**kw)
        print(name,[round(x[0],4) for x in h[:6]], {k:round(v,4) for k,v in h[-1][1].items()})
