import itertools
exec(open('ex.py').read().split('names=')[0])
names='abp'
def members(state): return [i for i in range(8) if all(state[j] is None or cases[i][j]==state[j] for j in range(3))]
def leaf(idx):
    return min((sum(c(cases[i][3],l) for i in idx),l) for l in Y)
def solve(lam,use_memo):
    memo={};calls=[0]
    def T(state):
        calls[0]+=1
        if use_memo and state in memo: return memo[state]
        idx=members(state)
        lc,l=leaf(idx); best=(lc+lam,('leaf',l))
        for j in range(3):
            if state[j] is None:
                s0=list(state);s0[j]=0;s1=list(state);s1[j]=1
                s0=tuple(s0);s1=tuple(s1)
                if not members(s0) or not members(s1): continue
                v0,t0=T(s0);v1,t1=T(s1)
                if v0+v1<best[0]-1e-12: best=(v0+v1,(names[j],t0,t1))
        memo[state]=best
        return best
    r=T((None,None,None))
    return r,memo,calls[0]
for lam in [0.5,1]:
    r,memo,calls=solve(lam,True); r2,_,calls2=solve(lam,False)
    print(lam,r,'states',len(memo),'calls memo',calls,'calls nomemo',calls2)
r,memo,_=solve(0.5,True)
def fmt(st): return '('+','.join('*' if v is None else str(v) for v in st)+')'
for st,v in sorted(memo.items(),key=lambda kv:(sum(x is None for x in kv[0]),str(kv[0]))):
    idx=members(st)
    print(fmt(st),[i+1 for i in idx],leaf(idx),v[0],v[1][0] if v[1][0]!='leaf' else 'leaf '+v[1][1])
# root split options at lam .5
