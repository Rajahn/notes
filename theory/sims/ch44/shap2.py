cases=[]
def add(b,p,n,rbw,rpw):
    for k in range(1,n+1):
        cases.append((b,p,1-b if k in rbw else b,1-p if k in rpw else p))
add(1,1,10,{1,2,3},{1,2,4})   # both:1,2 ; b only:3 ; p only:4
add(0,0,40,{1,2,3,4},{1,5})   # both:1 ; b only 2,3,4 ; p only 5
add(1,0,40,set(range(1,7)),set())
add(0,1,10,set(),{1,2,3,4})
rule=lambda b,p:'S' if (b or p) else 'B'
c=lambda y,yh:0 if y==yh else (3 if (y=='S' and yh=='B') else 1)
def v(T):
    s=e=0
    for b,p,rb,rp in cases:
        y=rule(b,p); yh=rule(b if 'b' in T else rb, p if 'p' in T else rp)
        s+=c(y,yh); e+=(y!=yh)
    return s,e
for T in ['', 'b','p','bp']: print(repr(T),v(T))
V=lambda T:v(T)[0]
gb=V('')-V('b'); gp=V('')-V('p'); g=V('')-V('bp')
print(gb,gp,g,'inter',g-gb-gp,'shap',gb+(g-gb-gp)/2,gp+(g-gb-gp)/2)
print('errs b',sum(rb!=b for b,p,rb,rp in cases),'errs p',sum(rp!=p for b,p,rb,rp in cases))
print('avg cost per case', V('')/100)
