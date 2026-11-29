exec(open('dp2.py').read().split('for lam in')[0])
def leaves(t): return 1 if t[0]=='leaf' else leaves(t[1])+leaves(t[2])
for lam in [0.1,0.3,0.5,0.7,0.9,0.99,1.0,1.01,1.5,1.99,2.0,2.01,3,5]:
    (v,t),_,_=solve(lam,False)
    print(lam,round(v,3),leaves(t),round(v-lam*leaves(t),3),t)
# B&B lam .5
src=open('bb.py').read().replace('lam=1.2','lam=0.5')
exec(src)
# big-O check
print([n for n in range(1,30) if 3*n*n+5*n+7>4*n*n])
