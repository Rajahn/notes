exec(open('part2.py').read())
import math, random
from collections import Counter
# shift
Pc={c:(s+b)/24 for c,(s,b) in counts.items()}
Ps={c:s/(s+b) for c,(s,b) in counts.items()}
Q={c:0.8*v for c,v in Pc.items()}; Qs=dict(Ps)
Q[(0,0,1)]=0.1; Qs[(0,0,1)]=0.1; Q[(0,1,0)]=0.1; Qs[(0,1,0)]=0.8
def risk(f,D,Ds): return sum(D[c]*((1-Ds[c]) if f_eval(f,c)=='S' else Ds[c]) for c in D)
for k in ['b|p','b|q','b|p|q','b|(p&q)','b']:
    print(k, round(risk(named[k],Pc,Ps),4), round(risk(named[k],Q,Qs),4))
R2=[f for f in funcs if E[f]<=emin+2]
rq=[risk(f,Q,Qs) for f in R2]; print("R(2/24) Q-risk range",min(rq),max(rq))
# uniform convergence gamma
for nn in (24,2400):
    g=math.sqrt((math.log(256)+math.log(2/0.05))/(2*nn)); print(nn,'gamma',g,'2gamma',2*g, '2gamma*24',2*g*24)
# PAC-Bayes
nn=2400; d=0.05
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    kl=math.log(256/len(R)); meanerr=sum(E[f] for f in R)/len(R)/24
    m=math.sqrt((kl+math.log(2*math.sqrt(nn)/d))/(2*nn))
    print(f"eps{eps} |R|={len(R)} KL={kl:.3f} meanerr={meanerr:.4f} margin={m:.4f} bound={meanerr+m:.4f}")
kl=math.log(256); m=math.sqrt((kl+math.log(2*math.sqrt(nn)/d))/(2*nn)); print('single',kl,m,4/24+m, math.log(2*math.sqrt(nn)/d))
# per-cell vote share at eps=2
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    print('eps',eps,{c:f"{sum(f_eval(f,c)=='S' for f in R)}/{len(R)}" for c in X})
# majority vote of R(2) vs b|p
for eps in (1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    vote=tuple('S' if sum(f_eval(f,c)=='S' for f in R)*2>len(R) else ('B' if sum(f_eval(f,c)=='S' for f in R)*2<len(R) else '?') for c in X)
    print('vote',eps,vote)
# bootstrap
random.seed(13)
B=20000
inopt=Counter(); cellS=Counter(); nopt=[]
for _ in range(B):
    smp=[random.choice(data) for _ in range(24)]
    Eb={f:sum(f_eval(f,x)!=y for x,y in smp) for f in R2}
    # min over all funcs = sum minorities over cells
    cnt=Counter((x,y) for x,y in smp)
    m=sum(min(cnt[(c,'S')],cnt[(c,'B')]) for c in X)
    for f in R2:
        if Eb[f]==m: inopt[f]+=1
fn2={v:k for k,v in named.items()}
for f in R2:
    print(''.join(f),fn2.get(f,''),E[f], round(inopt[f]/B,3))
