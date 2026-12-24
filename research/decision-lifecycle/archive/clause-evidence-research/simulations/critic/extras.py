"""Red team, remaining checks. Synthetic except the three real aggregate counts in s1 (from BENCHMARK_REVIEW.md)."""
import sys
import numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'round-3'))
LAM = np.linspace(.004, .0485, 12)

def s1():
    def ev(m, n, u):
        w = m * np.log1p(LAM) + n * np.log1p(-20 * LAM) + u * np.log1p(-2 * LAM); a = w.max(); return np.exp(a + np.log(np.exp(w - a).mean()))
    print("[s1] the design's own release test (needs >= 20) on the real frozen counts, all hits in ONE band")
    for nm, c in (("774 holdout tickets 71/0/7", (71, 0, 7)), ("308 holdout 31/0/1", (31, 0, 1)), ("45 full-evidence 12/1/1", (12, 1, 1))): print(f"   {nm:28s} evidence {ev(*c):6.2f}  payoff {c[0]-20*c[1]-2*c[2]:+d}")
    k = 1
    while ev(k, 0, 0) < 20: k += 1
    j = 1
    while ev(j * 71 / 78, 0, j * 7 / 78) < 20: j += 1
    print(f"   hits needed with no bad hit at all: {k}; with today's 9% U and still zero N: {j}; 95% upper bound on the N share after 0 of 78: {1 - .05 ** (1 / 78):.3f}")

def s2():
    from world import draw, PATTERNS, ALL_TRUE, K
    rng = np.random.default_rng(3); acc = {}
    for _ in range(40):
        d = rng.uniform(1.8, 2.8, (K, 4)); thr = d * rng.uniform(.55, .85, (K, 4)); pat, y, isn = draw(rng, 150000, d, thr); z = PATTERNS[pat]; c = y.sum(2)
        t = lambda v: np.stack([np.bincount(c[z[:, k] == v, k], minlength=5) + .5 for k in range(K)])
        a, b = t(1), t(0); lr = np.log(a / a.sum(1, keepdims=True)) - np.log(b / b.sum(1, keepdims=True)); L = np.stack([lr[k][c[:, k]] for k in range(K)], 1)
        s = L.min(1); near = (L < s[:, None] + np.log(2)).sum(1); m = pat == ALL_TRUE
        for q in (1, 2, 3):
            h = (s >= np.log(15)) & (s < np.log(60)) & (near == q); acc.setdefault(q, []).append((h.sum(), (h & ~m).sum(), s[h].sum()))
    print("[s2] same weakest-fact strength (LR 15-60), different number of facts that weak")
    for q, v in acc.items(): v = np.array(v, float).sum(0); print(f"   {q} fact(s) that weak: tickets {v[0]:.0f}, mean LR of weakest {np.exp(v[2]/v[0]):.0f}, true non-M share {v[1]/v[0]:.3f}")

def s3():
    rng = np.random.default_rng(4); G = np.log1p(LAM[None] * np.array([1., -20., -2.])[:, None])
    print("[s3] some tickets are arguable for EVERY reader (each reader 50/50); other hits: N 0.5%, U 1%; flagged hits reread twice, majority")
    for q in (0., .05, .10, .20, .42):
        t = rng.choice(3, (300, 1200), p=[.985, .005, .01]); arg = rng.random(t.shape) < q
        def read(): return np.where(arg, np.where(rng.random(t.shape) < .5, np.where(rng.random(t.shape) < .5, 1, 2), 0), t)
        o1 = read(); a, b = read(), read(); o2 = np.where((o1 != 0) & ~(((a != 0).astype(int) + (b != 0)) >= 1), 0, o1); r = []
        for o in (o1, o2):
            w = np.cumsum(G[o], 1); mx = w.max(2, keepdims=True); e = mx[..., 0] + np.log(np.exp(w - mx).mean(2)); hit = e >= np.log(20); f = np.where(hit.any(1), hit.argmax(1) + 1, 10 ** 9)
            r += [(f <= 400).mean(), (f <= 1200).mean(), (o != 0).mean()]
        print(f"   arguable {q:.0%}: one reader proven by 400/1200 hits {r[0]:.2f}/{r[1]:.2f} (non-M share seen {r[2]:.3f}) | flagged reread {r[3]:.2f}/{r[4]:.2f} (seen {r[5]:.3f})")

def s6():
    import acs_fn as A
    print("[s6] claim C at a target that pays; 1,000 labels, 1,000 new tickets")
    for alpha in (.0476, .02, .01):
        A.ALPHA = alpha; rng = np.random.default_rng(6); A.rng = rng; R = {}
        for _ in range(60):
            d = np.zeros(A.P); d[:A.GOOD] = rng.uniform(.5, .95, A.GOOD); X, y = A.new_batch(d, 1000); Xt, yt = A.new_batch(d, 1000); op = np.zeros(1000, bool); op[:100] = True
            sel, _s = A.mask_run(X, y, Xt, op); thr, _k = A.picks((X @ d)[y == 0], Xt @ d, 1000, 1000)
            for nm, h in (("masked", sel), ("best possible weights", Xt @ d >= thr)): R.setdefault(nm, []).append(((h & (yt == 1)).sum() / yt.sum(), h.any(), (h & (yt == 1)).sum() - 20 * (h & (yt == 0)).sum()))
        print(f"   target {alpha:.3f}: " + " | ".join(f"{nm}: recall {np.mean([v[0] for v in V]):.3f}, releases in {np.mean([v[1] for v in V]):.2f} of runs, payoff {np.mean([v[2] for v in V]):+.0f}" for nm, V in R.items()))

