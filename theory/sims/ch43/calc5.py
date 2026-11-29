from math import log, sqrt
def margin(K,V,n,delta=0.05): return sqrt((K*log(V)+log(2*K/delta))/(2*n))
for n in [1000,5000]:
  for K in range(1,200):
    if margin(K,9,n)>0.1:
        print("n=%d: max rounds with margin<=0.1: %d (margin at K: %.4f, at K+1: %.4f)"%(n,K-1,margin(K-1,9,n),margin(K,9,n))); break
