import sys
from model import *
def canon(data):
    # sort by pattern (a desc, b desc, q desc, p desc, r desc), then label S,B,O
    key=lambda d:(tuple(-d[0][j] for j in PRED),K.index(d[1]))
    return sorted(data,key=key)
def table(data):
    rows={}
    for x,y in data:
        k=tuple(x[j] for j in PRED); rows.setdefault(k,{'S':0,'B':0,'O':0})[y]+=1
    return rows
def treef(t): return lambda x: predict(t,x)
def seqpick(seq,alpha):
    best=seq[0][1]
    for a,t in seq:
        if a<=alpha+1e-12: best=t
    return best
def run(seed,n=60,verbose=True,folds=5):
    rng=random.Random(seed); data=canon(sample(n,rng))
    T=grow(data,list(range(n)))
    seq=ccp(T,n)
    out={'data':data,'T':T,'seq':seq}
    alphas=[a for a,_ in seq]
    mids=[]
    for k in range(len(alphas)):
        if k+1<len(alphas): mids.append(sqrt(alphas[k]*alphas[k+1]) if alphas[k]>0 else alphas[k+1]/2)
        else: mids.append(alphas[k]*2 if alphas[k]>0 else 1.0)
    cv=[0.0]*len(seq); percase=[[0]*n for _ in seq]
    for v in range(folds):
        te=[i for i in range(n) if i%folds==v]; tr=[i for i in range(n) if i%folds!=v]
        sub=[data[i] for i in tr]
        Tv=grow(sub,list(range(len(sub)))); sv=ccp(Tv,len(sub))
        for k,am in enumerate(mids):
            tk=seqpick(sv,am)
            for i in te:
                c=C[(data[i][1],predict(tk,data[i][0]))]; cv[k]+=c; percase[k][i]=c
    out['mids']=mids; out['cv']=[c/n for c in cv]
    # SE
    out['se']=[ (sum((pc-cvk)**2 for pc in percase[k])/(n-1)/n)**0.5 for k,cvk in enumerate(out['cv'])]
    out['true']=[risk(treef(t)) for a,t in seq]
    out['train']=[Rsub(t)/n for a,t in seq]
    out['nleaves']=[len(leaves(t)) for a,t in seq]
    return out
if __name__=='__main__':
    for seed in range(int(sys.argv[1]),int(sys.argv[2])):
        o=run(seed)
        k=min(range(len(o['cv'])),key=lambda k:o['cv'][k])
        print(seed,'leaves',o['nleaves'],'alpha',[round(a,3) for a,_ in o['seq']],'cv',[round(c,3) for c in o['cv']],'true',[round(t,3) for t in o['true']],'pick',k, 'rootsplit',o['T'].split)
