from math import log,sqrt,ceil
# ex 44.4
def f(s,eps,rho):
    return (s*eps+(1-s)*eps*rho)/(s+(1-s)*((1-eps)*(1-rho)+eps*rho))
print('ex4', round(f(0.5,0.2,0.05),4), round(0.2*0.05/(0.8*0.95+0.2*0.05),4), 'keep',0.5+0.5*(0.8*0.95+0.2*0.05))
# ex 44.5
C,T,K,d,b=3,20,5,0.05,1000
print('ex5 eps',round(C*sqrt(2*log(2*T*K/d)/b),4), log(2*T*K/d))
# min b for eps<=0.05 with C=1, T=50,K=10
L=log(2*50*10/0.05); print('ex5 b', ceil(2*L/0.05**2), L)
# ex 44.7
print('ex7', 0.95*0.208+0.05*0.3)
# ex 44.8: (1,1) both misread on 4 cases
cases=[]
def add(bb,p,n,rbw,rpw):
    for k in range(1,n+1):
        cases.append((bb,p,1-bb if k in rbw else bb,1-p if k in rpw else p))
add(1,1,10,{1,2,3,4,5},{1,2,3,4,6})
add(0,0,40,{1,2,3,4},{1,5})
add(1,0,40,set(range(1,7)),set())
add(0,1,10,set(),{1,2,3,4})
rule=lambda b,p:'S' if (b or p) else 'B'
c=lambda y,yh:0 if y==yh else (3 if (y=='S' and yh=='B') else 1)
def v(T):
    return sum(c(rule(b,p), rule(b if 'b' in T else rb, p if 'p' in T else rp)) for b,p,rb,rp in cases)
V0,Vb,Vp,Vbp=v(''),v('b'),v('p'),v('bp')
gb,gp,g=V0-Vb,V0-Vp,V0-Vbp
print('ex8',V0,Vb,Vp,Vbp,gb,gp,g,'inter',g-gb-gp,'shap',gb+(g-gb-gp)/2,gp+(g-gb-gp)/2)
