import lib; lib.MINSPLIT[0]=6
from exp import *
from fractions import Fraction as Fr
o=run(3); data=o['data']; n=60
for a,t in o['seq']:
    print('alpha',Fr(a).limit_denominator(1000),'R',Fr(Rsub(t),60),'leaves',len(leaves(t)))
    for nd in internals(t):
        print('   node split',nd.split,'n',len(nd.idx),'R(t)',nd.cost,'R(T_t)',Rsub(nd),'L',len(leaves(nd)),'g',Fr(nd.cost-Rsub(nd),60*(len(leaves(nd))-1)))
