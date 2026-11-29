import numpy as np
from scipy import stats
print('--- contamination')
lam=0.3;A0=0.70;A1=0.95;s=0.8;sp=0.95
print('overall',(1-lam)*A0+lam*A1)
c=lam*(1-s)/(lam*(1-s)+(1-lam)*sp); print('share contaminated among flagged clean',c,'clean-subset acc',A0+c*(A1-A0))
print('flagged frac', lam*s+(1-lam)*(1-sp))
c1=lam*s/(lam*s+(1-lam)*(1-sp)); print('share contam among flagged',c1,'flagged acc',A0+c1*(A1-A0))
print('--- self evaluation, binary')
A=0.85; ar=0.90
print('indep agreement',A*ar+(1-A)*(1-ar),'diff',(1-ar)*(1-2*A))
# correlated: when h wrong, r wrong w.p. q (and in binary agrees); when h right, r wrong w.p. w s.t. overall r acc = 0.9
q=0.6; w=((1-ar)-(1-A)*q)/A
print('w',w,'agreement',A*(1-w)+(1-A)*q,'diff', (1-A)*q - A*w)
# same model: r=h
