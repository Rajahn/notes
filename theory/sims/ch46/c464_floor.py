# 审读修订（C-46-01、C-46-02）：推论 46.4 的新余量（只对交互记录联合）、旧写法对比、练习 46.7、比特汇率
import math
ln=math.log
n=3000; d=0.05; b=8*math.log2(5); K=3; m=3
old=math.sqrt((2**m*ln(K)+b*ln(2)+ln(1/d))/(2*n)); new=math.sqrt((b*ln(2)+ln(1/d))/(2*n)); nonad=math.sqrt(ln(1/d)/(2*n))
print('b',b,'old',old,'new',new,'nonadaptive',nonad)
L=0.1976666667
print('lower old',L-old,'new',L-new)
for mm in [3,6,10]:
    print(mm,'union n',(2**mm*ln(3)+ln(20))/(2*0.05**2), math.ceil((2**mm*ln(3)+ln(20))/(2*0.05**2)))
print('new n', ln(20)/(2*0.05**2))
# exchange rate
for e in [0.05,0.02]: print('bit rate',e, ln(2)/(2*e*e))
