from math import comb, exp
def err(m,p):
    q=1-p
    return sum(comb(m,k)*p**k*q**(m-k) for k in range(0,(m-1)//2+1))
for p in [0.6,0.7,0.8,0.9]:
    print(p,[round(err(m,p),4) for m in [1,3,5,7,9,11,21]], [round(exp(-2*m*(p-.5)**2),3) for m in [1,3,5,11,21]])
# needed m for err<=0.01
for p in [0.6,0.7,0.8]:
    m=1
    while err(m,p)>0.01: m+=2
    print('need',p,m)
# unequal: expert .95, two .6
pA,pB,pC=.95,.6,.6
from itertools import product
acc=0
for a,b,c in product([1,0],repeat=3):
    pr=(pA if a else 1-pA)*(pB if b else 1-pB)*(pC if c else 1-pC)
    if a+b+c>=2: acc+=pr
print('mv acc',acc)
import math
w=[math.log(p/(1-p)) for p in (pA,pB,pC)]
print('weights',w)
# unequal 0.9,0.7,0.7
for ps in [(0.9,0.7,0.7),(0.95,0.6,0.6),(0.8,0.8,0.8)]:
    acc=0
    for v in product([1,0],repeat=3):
        pr=1
        for p,x in zip(ps,v): pr*= p if x else 1-p
        if sum(v)>=2: acc+=pr
    print(ps,'mv acc',round(acc,4))
