from scipy.stats import beta
# gold: 18/20 correct, Beta(1,1) prior
b=beta(19,3); print('gold mean',19/22, b.ppf(.025),b.ppf(.975))
b=beta(1+45,1+5); print('gold 45/50', 46/52, b.ppf(.025),b.ppf(.975))
# two annotators non-identifiable
def joint(pi,a,b):
    import itertools
    d={}
    for x in itertools.product([1,0],repeat=len(a)):
        p1=pi; p0=1-pi
        for j,xx in enumerate(x):
            p1*= a[j] if xx else 1-a[j]; p0*= b[j] if xx else 1-b[j]
        d[x]=round(p1+p0,6)
    return d
print(joint(.5,[.8,.8],[.2,.2])); print(joint(.5,[.95,.7],[.05,.3]))
# Rogan-Gladen
print((0.22+0.95-1)/(0.9+0.95-1))
# adaptive 2+1 with p=.8
p=.8;q=.2
print('fixed3 err',p**0*0+ q**3+3*q*q*p, 'adaptive err', q*q+2*p*q*q, 'exp labels', 2+2*p*q)
