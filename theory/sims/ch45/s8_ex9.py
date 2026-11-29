from scipy import stats
a=0.05/3
def cp(k,n): return stats.beta.ppf(1-a,k+1,n-k)
base=dict(T=(120,1000),N=(24,1200),D=(3,400))
def tot(T,N,D): return cp(*T)+cp(*N)+cp(*D)
print('base',tot(**base), cp(120,1000),cp(24,1200),cp(3,400))
print('test 3000',tot((360,3000),(24,1200),(3,400)), cp(360,3000))
print('anchor 2000',tot((120,1000),(24,1200),(15,2000)), cp(15,2000))
print('anchor 4000',tot((120,1000),(24,1200),(30,4000)))
print('adj 4800',tot((120,1000),(96,4800),(3,400)), cp(96,4800))
print('test 3000 anchor 2000',tot((360,3000),(24,1200),(15,2000)))
