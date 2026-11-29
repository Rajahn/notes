import math
etaS={(1,0):0.85,(1,1):0.95,(0,1):0.90,(0,0):0.15}
pp=1/6
def H2(x): return 0 if x in (0,1) else -(x*math.log2(x)+(1-x)*math.log2(1-x))
# in-time only, Y in {S,B}
w={(b,p):0.5*(pp if p else 1-pp) for b in (0,1) for p in (0,1)}
eb={b:sum(w[(b,p)]*etaS[(b,p)] for p in (0,1))/0.5 for b in (0,1)}
print('eta_S|b',eb)
etaall=sum(w[k]*etaS[k] for k in w); print('eta_S overall',etaall)
# reader soft values
chat={(1,0):0.9,(1,1):0.9,(0,1):0.35,(0,0):0.05}
def risk01(groups):
    # groups: dict label->list of cells; predict majority per group
    r=0
    for g,cells in groups.items():
        m=sum(w[c] for c in cells); s=sum(w[c]*etaS[c] for c in cells)
        r+=min(s,m-s)
    return r
def riskcost(groups):
    r=0
    for g,cells in groups.items():
        m=sum(w[c] for c in cells); s=sum(w[c]*etaS[c] for c in cells)
        r+=min(m-s, 3*s)  # predict S cost (B wrong)*1 ; predict B cost S*3
    return r
G_b={0:[(0,0),(0,1)],1:[(1,0),(1,1)]}
G_soft={}
for c,v in chat.items(): G_soft.setdefault(v,[]).append(c)
G_full={c:[c] for c in w}
G_const={0:list(w)}
for name,f in [('01',risk01),('cost',riskcost)]:
    print(name,'const',f(G_const),'ceiling{b}',f(G_b),'leaky soft',f(G_soft),'R* (b,p)',f(G_full))
# completeness 0-1
c0,cb,cf=risk01(G_const),risk01(G_b),risk01(G_full)
print('completeness',(c0-cb)/(c0-cf))
# leakage info I(Y;chat|b)
Hb0=H2(eb[0]); Hcond=(1-pp)*H2(etaS[(0,0)])+pp*H2(etaS[(0,1)])
I0=Hb0-Hcond; Hb1=H2(eb[1]);Hc1=(1-pp)*H2(etaS[(1,0)])+pp*H2(etaS[(1,1)])
print('I(Y;chat|b=0)',I0,'I(Y;p|b=1)',Hb1-Hc1,'I(Y;chat|b)',0.5*I0)
print('I(Y;p|b) total', 0.5*I0+0.5*(Hb1-Hc1))
# leaky model decisions (0-1): v=0.9->S,0.35->S,0.05->B ; after intervention set b true: chat in {0,1}; label model rule: chat>=0.2 ->S
def dec(v): return 'S' if v>=0.2 else 'B'
def risk_dec(vals,cost01=True):
    r=0
    for c in w:
        v=vals[c]; d=dec(v); s=etaS[c]
        if d=='S': r+=w[c]*(1-s)
        else: r+=w[c]*(s if cost01 else 3*s)
    return r
inter={c:float(c[0]) for c in w}
print('leaky no-int 01',risk_dec(chat),'after full b-intervention 01',risk_dec(inter))
print('leaky no-int cost',risk_dec(chat,False),'after int cost',risk_dec(inter,False))
# per-case b0p1 error: before 0.1 after 0.9 ; cost 0.1 -> 2.7
# threshold 0.2 concept accuracy
acc=sum(w[c] for c in w if (1 if chat[c]>=0.2 else 0)==c[0]); print('concept acc at thr0.2',acc,'at 0.5', sum(w[c] for c in w if (1 if chat[c]>=0.5 else 0)==c[0]))
# concept cross-entropy of reader (nats) vs perfect hard
ce=sum(w[c]*(-math.log(chat[c]) if c[0]==1 else -math.log(1-chat[c])) for c in w); print('reader CE nats',ce)
# overall (times 0.75)
print('overall 01: ceiling',0.75*cb,'R*',0.75*cf,'leaky',0.75*risk_dec(chat))
