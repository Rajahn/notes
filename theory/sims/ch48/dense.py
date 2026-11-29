import numpy as np, json
from sim import run_point
out={}
for eps in [0.0,0.05,0.15]:
  for n in [50,200,800]:
    res,lv,br=run_point(0.75,eps,n,5000,99+int(100*eps)*1000+n,learners=('G','O'))
    D=res['G']-res['O']; R=5000; L=np.log(2/(0.05/(2*36)))
    V=((D+3)/6).var(ddof=1); rad=6*(np.sqrt(2*V*L/R)+7*L/(3*(R-1)))
    print(eps,n,round(br,3),round(D.mean(),4),round(rad,4),flush=True)
