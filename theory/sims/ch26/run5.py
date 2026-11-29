from toy import *
import itertools
# 1 minimal revision table under wu
mx=0
for zt in ALLZ:
    row=[]
    for y in 'SBO':
        if wu(*zt)==y: row.append((y,0,[zt])); continue
        cons=[z for z in ALLZ if wu(*z)==y]
        d=min(sum(x!=t for x,t in zip(z,zt)) for z in cons); mx=max(mx,d)
        row.append((y,d,[z for z in cons if sum(x!=t for x,t in zip(z,zt))==d]))
    print(zt,wu(*zt),row)
print('max min dist',mx)
# 2 MAP vs hamming in rule (b and p) or c
g=lambda b,p,c: int((b and p) or c)
q=(0.45,0.45,0.01)
cons=[z for z in ALLZ if g(*z)==1]
ws={z:lik(z,q) for z in cons}; s=sum(ws.values())
print({z:(round(w,6),round(w/s,4)) for z,w in ws.items()})
# 3 single case
q=(1.0,0.45,postp('无'))
cons=[z for z in ALLZ if wu(*z)=='S']
ws={z:lik(z,q) for z in cons}; s=sum(ws.values())
print('r(无)',postp('无'),{z:(round(w,5),round(w/s,4)) for z,w in ws.items()}, 'sum',round(s,5))
pb=sum(w for z,w in ws.items() if z[1])/s; print('post b=1',round(pb,4))
m1=ws[(1,1,0)]; m2=ws[(1,0,1)]; print('among minimal',round(m1/(m1+m2),4),round(m2/(m1+m2),4))
# 4 soft constraint rho=.05
rho=.05
pz={z:lik(z,q)*((1-rho) if wu(*z)=='S' else rho/2) for z in ALLZ}; s2=sum(pz.values())
print('rho: keep reading',round(pz[(1,0,0)]/s2,4),'post b',round(sum(w for z,w in pz.items() if z[1])/s2,4), {z:round(w/s2,4) for z,w in pz.items() if w/s2>1e-3})
print('lik(1,0,0)',lik((1,0,0),q))
