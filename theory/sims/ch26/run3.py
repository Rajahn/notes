from toy import *
R={v:postp(v) for v in V}
tw={(u,v):postb(u) for u in U for v in V}
pw={(u,v):postp(v) for u in U for v in V}
print('truth: accb',acc(tw,wide,2),'accp',acc(pw,wide,3),'ll',loglik(tw,pw,wide,wide))
# swapped world: b'=b or p, p'=0 -> reader b' = Pr(b or p|u,v), p' = 0
bor={(u,v):1-(1-postb(u))*(1-postp(v)) for u in U for v in V}
zero={k:0.0 for k in pw}
print('absorb world ll',loglik(bor,zero,wide,wide),'accb',acc(bor,wide,2),'accp',acc(zero,wide,3))
# swap world: b-reader := p-reader, p-reader := b-reader
print('swap ll', loglik(pw,tw,wide,wide),'accb',acc(pw,wide,2),'accp',acc(tw,wide,3))
inits={'A':({k:.5+0.1*(k[0]=='霉') for k in tw},{k:.3+0.2*(k[1]=='渗') for k in pw}),
       'B':({k:.3+0.2*(k[1]=='渗') for k in tw},{k:.5+0.1*(k[0]=='霉') for k in pw}),
       'C':({k:.6 for k in tw},{k:.1 for k in pw})}
for name,(b0,p0) in inits.items():
  for mode in ['soft','hard']:
    thb,thp=dict(b0),dict(p0)
    for t in range(200): thb,thp=step(thb,thp,wide,wide,mode=mode,learn_p=True)
    print(name,mode,'accb',round(acc(thb,wide,2),4),'accp',round(acc(thp,wide,3),4),'vacc',round(vacc(thb,thp,wide,wide,wu),4),'ll',round(loglik(thb,thp,wide,wide),5))
    print('   b',{k:round(x,3) for k,x in thb.items()}); print('   p',{k:round(x,3) for k,x in thp.items()})
