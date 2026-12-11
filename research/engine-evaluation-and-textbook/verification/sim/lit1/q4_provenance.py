"""Q4: 3 个事实 f1,f2,f3；2 条规则 r1: pos <- f1 ∧ f2 ; r2: pos <- f2 ∧ f3。
how-溯源多项式 P = r1·f1·f2 + r2·f2·f3 ∈ N[X]（多项式 = 单项式多重集，单项式 = 变量多重集）。
ablate = 把某变量特化为 0（删去含它的单项式），再经同态 N[X]→B 求值。"""
import itertools
from collections import Counter
P=[('r1','f1','f2'),('r2','f2','f3')]           # 每个元组是一个单项式，系数 1
X=['f1','f2','f3','r1','r2']
def show(Q): return ' + '.join('·'.join(m) for m in Q) or '0'
def spec0(Q,zeros): return [m for m in Q if not set(m)&set(zeros)]   # x↦0 的特化同态
def ev(Q,v,plus,times,zero,one):
    acc=zero
    for m in Q:
        t=one
        for s in m: t=times(t,v[s])
        acc=plus(acc,t)
    return acc
Bool=lambda Q,v: ev(Q,v,lambda a,b:a or b,lambda a,b:a and b,False,True)
print('P =',show(P),'  = f2·(r1·f1 + r2·f3)')
full={x:True for x in X}
print('全真案例 baseline B(P) =',Bool(P,full))
for x in X:
    Q=spec0(P,[x]); print(f'  ablate {x}: P[{x}:=0] = {show(Q):<12} B = {Bool(Q,full)}')
print('  ablate {r1,r2}:',Bool(spec0(P,['r1','r2']),full),'  ablate {f1,f3}:',Bool(spec0(P,['f1','f3']),full))
print('why(P) 见证集 =',[sorted(set(m)) for m in P])
print('N 半环推导条数 =',ev(P,{x:1 for x in X},lambda a,b:a+b,lambda a,b:a*b,0,1))
p={'f1':0.9,'f2':0.8,'f3':0.6,'r1':1.0,'r2':1.0}
print('Viterbi ([0,1],max,×) =',round(ev(P,p,max,lambda a,b:a*b,0.0,1.0),6))
cost={'f1':3,'f2':1,'f3':5,'r1':0,'r2':0}
print('Tropical (min,+) 最小获取代价 =',ev(P,cost,min,lambda a,b:a+b,float('inf'),0))
print('把概率直接代入 N[X]（错误做法，重复计 f2）=',round(ev(P,p,lambda a,b:a+b,lambda a,b:a*b,0.0,1.0),6))
def wmc(Q,probs):
    syms=sorted({s for m in Q for s in m});tot=0.0
    for bits in itertools.product([False,True],repeat=len(syms)):
        v=dict(zip(syms,bits))
        if Bool(Q,v):
            w=1.0
            for s,b in v.items(): w*=probs[s] if b else 1-probs[s]
            tot+=w
    return tot
print('WMC P(pos)（PosBool 上加权模型计数）=',round(wmc(P,p),6),' 闭式 p2·(1-(1-p1)(1-p3)) =',round(0.8*(1-0.1*0.4),6))
cases=[(1,1,0,1),(1,1,0,1),(0,1,1,0),(0,1,1,1),(1,1,1,1),(1,1,1,0),(0,0,0,0),(1,0,1,1)]  # (f1,f2,f3,label)
def preds(Q): return [Bool(Q,{'f1':bool(a),'f2':bool(b),'f3':bool(c),'r1':True,'r2':True}) for a,b,c,y in cases]
def mp(Q):
    base,after=preds(P),preds(Q)
    lost=sum(1 for (a,b,c,y),p0,p1 in zip(cases,base,after) if p0 and not p1 and y)
    rem=sum(1 for (a,b,c,y),p0,p1 in zip(cases,base,after) if p0 and not p1 and not y)
    return lost,rem,(lost/(lost+rem) if lost+rem else None)
def L(Q):
    tp=fp=fn=0
    for a,b,c,y in cases:
        pr=Bool(Q,{'f1':bool(a),'f2':bool(b),'f3':bool(c),'r1':True,'r2':True})
        tp+=pr and y; fp+=pr and not y; fn+=(not pr) and y
    return 2*fp+fn,tp,fp,fn
b=L(P); print('8 案人口 baseline (L=2FP+FN, TP, FP, FN) =',b)
d={}
for x in X:
    r=L(spec0(P,[x])); d[x]=r[0]-b[0]; lo,rm,m=mp(spec0(P,[x])); print(f'  ablate {x}: {r}  ΔL = {d[x]:+d}  lost_tp={lo} removed_fp={rm} marginal_precision={m}')
r=L(spec0(P,['r1','r2'])); print('  ablate r1+r2 同时:',r,' ΔL =',f'{r[0]-b[0]:+d}','；单独 ΔL 之和 =',f"{d['r1']+d['r2']:+d}")
