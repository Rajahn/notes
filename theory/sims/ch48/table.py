import json, numpy as np
d=json.load(open('grid2_R20000.json')); G=27; L=np.log(2/(0.05/(2*G)))
print('| $\\lambda$ | $\\varepsilon$ | $R^*$ | $n=50$ | $n=200$ | $n=800$ |'); print('|---|---|---|---|---|---|')
for lam in ['0','0.5','1.0']:
  for eps in ['0.0','0.05','0.15']:
    cells=[]
    for n in ['50','200','800']:
      v=d[f'{lam},{eps},{n}']; D=np.array(v['G'])-np.array(v['O']); R=len(D)
      V=((D+3)/6).var(ddof=1); rad=6*(np.sqrt(2*V*L/R)+7*L/(3*(R-1))); m=D.mean()
      s='+' if m-rad>0 else ('−' if m+rad<0 else '0')
      cells.append(f'{m:+.3f}（{s}）'.replace('-','−'))
    print(f"| {float(lam):g} | {float(eps):g} | {v['bayes']:.3f} | "+' | '.join(cells)+' |')
sd=0.0194; si=np.hypot(0.0399,0.0398); print(si, (1.96*sd/0.001)**2, (1.96*si/0.001)**2, sd**2/si**2)
print('second term', 6*7*L/(3*19999))
