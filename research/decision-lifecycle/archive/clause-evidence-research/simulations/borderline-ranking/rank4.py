"""Which rule should rank the tickets the present program leaves out? (synthetic)
Facts are ANDed inside a clause; two clauses share two facts. Sources read a fact with errors of three kinds:
chance per read, a blind spot per (ticket, fact, source), a look-alike per (ticket, fact) that fools every source. Labels: reference with noise."""
import sys, numpy as np
seed, runs = int(sys.argv[1]), int(sys.argv[2])
S = int(sys.argv[3])          # sources per fact
R = int(sys.argv[4])          # rereads per source
BLIND, ALIKE, NOISE, SILENT = (float(a) for a in sys.argv[5:9]); n = int(sys.argv[9]); BAD, HARD = float(sys.argv[10]), float(sys.argv[11]); PRI = [float(a) for a in sys.argv[12].split(',')]
rng = np.random.default_rng(seed)
CL = [[0, 1, 2, 3], [0, 1, 4, 5]]; K = 6
def world(n):
    which = rng.random(n) < .65
    m = rng.random(n) < .33
    z = rng.random((n, K)) < np.array(PRI)
    for i in range(n):
        c = CL[0] if which[i] else CL[1]
        if m[i]: z[i, c] = True
    truth = np.array([[z[:, c].all(1) for c in CL]])[0].any(0)
    acc = rng.uniform(.80, .97, (K, S)); fp = rng.uniform(.03, .22, (K, S))
    alike = (rng.random((n, K)) < ALIKE) & ~z
    bad = rng.random((K, S)) < BAD; bad[:, 0] = False; mid = (acc + fp) / 2; acc = np.where(bad, mid, acc); fp = np.where(bad, mid, fp); fp = np.clip(fp * HARD, 0, .9)
    st = np.zeros((n, K, S), int)    # 0 silent, 1 yes, 2 no, 3 mixed
    first = np.zeros((n, K, S), int)
    for k in range(K):
        for s in range(S):
            blind = rng.random(n) < BLIND
            base = np.where(blind, ~z[:, k], z[:, k]) | alike[:, k]
            p = np.where(base, acc[k, s], fp[k, s])
            reads = rng.random((R, n)) < p; known = rng.random((R, n)) >= SILENT
            y, no = (reads & known).any(0), (~reads & known).any(0)
            st[:, k, s] = np.where(y & no, 3, np.where(y, 1, np.where(no, 2, 0)))
            first[:, k, s] = np.where(known[0], np.where(reads[0], 1, 2), 0)
    return truth, z, st, first
def holds(st): return ((st == 1).any(2)) & ~((st == 2).any(2))
def lr_from(st, a, b, k, s, sm=1.0):
    t = np.zeros(4)
    na, nb = np.bincount(st[a, k, s], minlength=4)[1:] + sm, np.bincount(st[b, k, s], minlength=4)[1:] + sm
    t[1:] = np.log(na / na.sum()) - np.log(nb / nb.sum()); return t
def cond_lr(st, m, k, c):
    h = holds(st); o = np.ones(len(m), bool)
    for g in c:
        if g != k: o &= h[:, g]
    return [lr_from(st, m & o, ~m & o, k, s) for s in range(S)], (m & o).sum(), (~m & o).sum()
def fact_ev(st, tab): return np.stack([sum(tab[k][s][st[:, k, s]] for s in range(S)) for k in range(K)], 1)
def em(st, m, iters=60):
    # clause of an M ticket: soft; non-M: no clause complete. enumerate 2^K
    P = np.array([[(p >> k) & 1 for k in range(K)] for p in range(2 ** K)], bool)
    full = np.array([P[:, c].all(1) for c in CL]).any(0)
    f1 = np.full((K, S, 4), 1.); f0 = np.full((K, S, 4), 1.)
    for k in range(K):
        for s in range(S):
            f1[k, s] = np.bincount(st[m, k, s], minlength=4) + 1.; f0[k, s] = np.bincount(st[~m, k, s], minlength=4) + 1.
    f1[..., 0] = f0[..., 0] = 0
    f1 /= f1.sum(2, keepdims=True); f0 /= f0.sum(2, keepdims=True)
    pm = full / full.sum(); pn = ~full / (~full).sum()
    for _ in range(iters):
        l1, l0 = np.log(np.where(f1 > 0, f1, 1)), np.log(np.where(f0 > 0, f0, 1))
        a = np.stack([sum(l1[k, s][st[:, k, s]] for s in range(S)) for k in range(K)], 1); b = np.stack([sum(l0[k, s][st[:, k, s]] for s in range(S)) for k in range(K)], 1)
        ll = a @ P.T + b @ (~P).T; ll += np.where(m[:, None], np.log(pm + 1e-12)[None], np.log(pn + 1e-12)[None])
        w = np.exp(ll - ll.max(1, keepdims=True)); w /= w.sum(1, keepdims=True); q = w @ P
        for k in range(K):
            for s in range(S):
                for v in (1, 2, 3):
                    hit = st[:, k, s] == v; f1[k, s, v] = q[hit, k].sum() + 1; f0[k, s, v] = (1 - q[hit, k]).sum() + 1
        f1[..., 0] = f0[..., 0] = 0; f1 /= f1.sum(2, keepdims=True); f0 /= f0.sum(2, keepdims=True)
        pm = w[m].sum(0) + .01; pm[~full] = 0; pm /= pm.sum(); pn = w[~m].sum(0) + .01; pn[full] = 0; pn /= pn.sum()
    l1, l0 = np.log(np.where(f1 > 0, f1, 1)), np.log(np.where(f0 > 0, f0, 1)); pi = m.mean()
    def post(st):
        a = np.stack([sum(l1[k, s][st[:, k, s]] for s in range(S)) for k in range(K)], 1); b = np.stack([sum(l0[k, s][st[:, k, s]] for s in range(S)) for k in range(K)], 1)
        ll = a @ P.T + b @ (~P).T; g = np.exp(ll - ll.max(1, keepdims=True)); num = (g * (pi * pm)[None]).sum(1); den = num + (g * ((1 - pi) * pn)[None]).sum(1); return num / den
    return (l1 - l0), post
