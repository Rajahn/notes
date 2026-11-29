import math
from spectrum import tarantula, ochiai, dstar, naish1
from ddmin import ddmin
print('ex1', tarantula(3,5,4,20), ochiai(3,5,4,20), dstar(3,5,4,20), naish1(3,5,4,20))
for nm,(ef,ep) in [('f',(2,10)),('s',(1,0))]:
    print('ex4',nm, tarantula(ef,ep,2,20), ochiai(ef,ep,2,20), dstar(ef,ep,2,20), naish1(ef,ep,2,20))
res,k,log = ddmin(list(range(1,9)), lambda s: 5 in s)
print('ex6', res, k); [print(' ',a,b) for a,b in log]
d=0.05; k2=203**2
print('ex7 k', k2, math.log((k2+1)/d)/60)
n=1
while math.log((k2+1)/d)/n>0.05: n+=1
print(' need n', n)
k3=2000; print(' counts k=2000', (k3*math.log(61)+math.log(20))/60)
r=0.01
print('ex8', (1-r)**300, math.log(0.1)/math.log(1-r))
b,c=12,3; print(' sign', sum(math.comb(b+c,j) for j in range(b,b+c+1))/2**(b+c))
