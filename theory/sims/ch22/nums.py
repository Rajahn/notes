from math import *
from itertools import product
from fractions import Fraction as F
from scipy.stats import beta, binom
# cells: (a,b,p,r,s) representative; teacher verdict counts
# training set
train = {
 ('a0',): {'O':78,'S':2},
 ('1','1','r0','s0'): {'S':68,'B':2},
 ('1','1','r0','s1'): {'S':48,'B':2},
 ('1','1','r1','s0'): {'S':28,'B':2},
 ('1','1','r1','s1'): {'B':27,'S':3},
 ('1','0','p1'): {'S':27,'B':3},
 ('1','0','p0'): {'B':106,'S':4},
}
# expand into explicit attributes per cell
def attrs(key):
    if key==('a0',): return dict(a=0,b=None,p=None,r=None,s=None)
    if key[1]=='1': return dict(a=1,b=1,p=None,r=int(key[2][1]),s=int(key[3][1]))
    return dict(a=1,b=0,p=int(key[2][1]),r=None,s=None)
def total(d): return sum(sum(v.values()) for v in d.values())
print('n train',total(train))
def bound(d,feats):
    groups={}
    for k,v in d.items():
        at=attrs(k)
        g=tuple(at[f] for f in feats)
        groups.setdefault(g,{})
        for lab,c in v.items(): groups[g][lab]=groups[g].get(lab,0)+c
    best=sum(max(v.values()) for v in groups.values())
    return best, groups
for feats in [(),('a',),('a','b'),('a','b','p'),('a','b','r'),('a','b','s'),('a','b','p','r'),('a','b','p','s'),('a','b','p','r','s'),('a','b','r','s')]:
    b,g=bound(train,feats); print(feats,b,b/400)
# hidden policy agreement
def ruleA(at):  # route a
    if at['a']==0: return 'O'
    if at['b']==1 and at['r']==1 and at['s']==1: return 'B'
    if at['b']==1: return 'S'
    if at['p']==1: return 'S'
    return 'B'
def ruleB(at):  # route b
    if at['a']==0: return 'O'
    if at['b']==1 or at['p']==1: return 'S'
    return 'B'
def rule甲(at):
    if at['a']==0: return 'O'
    if at['b']==1: return 'S'
    return 'B'
def fid(d,rule): return sum(v.get(rule(attrs(k)),0) for k,v in d.items())
for nm,r in [('A',ruleA),('B',ruleB),('jia',rule甲)]:
    print(nm,'train fid',fid(train,r),fid(train,r)/400)
audit = {
 ('a0',): {'O':39,'S':1},
 ('1','1','r0','s0'): {'S':34,'B':1},
 ('1','1','r0','s1'): {'S':24,'B':1},
 ('1','1','r1','s0'): {'S':14,'B':1},
 ('1','1','r1','s1'): {'B':13,'S':2},
 ('1','0','p1'): {'S':13,'B':2},
 ('1','0','p0'): {'B':53,'S':2},
}
print('n audit',total(audit))
for nm,r in [('A',ruleA),('B',ruleB),('jia',rule甲)]:
    print(nm,'audit fid',fid(audit,r),fid(audit,r)/200)
print('audit bound full', bound(audit,('a','b','p','r','s'))[0])
# sign test discordant 15: 13 vs 2
p=sum(comb(15,j) for j in range(13,16))/2**15; print('sign one-sided',p, 'two-sided',2*p)
# hoeffding
for n,d in [(200,0.05)]:
    print('hoeff one-sided',sqrt(log(1/d)/(2*n)),'two-sided',sqrt(log(2/d)/(2*n)))
# clopper pearson one-sided lower 95% for 190/200, 179/200
for k in [190,179]:
    print(k,'CP lower one-sided 95%',beta.ppf(0.05,k,200-k+1),'two-sided 95%',beta.ppf(0.025,k,200-k+1),beta.ppf(0.975,k+1,200-k))
# ln|H| for all functions of 5 binary facts, 3 labels
print('32 ln3',32*log(3), 'margin', sqrt((32*log(3)+log(1/0.05))/(800)), sqrt((32*log(3)+log(1/0.05))/(2*400)))
# effective cells: the fact space actually only 7 cells
