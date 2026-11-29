# 8 cases: (a,b,p,y)
cases=[(1,1,0,'S'),(1,1,0,'S'),(1,1,0,'B'),(1,0,0,'B'),(1,0,0,'B'),(1,0,1,'S'),(0,1,0,'O'),(0,0,0,'O')]
def c(y,yh):
    if y==yh: return 0
    if y=='S' and yh=='B': return 3
    return 1
READ={0:0,1:1,2:5}  # a free, b 1, p 5
NAMES='abp'
def trees(free,depth):
    out=[('leaf',)]
    if depth==0: return out
    for j in free:
        sub=trees([k for k in free if k!=j],depth-1)
        for l in sub:
            for r in sub:
                out.append((j,l,r))
    return out
def leaves(t,idx):
    # returns list of (set of case indices, readcost per case)
    def rec(t,s,rc):
        if t[0]=='leaf': return [(s,rc)]
        j,l,r=t
        s0=[i for i in s if cases[i][j]==0]; s1=[i for i in s if cases[i][j]==1]
        return rec(l,s0,rc+READ[j])+rec(r,s1,rc+READ[j])
    return rec(t,idx,0)
def best_label(s,labels='SBO'):
    return min(labels,key=lambda k:sum(c(cases[i][3],k) for i in s))
def objs(t,abst=None):
    L=leaves(t,list(range(8)))
    E=0;R=0;nl=len(L)
    for s,rc in L:
        E+=min(sum(c(cases[i][3],k) for i in s) for k in 'SBO')
        R+=rc*len(s)
    return E,nl,R/8
