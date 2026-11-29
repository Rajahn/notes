import itertools
def joint(pb1,puS,puB,pSb1=0.85,pSb0=0.15):
    J={}
    for b in (0,1):
        pb=pb1 if b else 1-pb1
        for y in 'SB':
            ps=pSb1 if b else pSb0
            py=ps if y=='S' else 1-ps
            pu=puS if y=='S' else puB
            for u in (0,1):
                J[(y,b,u)]=pb*py*(pu if u else 1-pu)
    return J
def cond(J,keys):
    out={}
    for vals in itertools.product((0,1),repeat=len(keys)):
        num=den=0
        for (y,b,u),p in J.items():
            d={'b':b,'u':u}
            if all(d[k]==v for k,v in zip(keys,vals)):
                den+=p; num+=p*(y=='S')
        out[vals]=round(num/den,4)
    return out
for name,J in {'e1':joint(0.5,0.95,0.05),'e2':joint(0.5,0.6,0.4),'e2b':joint(0.4,0.6,0.4)}.items():
    print(name,{tuple(k):cond(J,k) for k in [(),('b',),('u',),('b','u')]})
