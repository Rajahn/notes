import math, itertools, random
from scipy.stats import beta
ln=math.log
n=3000; d=0.05; lnG=8*ln(3); b=8*math.log2(5)
for dd,name in ((d,'delta'),(d/4,'delta/4')):
    e=math.sqrt((lnG+b*ln(2)+ln(2/dd))/(2*n)); e0=math.sqrt((lnG+ln(2/dd))/(2*n))
    print(name,'eps',round(e,4),'2eps',round(2*e,4),'eps0',round(e0,4),'2eps0',round(2*e0,4),'adaptive extra',round(2*e-2*e0,4))
# 设计甲：返回精确错误率
bA=8*4*math.log2(n+1); print('design A bits',bA, 'eps',math.sqrt((lnG+bA*ln(2)+ln(2/d))/(2*n)))
# 理论上界合计
terms=dict(rep=0.034,app=0,read=3*0+0.052377,gamma=0.020667,two_eps=0.130008,drift=0.0085,shift=0.188)
print('theorem RHS',sum(terms.values()))
# 训练端证书
print('train cert', 0.218333+0.065004+0.0085+0.188)
# 推论46.4 for m facts: n needed for margin 0.05 (no adaptivity, delta .05)
for m in (3,6,10):
    A=2**m*ln(3)+ln(1/d); print('m',m,'2^m ln3',round(2**m*ln(3),2),'n for 0.05',math.ceil(A/(2*0.05**2)))
# 汇率
for e in (0.05,0.02):
    print('eps',e,'samples per bit',ln(2)/(2*e*e),'realizable',ln(2)/e)
# 循环比特
print('concept loop T=8 m=4 bits',8*math.log2(5))
print('repair answer A k=20 bits',math.log2(21))
print('prompt opt scores 20 rounds*5 cand, n=400 bits',100*math.log2(401))
print('all functions on 3 facts log2',8*math.log2(3), 'V=24 rounds lb', 8*math.log2(3)/math.log2(24))
# 码长取小：例子
b40=40*math.log2(5); prior=30; print('T=40 transcript',b40,'prior route', prior)
