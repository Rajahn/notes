conf,low=0.8,0.2; avg=2.0; d=0.3
P={
 'P1 小模型':(conf*0.03*avg+low*0.25*avg, 1, 0),
 'P2 大模型':(conf*0.01*avg+low*0.10*avg, 10, 0),
 'P3 级联':(conf*0.03*avg+low*0.10*avg, 1+low*10, 0),
 'P4 小模型+转人工':(conf*0.03*avg+low*d, 1, low),
}
for k,(e,c,h) in P.items(): print(k, round(e,4), c, h)
for lam in (0.002,0.005,0.008,0.012,0.02):
    best=min(P,key=lambda k:P[k][0]+lam*P[k][1]); print(lam,best,{k:round(P[k][0]+lam*P[k][1],4) for k in P})
print('slopes',(0.108-0.088)/2,(0.088-0.056)/7)
