from fractions import Fraction as F
import math
# Stevens ordinal flip
A=[0,3];B=[2,2]
print('means',sum(A)/2,sum(B)/2)
rec={0:0,1:1,2:2,3:10}
print('recoded',sum(rec[a] for a in A)/2,sum(rec[b] for b in B)/2)
# CTT
vT,vE=4,1; rho=vT/(vT+vE); print('rho',rho,'sdX',math.sqrt(vT+vE),'SEM',math.sqrt(vT+vE)*math.sqrt(1-rho))
print('obs corr',0.6*math.sqrt(0.8*0.7), 'corrected', 0.6*math.sqrt(0.56)/math.sqrt(0.56))
print('validity bound sqrt(.8)',math.sqrt(0.8))
# 95% band X +- 1.96 SEM
print('band',1.96*1)
# Cronbach alpha
k=3; vi=1; cov=0.5; vx=k*vi+k*(k-1)*cov; print('vx',vx,'alpha',k/(k-1)*(1-k*vi/vx))
# Spearman-Brown? reliability of mean of k parallel with rho .5? skip
# test-retest corr check: X=T+E, X'=T+E'