def best(score, m, isn, base):
    o = np.argsort(-score, kind="stable"); g = np.where(m[o], 1., np.where(isn[o], -20., -2.)); c = np.cumsum(g); return max(0, c.max()) / base * 1000

def s4(variants, runs):
    for var in variants:
        rng = np.random.default_rng(8); out = {}; skipped = 0; multi = var == "several clauses"; K = 6 if multi else 4; ms = []
        def draw(n, d, w, rate):
            m = rng.random(n) < .29; nf = rng.choice([1, 2, 3], n, p=[.65, .25, .10]); J = 3 if multi else 4
            rank = np.argsort(np.argsort(-(rng.random((n, J)) ** (1 / w[None])), 1), 1); brk = (rank < nf[:, None]) & ~m[:, None]; r = np.zeros(n, int); ix = np.arange(n)
            if multi:
                r = rng.choice(4, n, p=rate); z = (rng.random((n, 6)) < .10).astype(int); z[:, 0] = ~brk[:, 0]; z[:, 1] = ~brk[:, 1]; z[ix, 2 + r] = ~brk[:, 2]
                full = (z[:, 0] == 1) & (z[:, 1] == 1) & z[:, 2:].any(1) & ~m; z[np.where(full)[0], 2:] = 0
            else: z = (~brk).astype(int)
            return m, z, np.sqrt(.9) * rng.standard_normal((n, K)) + np.sqrt(.1) * rng.standard_normal((n, 1)), (rng.random(n) < .55) & ~m, r
        clause = lambda L: np.minimum(np.minimum(L[:, [0]], L[:, [1]]), L[:, 2:])
        score = (lambda L: clause(L).max(1)) if multi else (lambda L: L.min(1))
        for _ in range(runs):
            d = rng.uniform(1.8, 3.4, K); w = rng.dirichlet(np.full(3 if multi else 4, 1.2)) * .94 + .015; rate = rng.dirichlet(np.full(4, 2.)); shift = rng.normal(0, 1.25, K) if var == "tables off by sd 1.25" else np.zeros(K)
            delta = rng.uniform(0, 2, K) if var == "improvability differs, U(0,2)" else np.where(rng.random(K) < .41, 0., 1.) if var == "41% of facts input-limited" else np.ones(K)
            llr = lambda z, e, dd: dd * (z * dd + e) - dd ** 2 / 2 + shift
            M, Z, E, I, Rr = draw(40000, d, w, rate); L0 = llr(Z, E, d); base = best(score(L0), M, I, len(M))
            gain = np.array([best(score(llr(Z, E, d + np.eye(K)[k] * delta[k])), M, I, len(M)) - base for k in range(K)]); top = gain.max()
            if top < 3: skipped += 1; continue
            m, z, e, i, r = draw(1000, d, w, rate); L = llr(z, e, d); s = score(L); cut = np.sort(s[~m])[::-1][2]; miss = m & (s <= cut)
            def note(nm, k): out.setdefault(nm, []).append(gain[k] / top)
            out.setdefault("random", []).append(gain.mean() / top)
            if multi:
                for nm, rr in (("blame, clause guessed by the score", np.argmax(clause(L), 1)), ("blame, clause recorded with the verdict", r)):
                    T = np.stack([L[:, 0], L[:, 1], L[np.arange(1000), 2 + rr]], 1); f = np.argmin(T, 1); f = np.where(f == 2, 2 + rr, f); note(nm, int(np.argmax(np.bincount(f[miss], minlength=K))))
                g = np.argmax(clause(L0), 1); q = lambda c, a: np.mean([(L0[a(j), 2 + j] < 0).mean() for j in range(4) if a(j).sum() > 20])
                ms.append((q(0, lambda j: Z[:, 2 + j] == 1), q(0, lambda j: M & (g == j)), q(0, lambda j: M)))
            else:
                note("blame lowest fact on missed M", int(np.argmax(np.bincount(np.argmin(L[miss], 1), minlength=K))))
                ans = rng.choice(np.where(~m)[0], 80, replace=False); note("highest error rate, 80 tickets answered", int(np.argmax([(L[m, k] < 0).mean() + ((L[ans, k] > 0) & (z[ans, k] == 0)).sum() / max(1, (z[ans, k] == 0).sum()) for k in range(K)])))
        print(f"[s4] {var} (worlds {len(out['random'])}, skipped because nothing helps {skipped}): " + " | ".join(f"{a} {np.mean(b):.2f}" for a, b in out.items()))
        if multi: a = np.array(ms).mean(0); print(f"[s5] miss rate of a defect fact: true {a[0]:.3f}; read off M tickets when the clause is guessed {a[1]:.3f}; when every fact is taken as true on every M ticket {a[2]:.3f}")

if sys.argv[1] == "a": s1(); s2(); s3(); s6()
else: s4(["as published", "improvability differs, U(0,2)", "41% of facts input-limited", "tables off by sd 1.25", "several clauses"], int(sys.argv[2]))
