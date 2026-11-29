from itertools import combinations
cases=[]  # (b,p,rb,rp)
def add(b,p,n,rb_wrong,rp_wrong):
    for k in range(1,n+1):
        rb = 1-b if k in rb_wrong else b
        rp = 1-p if k in rp_wrong else p
        cases.append((b,p,rb,rp))
add(1,0,40,set(range(1,7)),{6,7})
add(0,1,10,{4},{1,2,3,4})
add(1,1,10,{1,2,3},{2,3,4})
add(0,0,40,{1,2,3,4},{4,5})
def rule(b,p): return 'S' if (b or p) else 'B'
def c(y,yh):
    if y==yh: return 0
    return 3 if (y=='S' and yh=='B') else 1
def total(T):
    s=0;e=0
    for b,p,rb,rp in cases:
        y=rule(b,p)
        xb = b if 'b' in T else rb
        xp = p if 'p' in T else rp
        yh=rule(xb,xp); s+=c(y,yh); e+=(y!=yh)
    return s,e
for T in [(),('b',),('p',),('b','p')]:
    print(T,total(T))
v=lambda T: total(T)[0]
g0=v(()); gb=g0-v(('b',)); gp=g0-v(('p',)); gbp=g0-v(('b','p'))
print('gain b',gb,'gain p',gp,'gain both',gbp,'interaction',gbp-gb-gp)
print('shapley b',0.5*gb+0.5*(gbp-gp),'shapley p',0.5*gp+0.5*(gbp-gb))
# error rates of readers
eb=sum(rb!=b for b,p,rb,rp in cases); ep=sum(rp!=p for b,p,rb,rp in cases)
print('reader b errors',eb,'reader p errors',ep)
# pivotal misreads: misread that flips verdict given other reader's actual output
pb=sum((rb!=b) and rule(rb,rp)!=rule(b,rp) for b,p,rb,rp in cases)
pp=sum((rp!=p) and rule(rb,rp)!=rule(rb,p) for b,p,rb,rp in cases)
print('pivotal misreads b',pb,'p',pp)
