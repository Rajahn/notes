exec(open('part5.py').read().split('# bootstrap')[0])
d=0.3
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    agree=[c for c in X if len(set(f_eval(f,c) for f in R))==1]
    h0=named['b|p']
    for name,D,Ds in (('P',Pc,Ps),('Q',Q,Qs)):
        cov=sum(D.get(c,0) for c in agree)
        er=sum(D.get(c,0)*((1-Ds[c]) if f_eval(h0,c)=='S' else Ds[c]) for c in agree)
        print(eps,name,'cov',round(cov,4),'selrisk',round(er/cov,4),'total',round(er+d*(1-cov),4))
four=[named[k] for k in ['b|p','b|q','b|p|q','b|(p&q)']]
print('avg Q risk of 4', sum(risk(f,Q,Qs) for f in four)/4)
# 8-case (a,b,p) with a=0->O constraint: free cells
cases=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
import itertools
cells=list(itertools.product([0,1],repeat=3))
cnt=0;cntc=0
for lab in itertools.product('SBO',repeat=8):
    f=dict(zip(cells,lab))
    e=sum(f[c[:3]]!=c[3] for c in cases)
    if e==1:
        cnt+=1
        if all(f[c]=='O' for c in cells if c[0]==0): cntc+=1
print('8-case abp min-error funcs',cnt,'with a=0->O',cntc)
# pattern ratio
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    obs=[c for c in X if c in counts]
    pats=set(tuple(f_eval(f,c) for c in obs) for f in R); print('patterns',eps,len(pats),'/',2**len(obs))