def none_complete(p):
    """P(no clause has all its facts) for independent facts, by inclusion and exclusion."""
    a, b, u = p[:, CL[0]].prod(1), p[:, CL[1]].prod(1), p[:, sorted(set(CL[0] + CL[1]))].prod(1); return 1 - a - b + u
def em2(st, m, iters=60):
    f1 = np.ones((K, S, 4)); f0 = np.ones((K, S, 4)); pi = np.array([[.5] * K, [.9] * K])
    for k in range(K):
        for s in range(S): f1[k, s] = np.bincount(st[m, k, s], minlength=4) + 1.; f0[k, s] = np.bincount(st[~m, k, s], minlength=4) + 1.
    f1[..., 0] = f0[..., 0] = 0; f1 /= f1.sum(2, keepdims=True); f0 /= f0.sum(2, keepdims=True)
    for it in range(iters):
        l = np.where(f1 > 0, np.log(np.where(f1 > 0, f1, 1)) - np.log(np.where(f0 > 0, f0, 1)), 0)
        ev = np.stack([sum(l[k, s][st[:, k, s]] for s in range(S)) for k in range(K)], 1); pr = pi[m.astype(int)]
        p = 1 / (1 + (1 - pr) / pr * np.exp(-ev)); n0 = none_complete(p); q = np.zeros_like(p)
        for k in range(K):
            one = p.copy(); one[:, k] = 1; j = p[:, k] * none_complete(one); q[:, k] = np.where(m, (p[:, k] - j) / np.maximum(1 - n0, 1e-12), j / np.maximum(n0, 1e-12))
        for k in range(K):
            for s in range(S):
                for v in (1, 2, 3): hit = st[:, k, s] == v; f1[k, s, v] = q[hit, k].sum() + 1; f0[k, s, v] = (1 - q[hit, k]).sum() + 1
        f1[..., 0] = f0[..., 0] = 0; f1 /= f1.sum(2, keepdims=True); f0 /= f0.sum(2, keepdims=True)
        # priors of the unconditioned independent facts: keep the conditional mean as the working prior
        pi = np.clip(np.array([q[~m].mean(0), q[m].mean(0)]), .02, .98)
    return np.where(f1 > 0, np.log(np.where(f1 > 0, f1, 1)) - np.log(np.where(f0 > 0, f0, 1)), 0)
def em3(st, m, eps, iters=60):
    """One population: facts independent, M iff some clause is complete, the label wrong with chance eps."""
    f1 = np.ones((K, S, 4)); f0 = np.ones((K, S, 4)); pi = np.full(K, .7)
    for k in range(K):
        for s in range(S): f1[k, s] = np.bincount(st[m, k, s], minlength=4) + 1.; f0[k, s] = np.bincount(st[~m, k, s], minlength=4) + 1.
    f1[..., 0] = f0[..., 0] = 0; f1 /= f1.sum(2, keepdims=True); f0 /= f0.sum(2, keepdims=True)
    def facts(st):
        l = np.where(f1 > 0, np.log(np.where(f1 > 0, f1, 1)) - np.log(np.where(f0 > 0, f0, 1)), 0)
        ev = np.stack([sum(l[k, s][st[:, k, s]] for s in range(S)) for k in range(K)], 1); return 1 / (1 + (1 - pi) / pi * np.exp(-ev))
    for it in range(iters):
        p = facts(st); n0 = none_complete(p); wn, wc = np.where(m, eps, 1 - eps), np.where(m, 1 - eps, eps); den = np.maximum(wn * n0 + wc * (1 - n0), 1e-12); q = np.zeros_like(p)
        for k in range(K):
            one = p.copy(); one[:, k] = 1; j = p[:, k] * none_complete(one); q[:, k] = (wn * j + wc * (p[:, k] - j)) / den
        for k in range(K):
            for s in range(S):
                for v in (1, 2, 3): hit = st[:, k, s] == v; f1[k, s, v] = q[hit, k].sum() + 1; f0[k, s, v] = (1 - q[hit, k]).sum() + 1
        f1[..., 0] = f0[..., 0] = 0; f1 /= f1.sum(2, keepdims=True); f0 /= f0.sum(2, keepdims=True); pi = np.clip(q.mean(0), .02, .98)
    return facts
