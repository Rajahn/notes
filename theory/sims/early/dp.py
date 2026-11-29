import itertools
exec(open('ex.py').read().split('names=')[0])
names='abp'
def leaf(idx,cost=c):
    if not idx: return 0,'-'
    return min((sum(cost(cases[i][3],l) for i in idx),l) for l in Y)
calls=0
memo={}
def T(state,lam,cost=c):
    # state: tuple of None/0/1 per predicate
    global calls
    key=(state,lam)
    calls+=1
    if key in memo: return memo[key]
    idx=[i for i in range(8) if all(state[j] is None or cases[i][j]==state[j] for j in range(3))]
    lc,l=leaf(idx,cost)
    best=(lc+lam,('leaf',l))
    if len(idx)>0:
      for j in range(3):
        if state[j] is None:
            s0=list(state);s0[j]=0;s1=list(state);s1[j]=1
            v0,t0=T(tuple(s0),lam,cost);v1,t1=T(tuple(s1),lam,cost)
            if v0+v1<best[0]: best=(v0+v1,(names[j],t0,t1))
    memo[key]=best
    return best
for lam in [0.5,1,1.5,2]:
    memo.clear(); calls=0
    print(lam,T((None,None,None),lam),'states',len(memo),'calls',calls)
# print subproblem values for lam=1
memo.clear()
T((None,None,None),1)
for k,v in sorted(memo.items(),key=lambda kv: str(kv[0])):
    st=k[0]
    idx=[i+1 for i in range(8) if all(st[j] is None or cases[i][j]==st[j] for j in range(3))]
    print(st,idx,leaf([i-1 for i in idx]),v[0],v[1] if v[1][0]=='leaf' else v[1][0])
