from fractions import Fraction as F
from itertools import product
Pb=F(1,2); Pp=F(1,6)
dist={(b,p):(Pb if b else 1-Pb)*(Pp if p else 1-Pp) for b,p in product([0,1],repeat=2)}
g=lambda b,p:int(b or p)
# low-level "tone" model: output = tone(x) = g(b(x),p(x)); ignores reader outputs
def iia(J):
    acc=0
    for (b,p),w in dist.items():
        for (b2,p2),w2 in dist.items():
            hb=b2 if 'b' in J else b; hp=p2 if 'p' in J else p
            high=g(hb,hp); low=g(b,p)
            acc+=w*w2*(high==low)
    return acc
for J in [[],['b'],['p'],['b','p']]:
    a=iia(J); print(J,a,float(a))
# rule reading hard facts: low = g(hb,hp) always -> 1
