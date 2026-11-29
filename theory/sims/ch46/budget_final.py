import math
from scipy.stats import beta
ln=math.log
def U(k,n,a): return beta.ppf(1-a,k+1,n-k)
n=3000; d=0.05; d3=d/3; lnG=8*ln(3); b=8*math.log2(5)
e3=math.sqrt((lnG+b*ln(2)+ln(2/d3))/(2*n)); e30=math.sqrt((lnG+ln(2/d3))/(2*n))
print('eps(δ/3)',e3,'2eps',2*e3,'non-adaptive 2eps',2*e30,'adaptive part',2*e3-2*e30)
print('U audit 18/300',U(18,300,d3),'U anchors 6/400',U(6,400,d3))
gam=0.2183333333-0.1976666667
print('gamma',gam)
data_total=0.034*0+U(18,300,d3)+gam+2*e3+U(6,400,d3)+0.188
print('data-side sum (excl rep, app)',data_total)
print('theorem pop sum', 0.034+0+0.052377+gam+2*0.0650042+0.0085+0.188)
# 训练端证书：R_D' <= Rhat + eps + C d + C TV  (数据版)
print('train cert data', 0.2183333+e3+U(6,400,d3)+0.188)
# 推论46.4 floor with δ
m=math.sqrt((8*ln(3)+b*ln(2)+ln(1/d))/(2*n)); print('floor margin',m,'floor',0.1976666667-m)
# 修好之后：规则用 p
print('after fix deployed 0.2062, before 0.2838, diff',0.28375772-0.20624049)
