import math
from scipy.stats import beta
piV=0.8; w=0.6; eps=0.05
intS=w*piV+(1-w); recS=intS*(1-eps)+(1-intS)*eps
print('intended S',intS,'recorded S',recS)
drr=2*eps*(1-eps); print('retest d',drr,'eps back',(1-math.sqrt(1-2*drr))/2)
pdiff=2*w*(1-w)*(1-piV)
db=pdiff*(1-drr)+(1-pdiff)*drr; print('pdiff',pdiff,'d between',db,'excess back',(db-drr)/(1-2*drr))
print('strict S rate',piV*(1-eps)+(1-piV)*eps,'lenient',1-eps)
# subgroups after adding s
print('s=0 recS',(1-eps))
print('s=1 recS',w*eps+(1-w)*(1-eps))
# if one strict rater relabels? within s=1 among strict raters: S=eps
# SEs
for n,p in [(150,drr),(300,db),(100,0.8)]:
    print(n,p,'SE',math.sqrt(p*(1-p)/n))
k,n=80,100
print('CP',beta.ppf(0.025,k,n-k+1),beta.ppf(0.975,k+1,n-k))
print('diff SE',math.sqrt(drr*(1-drr)/150+db*(1-db)/300),(db-drr)/math.sqrt(drr*(1-drr)/150+db*(1-db)/300))
# McNemar-type: case rated by strict & lenient: Pr(strict B, lenient S) vs (strict S, lenient B)
# strict rec B: V=B&no err or V=S&err ; lenient rec S w.p. 1-eps indep given V
pBS=piV*eps*(1-eps)+(1-piV)*(1-eps)*(1-eps)
pSB=piV*(1-eps)*eps+(1-piV)*eps*eps
print('strict B len S',pBS,'strict S len B',pSB)
