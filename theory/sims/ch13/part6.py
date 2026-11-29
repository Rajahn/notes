exec(open('part2.py').read())
from collections import Counter
cost={('S','B'):3,('B','S'):1}
def cst(f): return sum(cost.get((y,f_eval(f,x)),0) for x,y in data)
C={f:cst(f) for f in funcs}; cm=min(C.values()); print('min cost',cm, cm/24)
for eps in (0,1,2,3):
    R=[f for f in funcs if C[f]<=cm+eps]; print(eps,len(R),[''.join(f) for f in R][:12])
# per cell flip costs under 0-1 and cost matrix
for c,(s,b) in counts.items():
    print(c, 's',s,'b',b,'01 flip',abs(s-b),'costS',b,'costB',3*s)
# exercise: 8-case (a,b,p) constrained
