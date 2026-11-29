from math import *
import numpy as np
from scipy import stats
# McNemar b=18 c=6, both wrong 16
b,c,x,m=18,6,16,400
print('A err',b+x,'B err',c+x)
pexact=min(1,2*stats.binom.cdf(min(b,c),b+c,0.5)); print('exact sign p',pexact)
chi=(abs(b-c)-1)**2/(b+c); print('mcnemar cc chi',chi, 1-stats.chi2.cdf(chi,1))
chi0=(b-c)**2/(b+c); print('mcnemar nocc',chi0,1-stats.chi2.cdf(chi0,1))
def wilson(e,m,z=1.959964):
    p=e/m; cc=(p+z*z/(2*m))/(1+z*z/m); h=z/(1+z*z/m)*sqrt(p*(1-p)/m+z*z/(4*m*m)); return round(cc-h,4),round(cc+h,4)
print('wilson A',wilson(34,400),'B',wilson(22,400))
d=(b-c)/m; se=sqrt(((b+c)/m-d*d)/m); print('paired diff',d,se,d-1.96*se,d+1.96*se)
pa,pb=34/400,22/400; seu=sqrt(pa*(1-pa)/m+pb*(1-pb)/m); print('unpaired se',seu,d-1.96*seu,d+1.96*seu)
# overlap rule: equal se, non-overlap requires diff>2*1.96 se; diff se = sqrt2 se -> z=1.96*sqrt2
zz=1.96*sqrt(2); print('nonoverlap z',zz,'p',2*(1-stats.norm.cdf(zz)))
# confusion
M=np.array([[146,8,6],[10,166,4],[2,4,54]])
C=np.array([[0,3,1],[1,0,1],[1,1,0]])
print('acc',np.trace(M)/M.sum(),'cost',(M*C).sum()/M.sum(), 'errors',M.sum()-np.trace(M))
prec=np.diag(M)/M.sum(0); rec=np.diag(M)/M.sum(1); f1=2*prec*rec/(prec+rec)
print('prec',prec,'rec',rec,'f1',f1,'macroF1',f1.mean())
# micro
print('micro=acc')
# model with same acc but 20 S->B
M2=np.array([[134,20,6],[4,172,4],[0,0,60]]);print(M2.sum(1),np.trace(M2), (M2*C).sum()/400, 'errors',400-np.trace(M2))
prec2=np.diag(M2)/M2.sum(0); rec2=np.diag(M2)/M2.sum(1); print(prec2,rec2, (2*prec2*rec2/(prec2+rec2)).mean())
# stratification
h=stats.hypergeom(1000,60,100); print('fold O mean',h.mean(),'sd',h.std(),'P<=2',h.cdf(2),'P>=10',1-h.cdf(9))
print('P some fold <=2 approx', 1-(1-h.cdf(2))**10)
# protocol
print('sel k=12 m=400', sqrt(log(12/0.05)/(800)), 'k=1', sqrt(log(1/0.05)/800))
print('test 400 two-sided hoeff', sqrt(log(2/0.05)/800))
# abstention
print('sel err',14/340,'cov',340/400,'cost',(3*3+11+60*0.3)/400, 'fake acc',326/340,(400-14)/400)
# 5x2cv t crit
print('t5 0.975',stats.t.ppf(0.975,5))
# rule of three etc; 1-SE
print(0.184+0.017)
