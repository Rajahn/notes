# two programs, true acc 0.70 and 0.75; they disagree in correctness on a fraction of cases.
# model: per case, (A correct, B correct) joint: both correct 0.65, only B 0.10, only A 0.05, neither 0.20
from math import comb
pB,pA=0.10,0.05  # only-B-correct, only-A-correct
def prob_A_ge_B(n):
    # count of only-B (u), only-A (w) multinomial; A>=B iff w>=u
    tot=0.0
    for u in range(n+1):
        for w in range(n+1-u):
            if w>=u:
                tot+=comb(n,u)*comb(n-u,w)*pB**u*pA**w*(1-pB-pA)**(n-u-w)
    return tot
for n in (25,100,400):
    print(n, round(prob_A_ge_B(n),4))
# with tie counting separately
def prob_A_gt_B(n):
    tot=0.0
    for u in range(n+1):
        for w in range(n+1-u):
            if w>u:
                tot+=comb(n,u)*comb(n-u,w)*pB**u*pA**w*(1-pB-pA)**(n-u-w)
    return tot
for n in (25,100,400): print('strict',n,round(prob_A_gt_B(n),4))
