from base import *
S=frozenset(range(1,9))
for lam in [0.25,0.3,0.4,0.5,0.6,0.75,0.8,1.0,1.2,1.5,2]:
    print(lam,[round(V(S,d,lam)[0],3) for d in range(4)], [V(S,d,lam)[1] for d in range(4)])
print('coll all',coll(S), 'coll ab',coll(S,('a','b')))
