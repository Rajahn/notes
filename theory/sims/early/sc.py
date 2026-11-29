import math
from fractions import Fraction as F
def greedy(U,sets):
    C=set();ch=[]
    while C!=U:
        b=max(sets,key=lambda s:len(sets[s]-C))
        ch.append((b,len(sets[b]-C)));C|=sets[b]
    return ch
for k in [2,3,4,5]:
    sizes=[2**i for i in range(k)]
    rows=[[],[]];blocks={};e=0
    for i,s in enumerate(sizes):
        blk=set()
        for r in range(2):
            for _ in range(s): rows[r].append(e);blk.add(e);e+=1
        blocks['B%d'%i]=blk
    sets={'R1':set(rows[0]),'R2':set(rows[1])};sets.update(blocks)
    U=set(range(e))
    print(k,'n',e,greedy(U,sets))
print(math.log2(1000), 1000**(1/3))
print(30*1001, 30*(10**7+1))
H=lambda n: sum(F(1,j) for j in range(1,n+1))
print(float(H(14)), math.log(14)+1)
