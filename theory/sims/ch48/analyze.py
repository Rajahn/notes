import json, numpy as np, sys
d=json.load(open(sys.argv[1]))
G=len(d); delta=0.05; dp=delta/(2*G); L=np.log(2/dp)
print('G',G,'ln',L)
rows=[]
for k,v in d.items():
    gA=np.array(v['G']); gO=np.array(v['O']); D=gA-gO; R=len(D)
    Z=(D+3)/6; V=Z.var(ddof=1)
    rad=6*(np.sqrt(2*V*L/R)+7*L/(3*(R-1)))
    m=D.mean(); lo,hi=m-rad,m+rad
    sgn='+' if lo>0 else ('-' if hi<0 else '0')
    sA,sO=gA.std(ddof=1),gO.std(ddof=1)
    rho=np.corrcoef(gA,gO)[0,1] if sA>0 and sO>0 else float('nan')
    print(f"{k:14s} bayes={v['bayes']:.3f} G={gA.mean():.4f} O={gO.mean():.4f} D={m:+.4f} rad={rad:.4f} [{lo:+.4f},{hi:+.4f}] {sgn} sA={sA:.4f} sO={sO:.4f} rho={rho:.3f} sdD={D.std(ddof=1):.4f} normrad={1.96*D.std(ddof=1)/np.sqrt(R):.4f} winO={(D>1e-12).mean():.3f} winG={(D<-1e-12).mean():.3f}")
