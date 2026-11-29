from itertools import combinations
y='SSBBBSOO'
F={'a':'11111100','b':'11100010','p':'00000100','r':'10100010','s':'01100001'}
def c(t,p): return 0 if t==p else (3 if (t,p)==('S','B') else 1)
def groups(fs):
    G={}
    for i in range(8): G.setdefault(tuple(F[f][i] for f in fs),[]).append(i+1)
    return list(G.values())
def L(fs,cost):
    tot=0
    for g in groups(fs): tot+=min(sum(cost(y[i-1],l) for i in g) for l in 'SBO')
    return tot
z1=lambda t,p:int(t!=p)
def unsplit(fs): return sum(1 for g in groups(fs) for i,j in combinations(g,2) if y[i-1]!=y[j-1])
for fs in [['a','b'],['a','b','p'],['a','b','p','r'],['a','b','p','r','s']]:
    print(fs,[g for g in groups(fs)],'L01',L(fs,z1),'/8 Lcost',L(fs,c),'/8 unsplit',unsplit(fs))
# M_k construction: for label k, group G: D = label k, Bd = others
for fs in [['a','b']]:
    for g in groups(fs):
        for k in 'SBO':
            D=[i for i in g if y[i-1]==k]; Bd=[i for i in g if y[i-1]!=k]
            if D and Bd: print('k',k,'G',g,'D',D,'Bd',Bd)
# which single predicate in V separates D from Bd exactly
V=['p','r','s']
for g,D,Bd in [([1,2,3],[1,2],[3]),([4,5,6],[6],[4,5])]:
    for v in V:
        vals={F[v][i-1] for i in D}; valsB={F[v][i-1] for i in Bd}
        print(g,v,'D vals',vals,'Bd vals',valsB,'separates' if len(vals)==1 and len(valsB)==1 and vals!=valsB else '')
# r and s
print('r&s on 1,2,3',[int(F['r'][i-1])&int(F['s'][i-1]) for i in [1,2,3]])
