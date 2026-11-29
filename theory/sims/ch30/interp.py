from collections import deque
R=range(-30,80)
cands={'x=2':lambda x:x==2,'x<=4':lambda x:x<=4,'even':lambda x:x%2==0,'x!=5':lambda x:x!=5,'x<=2':lambda x:x<=2}
# A: x0=0 & x1=x0+2 ; B: x1=5
for n,I in cands.items():
    AimpI=all(I(x0+2) for x0 in R if x0==0)
    IandB=any(I(x1) and x1==5 for x1 in R)
    print(n,'A->I',AimpI,'I&B sat',IandB)
# predicate abstraction on window
W=list(range(-10,61))
def post(x): return {x+2} if x+2 in W else set()
def run(preds,maxr=8,refine=None):
    preds=list(preds)
    for rnd in range(maxr):
        key=lambda x: tuple(p(x) for _,p in preds)
        blocks={}
        for x in W: blocks.setdefault(key(x),set()).add(x)
        start=key(0); badk={key(5)}
        par={start:None}; q=deque([start]); found=None
        while q:
            u=q.popleft()
            if u in badk: found=u;break
            for v in sorted({key(y) for x in blocks[u] for y in post(x)}):
                if v not in par: par[v]=u; q.append(v)
        names=[n for n,_ in preds]
        if not found: print('  round',rnd,'preds',names,'blocks',len(blocks),'SAFE'); return
        path=[];w=found
        while w is not None: path.append(w); w=par[w]
        path=path[::-1]
        print('  round',rnd,'preds',names,'cex length',len(path)-1)
        if refine is None: return
        preds+=refine(len(path)-1,names)
print('x=2k family')
run([('x=5',lambda x:x==5)],refine=lambda L,names:[(f'x={2*k}',(lambda kk:lambda x:x==kk)(2*k)) for k in range(L+1) if f'x={2*k}' not in names])
print('x<=2k family')
run([('x=5',lambda x:x==5)],refine=lambda L,names:[(f'x<={2*k}',(lambda kk:lambda x:x<=kk)(2*k)) for k in range(L+1) if f'x<={2*k}' not in names])
print('parity')
run([('x=5',lambda x:x==5),('even',lambda x:x%2==0)])
