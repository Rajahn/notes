import math
from fractions import Fraction as F
for n in [10,20,30,40,64]:
    print(n, n**3, 2**n, 2**n/1e9, n**3/1e9)
H=lambda n: sum(F(1,j) for j in range(1,n+1))
for n in [3,4,6,10,100,1000]:
    print('H',n,float(H(n)),math.log(n)+1)
# set cover example
U=set(range(1,7))
sets={'S1':{1,2,3},'S2':{4,5,6},'S3':{1,2,4,5}}
C=set();chosen=[];price={}
while C!=U:
    best=max(sets,key=lambda s:(len(sets[s]-C),-int(s[1])))
    new=sets[best]-C
    for e in new: price[e]=F(1,len(new))
    chosen.append((best,sorted(new)));C|=new
print(chosen,price,sum(price.values()))
for s in ['S1','S2']: print(s,sum(price[e] for e in sets[s]),float(H(len(sets[s]))))
# m^{2^d-1}
for m in [10,50]:
    for d in [1,2,3,4]:
        print('m',m,'d',d,m**(2**d-1), f'{m**(2**d-1):.3e}')
print(3**10, 3**20, 3**30)
