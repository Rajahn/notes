exec(open('e.py').read().split('P=joint')[0])
envs={'e1':joint(0.5,0.95,0.05),'e2':joint(0.5,0.6,0.4),'e2b':joint(0.4,0.6,0.4)}
def cond(J,keys):
    # P(S | values of keys) for each value combo
    out={}
    for vals in itertools.product((0,1),repeat=len(keys)):
        num=den=0
        for (y,b,u),p in J.items():
            d={'b':b,'u':u}
            if all(d[k]==v for k,v in zip(keys,vals)):
                den+=p; num+=p*(y=='S')
        out[vals]=round(num/den,4)
    return out
for name,J in envs.items():
    print(name,{tuple(k):cond(J,k) for k in [(),('b',),('u',),('b','u')]})
