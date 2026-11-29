import numpy as np
from scipy.optimize import linprog
mu=np.array([0.9,0.8,0.7]); c=np.array([5,2,0.5])
for b in [1,2,3,4,5]:
    r=linprog(-mu,A_ub=[c],b_ub=[b],A_eq=[np.ones(3)],b_eq=[1],bounds=[(0,1)]*3)
    print(b,np.round(r.x,4),round(-r.fun,4))
print('mix C,A at 3:',0.7+(3-0.5)/4.5*0.2)
# per-unit-cost
print('mu/c',mu/c)
# value per 1 fen: reading errors cost: suppose each misread costs 20 fen
for lam in [0.01,0.02,0.05,0.1]:
    print('lam',lam,'net',mu-lam*c)
