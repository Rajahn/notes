import itertools, math
P={'a':0.9,'b':0.7,'p':0.4}
def worlds(P):
    ks=list(P)
    for vals in itertools.product([1,0],repeat=len(ks)):
        w=dict(zip(ks,vals)); pr=1
        for k in ks: pr*= P[k] if w[k] else 1-P[k]
        yield w,pr
def prob(f,P): return sum(pr for w,pr in worlds(P) if f(w))
S1=lambda w: w['a'] and w['b']
S2=lambda w: w['a'] and (w['b'] or w['p'])
B2=lambda w: w['a'] and not w['b'] and not w['p']
O=lambda w: not w['a']
print('rule jia S,B,O',prob(S1,P),prob(lambda w:w['a'] and not w['b'],P),prob(O,P))
print("rule jia' S,B,O",prob(S2,P),prob(B2,P),prob(O,P))
print('naive',P['a']*P['b']+P['a']*P['p'], 'with a=1', 1*0.7+1*0.4)
print('disjoint sum', P['a']*P['b'], P['a']*P['p']*(1-P['b']))
for w,pr in worlds(P): print(w, round(pr,4), 'S' if S2(w) else ('B' if B2(w) else 'O'))
# gradient
def grad(f,P,k):
    P1=dict(P);P1[k]=1;P0=dict(P);P0[k]=0
    return prob(f,P1)-prob(f,P0)
print('grad S2', {k:round(grad(S2,P,k),4) for k in P})
# decision
def costs(pS,pB,pO):
    return {'S':pB+pO,'B':3*pS+pO,'O':pS+pB,'abst':0.3}
print('costs', costs(0.738,0.162,0.1))
Q={'a':0.9,'b':0.4,'p':0.4}
pS,pB,pO=prob(S2,Q),prob(B2,Q),prob(O,Q); print('Q',pS,pB,pO,costs(pS,pB,pO))
# unknown b
for pb in [0,1]:
    print('a=1 b=',pb,'p=.4 S=',prob(S2,{'a':1,'b':pb,'p':0.4}))
# correlation
for pbp in [0.4,0.28,0.1]:
    por=0.7+0.4-pbp; print('P(b&p)=',pbp,'P(bvp)=',por,'P(S)=',0.9*por)
