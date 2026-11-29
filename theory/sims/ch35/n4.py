import numpy as np
# observational table: hard 200 (e=0.8), easy 800 (e=0.1)
cells={'hard':dict(n=200,e=0.8,y1=0.25,y0=0.40),'easy':dict(n=800,e=0.1,y1=0.025,y0=0.05)}
tot=1000
nt=nc=at=ac=0
for k,c in cells.items():
    t=c['n']*c['e']; cc=c['n']-t
    print(k,"treated",t,"appeal",t*c['y1'],"control",cc,"appeal",cc*c['y0'])
    nt+=t;nc+=cc;at+=t*c['y1'];ac+=cc*c['y0']
print("naive",at/nt,ac/nc,at/nt-ac/nc)
ate=sum(c['n']/tot*(c['y1']-c['y0']) for c in cells.values()); print("ATE",ate)
att=sum(c['n']*c['e']*(c['y1']-c['y0']) for c in cells.values())/nt; print("ATT",att)
# IPW HT
m1=sum(c['n']*c['e']*c['y1']/c['e'] for c in cells.values())/tot
m0=sum(c['n']*(1-c['e'])*c['y0']/(1-c['e']) for c in cells.values())/tot
print("HT",m1,m0,m1-m0)
# weights
w1=[1/0.8]*160+[1/0.1]*80; w0=[1/0.2]*40+[1/0.9]*720
for w in (w1,w0):
    w=np.array(w); print("sum",w.sum(),"ess",w.sum()**2/(w**2).sum(),"n",len(w))
# raw counts treated hard 160 appeals 40 ; easy 80 appeals 2; control hard 40 appeals 16; easy 720 appeals 36
print("hard diff",40/160-16/40,"easy diff",2/80-36/720)
# matching ATT: exact matching on X
print("ATT by exact matching", (160*(0.25-0.40)+80*(0.025-0.05))/240)
