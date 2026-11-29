exec(open('g.py').read().split('for name')[0])
for name,J in {'e1':joint(0.5,0.95,0.05),'e3':joint(0.4,0.95,0.05)}.items():
    print(name,{tuple(k):cond(J,k) for k in [(),('b',),('u',),('b','u')]})
