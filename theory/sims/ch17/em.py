import json, math
D=json.load(open('B.json'))
n=sum(c for p,c,s in D); m=3
# empirical truth
for j in range(m):
    v=sum(c for p,c,s in D if p[j]!=0)
    cor=sum((s if p[j]==1 else c-s) for p,c,s in D if p[j]!=0)
    print("LF",j,"cov",v/n,"acc",cor/v, cor, v)
print("pi emp", sum(s for p,c,s in D)/n)
def post(p,pi,al):
    lp=math.log(pi); ln=math.log(1-pi)
    for j in range(len(p)):
        if p[j]==1: lp+=math.log(al[j]); ln+=math.log(1-al[j])
        elif p[j]==-1: lp+=math.log(1-al[j]); ln+=math.log(al[j])
    return 1/(1+math.exp(ln-lp))
def loglik(D,pi,al,be):
    L=0
    for p,c,s in D:
        lp=pi; ln=1-pi
        for j in range(len(p)):
            if p[j]==0: lp*= (1-be[j]); ln*=(1-be[j])
            elif p[j]==1: lp*=be[j]*al[j]; ln*=be[j]*(1-al[j])
            else: lp*=be[j]*(1-al[j]); ln*=be[j]*al[j]
        L+=c*math.log(lp+ln)
    return L
def em(D,m,pi=0.5,al=None,iters=200,verbose=False):
    al=al or [0.7]*m
    be=[sum(c for p,c,s in D if p[j]!=0)/n for j in range(m)]
    hist=[]
    for t in range(iters):
        q={tuple(p):post(p,pi,al) for p,c,s in D}
        if verbose and t<6: print(t, round(pi,4), [round(a,4) for a in al], round(loglik(D,pi,al,be),3))
        hist.append(loglik(D,pi,al,be))
        pi=sum(c*q[tuple(p)] for p,c,s in D)/n
        al=[sum(c*(q[tuple(p)] if p[j]==1 else 1-q[tuple(p)]) for p,c,s in D if p[j]!=0)/sum(c for p,c,s in D if p[j]!=0) for j in range(m)]
    return pi,al,be,hist
pi,al,be,h=em(D,m,verbose=True)
print("EM final",pi,al,be, h[-1])
print("monotone", all(h[i+1]>=h[i]-1e-9 for i in range(len(h)-1)))
# accuracy of MV and LM
mvc=0; mvt=0; lmc=0; brier=0
for p,c,s in D:
    sm=sum(p); q=post(p,pi,al)
    if sm>0: mvc+=s
    elif sm<0: mvc+=c-s
    else: mvt+=c
    lmc+= s if q>0.5 else c-s
print("MV correct",mvc,"ties",mvt,"LM correct",lmc)
# MV with ties broken random -> expected
tie_S=sum(s for p,c,s in D if sum(p)==0); print("tie cases S", tie_S, mvt)
for p,c,s in D: print(p,c,s, round(post(p,pi,al),3), sum(p))
# true-param posterior accuracy
tc=0
for p,c,s in D:
    q=post(p,0.4,[0.92,0.72,0.85]); tc+= s if q>0.5 else c-s
print("oracle-param LM",tc)
# start from below 0.5
pi2,al2,_,h2=em(D,m,al=[0.3]*3)
print("EM from 0.3:",pi2,al2,h2[-1])
