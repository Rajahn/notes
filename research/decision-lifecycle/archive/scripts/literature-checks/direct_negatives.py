from math import sqrt
pi_M=.29; N=1000; n_plus=290
for K in (2,3,4,5,6):
    p=pi_M**(1/K)
    for nu in (710,1000):
        rhs=p/sqrt(n_plus)+1/sqrt(nu)
        print(K, round(p,3), nu, 'n_minus needed so that PN bound beats PU bound:', round(((1-p)/rhs)**2,1))
# measured precision with imperfect gold
for prec in (.952,.97,.99,1.0):
    for beta in (.01,.02,.05,.10):   # gold misses true M among predicted M
        for alpha in (0,.05,.2):     # gold wrongly calls M when truly not
            print(prec,beta,alpha, round(prec*(1-beta)+(1-prec)*alpha,4), end=' | ')
    print()