def lexmin(ev, sgn=1):   # best clause by its sorted-ascending fact evidence
    best = None
    for c in CL:
        e = np.sort(ev[:, c], 1); v = e[:, 0] * 1e6 + e[:, 1] * 1e3 + e[:, 2] + e[:, 3] * 1e-3
        best = v if best is None else np.maximum(best, v)
    return best
def total(ev): return np.maximum(ev[:, CL[0]].sum(1), ev[:, CL[1]].sum(1))
res = {}
def add(name, sc, pool, truth, nn):
    s = np.where(pool, sc + 1e-9 * rng.random(len(sc)), -np.inf); o = np.argsort(-s)
    res.setdefault(name, []).append([truth[o[:20]].mean(), truth[o[:60]].mean(), truth[o[:100]].mean()])
lab = []
for r in range(runs):
    truth, z, st, first = world(n)
    ref = np.where(rng.random(n) < NOISE, ~truth, truth)
    prim = np.array([(first[:, c, 0] == 1).all(1) for c in CL]).any(0)     # today's program: first reading of the first source of every fact says yes
    pool = ~prim; fold = rng.integers(0, 5, n)
    sc = {k: np.zeros(n) for k in ("cond", "em", "em2", "empost", "marg", "add", "mvote", "p0", "p5", "m0", "p20")}
    for f in range(5):
        tr, te = fold != f, fold == f; s1, m1 = st[tr], ref[tr]
        # one-step tables
        tab = []
        for k in range(K):
            best = None
            for c in CL:
                if k in c:
                    t, a, b = cond_lr(s1, m1, k, c)
                    if best is None or min(a, b) > best[1]: best = (t, min(a, b))
            tab.append(best[0])
        sc["cond"][te] = lexmin(fact_ev(st[te], tab))
        l, post = em(s1, m1); tab = [[l[k, s] for s in range(S)] for k in range(K)]
        for t in tab:
            for s in range(S): t[s][0] = 0
        sc["em"][te] = lexmin(fact_ev(st[te], tab)); sc["empost"][te] = post(st[te])
        for key, eps in (("p0", 0.), ("p5", .05), ("p20", .20)):
            pf = em3(s1, m1, eps)(st[te]); sc[key][te] = 1 - none_complete(pf)
            if key == "p0": sc["m0"][te] = np.maximum(pf[:, CL[0]].min(1), pf[:, CL[1]].min(1))
        l2 = em2(s1, m1); sc['em2'][te] = lexmin(fact_ev(st[te], [[l2[k, s] for s in range(S)] for k in range(K)]))
        tab = [[lr_from(s1, m1, ~m1, k, s) for s in range(S)] for k in range(K)]
        ev = fact_ev(st[te], tab); sc["marg"][te] = lexmin(ev); sc["add"][te] = total(ev)
    votes = (st == 1).sum(2) - (st == 2).sum(2); sc["mvote"] = lexmin(votes.astype(float))
    lab.append((prim.mean(), truth[prim].mean(), (prim & truth).sum() / truth.sum(), (pool & truth).sum()))
    for k, name in (("mvote", "votes, weakest fact"), ("marg", "M-vs-rest tables, weakest fact"), ("cond", "tables where the other facts hold, weakest"), ("em", "EM tables, weakest fact"), ("em2", "factorised EM tables, weakest fact"), ("p0", "PRODUCT: chance a clause is complete"), ("p5", "  same, labels wrong 5%"), ("p20", "  same, labels wrong 20%"), ("m0", "  same model, weakest fact's chance"), ("empost", "EM posterior of M"), ("add", "add everything up (control)")): add(name, sc[k], pool, truth, None)
    add("true facts known (ceiling)", truth.astype(float), pool, truth, None)
l = np.array(lab).mean(0)
print(f"sources {S} x{R} reads, blind {BLIND}, look-alike {ALIKE}, label noise {NOISE}, silent {SILENT}, useless sources {BAD}, false-yes x{HARD}, n {n}, runs {runs}: today hits {l[0]:.2f}, right {l[1]:.2f}, recall {l[2]:.2f}, M left out {l[3]:.0f}")
for k, v in res.items():
    v = np.array(v); print("  %-44s M among strongest 20/60/100: %.2f %.2f %.2f  (se %.3f)" % (k, *v.mean(0), v[:, 1].std() / np.sqrt(len(v))))
