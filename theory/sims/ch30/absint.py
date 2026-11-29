# 30.2 interval analysis examples
INF=10**9
def join(a,b): return (min(a[0],b[0]),max(a[1],b[1]))
def meet(a,b):
    l,u=max(a[0],b[0]),min(a[1],b[1]); return None if l>u else (l,u)
# loop: h=0; while h<48: h+=12
A=(0,0); it=[A]
while True:
    g=meet(A,(-INF,47))
    nxt=join((0,0),(g[0]+12,g[1]+12)) if g else (0,0)
    it.append(nxt)
    if nxt==A: break
    A=nxt
print('head iterates',it)
print('exit',meet(A,(48,INF)))
# concrete
h=0;R={0}
while h<48: h+=12; R.add(h)
print('concrete head',sorted(R),'exit',h)
# soundness check: concrete reach subset of gamma
print(all(A[0]<=v<=A[1] for v in R))
# without guard: grows forever
B=(0,0)
for k in range(5): B=join((0,0),(B[0]+12,B[1]+12)); print('noguard',B)
# branch example
t=(0,120)
then_t=meet(t,(-INF,48)); else_t=meet(t,(49,INF))
d_then=(48-then_t[1],48-then_t[0]); d_else=(48-else_t[1],48-else_t[0])
print('then t',then_t,'d',d_then,'k=1'); print('else t',else_t,'d',d_else,'k=0')
print('join t',join(then_t,else_t),'k',(0,1),'d',join(d_then,d_else))
# concrete check of assertion k==1 -> d>=0
ok=all(((1 if tt<=48 else 0)==0) or (48-tt>=0) for tt in range(0,121)); print('assert holds concretely',ok)
# galois closure with phi=(a,b)
a=[1,1,1,1,1,1,0,0]; b=[1,1,1,0,0,0,1,0]
phi=lambda i:(a[i-1],b[i-1])
def ga(X):
    Z={phi(i) for i in X}; return sorted(i for i in range(1,9) if phi(i) in Z)
print('ga{6}',ga({6}),'ga{1,7}',ga({1,7}),'ga{3,6}',ga({3,6}))
