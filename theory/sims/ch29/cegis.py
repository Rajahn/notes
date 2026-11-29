import math, itertools
# Threshold sketch: in_time(h) := h <= tau, tau in 0..120 ; spec: in_time iff h<=48 ; h in 0..120
H = list(range(121)); X = list(range(121)); star=48
spec = lambda h: h<=star
def run(choose, verifier):
    V = list(H); E=[]; rounds=0; trace=[]
    while True:
        tau = choose(V)
        bad = [h for h in X if (h<=tau)!=spec(h)]
        if not bad: return rounds, tau, trace
        h = verifier(bad, tau)
        rounds+=1; trace.append((tau,h))
        V = [t for t in V if (h<=t)==spec(h)]
smallest = lambda V: min(V)
mid = lambda V: V[(len(V)-1)//2]
first = lambda bad,tau: min(bad)
closest = lambda bad,tau: min(bad, key=lambda h: abs(h-tau))
print("smallest+first", run(smallest,first)[0])
print("smallest+closest", run(smallest,closest)[0])
r=run(mid,closest); print("mid+closest", r[0], r[2])
r=run(mid,first); print("mid+first", r[0], r[2])
print("log2 121 =", math.log2(121), math.ceil(math.log2(121)))
# worst over targets for mid+closest
worst=0
for s in H:
    spec = (lambda s: (lambda h: h<=s))(s)
    worst=max(worst, run(mid,closest)[0])
print("worst over targets mid+closest", worst)
worst=0
for s in H:
    spec = (lambda s: (lambda h: h<=s))(s)
    worst=max(worst, run(smallest,closest)[0])
print("worst over targets smallest+closest", worst)

# combined sketch: if h>tau then O else if HOLE(b,p) then S else B ; HOLE in 16 truth tables over (b,p)
# inputs: (h,b,p) h in 0..120
star=48
def ref(h,b,p):
    if h>star: return 'O'
    return 'S' if (b or p) else 'B'
inputs=[(h,b,p) for h in range(121) for b in (0,1) for p in (0,1)]
progs=[(tau,tt) for tau in range(121) for tt in itertools.product((0,1),repeat=4)]
def ev(prog,x):
    tau,tt=prog; h,b,p=x
    if h>tau: return 'O'
    return 'S' if tt[2*b+p] else 'B'
print("|H| combined", len(progs), math.log2(len(progs)))
def cegis(choose, verifier):
    V=list(progs); n=0
    while True:
        c=choose(V)
        bad=[x for x in inputs if (c(x) if callable(c) else ev(c,x))!=ref(*x)]
        if not bad: return n
        x=verifier(bad); n+=1
        V=[q for q in V if ev(q,x)==ref(*x)]
        if not V: return None
# proper smallest-index + first violating
print("proper first-index + first-bad", cegis(lambda V: V[0], lambda bad: bad[0]))
print("proper first-index + last-bad", cegis(lambda V: V[0], lambda bad: bad[-1]))
# improper majority vote
def maj(V):
    def f(x):
        cnt={}
        for q in V: cnt[ev(q,x)]=cnt.get(ev(q,x),0)+1
        return max(sorted(cnt), key=lambda k: cnt[k])
    return f
print("halving majority + first-bad", cegis(maj, lambda bad: bad[0]))
print("halving majority + last-bad", cegis(maj, lambda bad: bad[-1]))
