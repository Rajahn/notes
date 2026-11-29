exec(open('part2.py').read())
from fractions import Fraction as F
def eorig(f): return F(sum(f_eval(f,x)!=y for x,y in data),n)
def eswitch(f,j):
    s=0
    for i,(xi,yi) in enumerate(data):
        for k,(xk,yk) in enumerate(data):
            if i==k: continue
            z=list(xi); z[j]=xk[j]
            s+= f_eval(f,tuple(z))!=yi
    return F(s,n*(n-1))
fnames={v:k for k,v in named.items()}
res={}
for f in funcs:
    if E[f]<=emin+2:
        eo=eorig(f); es=[eswitch(f,j) for j in range(3)]
        res[f]=(eo,es,[e/eo for e in es])
for eps in (0,1,2):
    R=[f for f in funcs if E[f]<=emin+eps]
    for j,nmj in enumerate('bpq'):
        vals=[res[f][2][j] for f in R]
        print(f"eps{eps} {nmj}: MR range [{float(min(vals)):.3f},{float(max(vals)):.3f}]  diff range [{float(min(res[f][1][j]-res[f][0] for f in R)):.4f},{float(max(res[f][1][j]-res[f][0] for f in R)):.4f}]")
    print(" distinct VI vectors", len(set(tuple(round(float(v),3) for v in res[f][2]) for f in R)))
for f in funcs:
    if E[f]<=emin+2:
        eo,es,mr=res[f]
        print(''.join(f), fnames.get(f,''), E[f], minleaf[f], 'eo',eo,'es',[str(e) for e in es],'MR',[round(float(m),3) for m in mr])
