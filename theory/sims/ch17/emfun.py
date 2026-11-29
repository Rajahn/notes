n=1000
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
        al=[min(1-1e-9,max(1e-9,x)) for x in [sum(c*(q[tuple(p)] if p[j]==1 else 1-q[tuple(p)]) for p,c,s in D if p[j]!=0)/sum(c for p,c,s in D if p[j]!=0) for j in range(m)]]
    return pi,al,be,hist
