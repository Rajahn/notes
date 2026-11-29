from math import log,sqrt
T,K,delta=50,10,0.05
for b in (200,500,2000,5000):
    eps=sqrt(2*log(2*T*K/delta)/b); print(b,round(log(2*T*K/delta),3),round(eps,4))
# number of accepted moves bound when eta=2eps? 
