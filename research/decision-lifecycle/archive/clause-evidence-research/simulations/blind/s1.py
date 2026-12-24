"""Study 1: learning about single facts from verdicts only (blind re-implementation)."""
import numpy as np, sys, time, json, os

W = np.array([.35, .45, .20])
# rows: which facts are FALSE
PATS = np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,0,1],[0,1,1],[1,1,1]])
def pattern_probs():
    p = np.zeros(7)
    p[:3] = .60 * W / W.sum()
    pr = np.array([W[0]*W[1], W[0]*W[2], W[1]*W[2]])
    p[3:6] = .30 * pr / pr.sum()
    p[6] = .10
    return p
PP = pattern_probs()
NOM = np.repeat(np.arange(3), 4)
A_CASE, A_FAM, A_OWN = np.sqrt(.08), np.sqrt(.40), np.sqrt(.52)
PAY = np.array([1., -20., -2.])           # verdict code 0=M 1=N 2=U

def draw_world(rng, swapped):
    d = rng.uniform(1.8, 2.8, 12)
    thr = d * rng.uniform(.55, .85, 12)
    real = NOM.copy()
    if swapped:
        idx = 4 + rng.permutation(4)[:3]
        real[idx] = 0
    return dict(d=d, thr=thr, real=real)

def draw_tickets(rng, w, n, fam_mode):
    """returns pattern code (-1 for M), false matrix, verdict, answers (bool n x 12)"""
    isM = rng.random(n) < .29
    pat = rng.choice(7, size=n, p=PP)
    pat[isM] = -1
    false = np.zeros((n, 3), dtype=np.int8)
    false[~isM] = PATS[pat[~isM]]
    pN = np.where(false[:, 1] == 1, .8, .3)
    v = np.where(isM, 0, np.where(rng.random(n) < pN, 1, 2))
    s = 1 - false
    case = rng.standard_normal((n, 1)).astype(np.float32)
    fam = rng.standard_normal((n, 3)).astype(np.float32)
    own = rng.standard_normal((n, 12), dtype=np.float32)
    fidx = w['real'] if fam_mode == 'real' else NOM
    x = w['d'] * s[:, w['real']] + A_CASE * case + A_FAM * fam[:, fidx] + A_OWN * own
    return pat, false, v, x > w['thr']

def counts(y, group):
    return np.stack([y[:, group == f].sum(1) if (group == f).any() else np.zeros(len(y), int) for f in range(3)], 1)

def sizes(group):
    return [int((group == f).sum()) for f in range(3)]

def hist3(c, sz, mask=None):
    if mask is not None: c = c[mask]
    sh = [k + 1 for k in sz]
    ix = np.ravel_multi_index((c[:, 0], c[:, 1], c[:, 2]), sh)
    return np.bincount(ix, minlength=int(np.prod(sh))).reshape(sh).astype(float)

def marg(h, f):
    return h.sum(axis=tuple(i for i in range(h.ndim) if i != f))

def em(hM, hX, hA, pc=0.5, iters=1000, tol=1e-9, init='resid', rng=None):
    """hM M tickets, hX hidden non-M tickets, hA (7,...) answered non-M tickets."""
    sh = hM.shape
    mM = [marg(hM, f) for f in range(3)]
    fixT = [mM[f] + sum(marg(hA[k], f) for k in range(7) if PATS[k, f] == 0) for f in range(3)]
    fixF = [np.zeros(sh[f]) + sum(marg(hA[k], f) for k in range(7) if PATS[k, f] == 1) for f in range(3)]
    fixpi = hA.reshape(7, -1).sum(1)
    T = [(mM[f] + pc) / (mM[f] + pc).sum() for f in range(3)]
    F = []
    for f in range(3):
        mx = marg(hX, f) + marg(hA.sum(0), f)
        if init == 'resid':
            r = np.maximum(mx - .5 * mx.sum() * T[f], 0) + pc
        else:  # random start: monotone-ish decreasing tilt of the non-M histogram
            r = (mx + pc) * np.exp(-rng.uniform(.2, 2.5) * np.arange(sh[f]) + rng.normal(0, .3, sh[f]))
        F.append(r / r.sum())
    pi = np.ones(7) / 7 if init == 'resid' else rng.dirichlet(np.ones(7) * 2)
    ll_old = -np.inf
    nzX = hX > 0
    for it in range(iters):
        G = [np.where(PATS[:, f][:, None] == 1, F[f][None, :], T[f][None, :]) for f in range(3)]
        P = pi[:, None, None, None] * G[0][:, :, None, None] * G[1][:, None, :, None] * G[2][:, None, None, :]
        tot = P.sum(0)
        R = P / tot * hX
        ll = (hX[nzX] * np.log(tot[nzX])).sum()
        for f in range(3):
            ll += (fixT[f] * np.log(T[f])).sum() + (fixF[f] * np.log(F[f])).sum()
            ll += pc * np.log(T[f]).sum() + pc * np.log(F[f]).sum()
        ll += (fixpi * np.log(pi)).sum() + pc * np.log(pi).sum()
        if ll - ll_old < tol * abs(ll) and it > 5: break
        ll_old = ll
        rk = R.reshape(7, -1).sum(1)
        pi = rk + fixpi + pc; pi /= pi.sum()
        for f in range(3):
            mk = R.sum(axis=tuple(i + 1 for i in range(3) if i != f))     # (7, k_f+1)
            t = mk[PATS[:, f] == 0].sum(0) + fixT[f] + pc
            g = mk[PATS[:, f] == 1].sum(0) + fixF[f] + pc
            T[f] = t / t.sum(); F[f] = g / g.sum()
    return dict(T=T, F=F, pi=pi, ll=ll, it=it)

def llr(tab):
    return [np.log(tab['T'][f]) - np.log(tab['F'][f]) for f in range(3)]

def best_cut(score, v):
    """score per ticket, discrete; returns recall, payoff per 1000 at the best cut (select nothing allowed)"""
    u, inv = np.unique(np.round(score, 9), return_inverse=True)
    pay = np.bincount(inv, weights=PAY[v], minlength=len(u))[::-1].cumsum()
    mm = np.bincount(inv, weights=(v == 0).astype(float), minlength=len(u))[::-1].cumsum()
    i = int(np.argmax(pay))
    if pay[i] <= 0: return 0., 0., np.inf
    return mm[i] / (v == 0).sum(), pay[i] * 1000 / len(v), u[::-1][i]

def evaluate(tab, c, v):
    L = llr(tab)
    S = np.stack([L[f][c[:, f]] for f in range(3)], 1)
    a = best_cut(S.min(1), v); b = best_cut(S.sum(1), v)
    return a[0], a[1], b[0], b[1]

def post7(tab, c):
    G = [np.where(PATS[:, f][:, None] == 1, tab['F'][f][None, :], tab['T'][f][None, :]) for f in range(3)]
    P = tab['pi'][:, None] * G[0][:, c[:, 0]] * G[1][:, c[:, 1]] * G[2][:, c[:, 2]]
    return P / P.sum(0)

def naming(tab, c, pat, mask):
    """share of single-false tickets whose most suspicious fact (marginal posterior) is the false one"""
    m = (pat >= 0) & (pat < 3) & mask
    if m.sum() == 0: return np.nan, np.nan
    P = post7(tab, c[m])
    mf = PATS.T @ P             # 3 x n marginal posterior of being false
    n1 = (mf.argmax(0) == pat[m]).mean()
    n2 = (P[:3].argmax(0) == pat[m]).mean()
    return n1, n2

def true_tables(c, false, sz, isnonM, pat, eps=1e-6):
    T, F = [], []
    for f in range(3):
        t = np.bincount(c[false[:, f] == 0, f], minlength=sz[f] + 1) + eps
        g = np.bincount(c[false[:, f] == 1, f], minlength=sz[f] + 1) + eps
        T.append(t / t.sum()); F.append(g / g.sum())
    pi = np.bincount(pat[pat >= 0], minlength=7) + eps
    return dict(T=T, F=F, pi=pi / pi.sum())

def obs_loglik(y, known, s):
    """max Bernoulli log-likelihood of each observer's answers given each fact's truth. returns 12x3"""
    yk = y[known].astype(float); sk = s[known]
    out = np.zeros((12, 3))
    for f in range(3):
        for val in (0, 1):
            m = sk[:, f] == val
            n = m.sum()
            if n == 0: continue
            k1 = yk[m].sum(0); k0 = n - k1
            with np.errstate(divide='ignore', invalid='ignore'):
                out[:, f] += np.where(k1 > 0, k1 * np.log(k1 / n), 0) + np.where(k0 > 0, k0 * np.log(k0 / n), 0)
    return out

def reassign(LL, margin=3.0):
    g = NOM.copy()
    for j in range(12):
        o = [f for f in range(3) if f != NOM[j]]
        b = max(o, key=lambda f: LL[j, f])
        if LL[j, b] - LL[j, NOM[j]] > margin: g[j] = b
    return g

def make_h(c, sz, pat, answered):
    hM = hist3(c, sz, pat < 0)
    hX = hist3(c, sz, (pat >= 0) & ~answered)
    hA = np.stack([hist3(c, sz, (pat == k) & answered) for k in range(7)])
    return hM, hX, hA

def run_world(seed, swapped, fam_mode, n_train=1000, n_eval=30000, n_huge=300000, answers=(20, 40, 80), pc=0.5, margin=3.0):
    rng = np.random.default_rng(seed)
    w = draw_world(rng, swapped)
    pat, false, v, y = draw_tickets(rng, w, n_train, fam_mode)
    pe, fe, ve, ye = draw_tickets(rng, w, n_eval, fam_mode)
    ph, fh, vh, yh = draw_tickets(rng, w, n_huge, fam_mode)
    out = {}
    none = np.zeros(n_train, bool)
    ct, ce, ch = counts(y, NOM), counts(ye, NOM), counts(yh, NOM)
    sz = sizes(NOM)
    tt = true_tables(ch, fh, sz, ph >= 0, ph)
    out['true'] = evaluate(tt, ce, ve) + naming(tt, ct, pat, ~none)
    # tables with every observer filed under the fact it really answers (upper bound for reassignment)
    g = w['real']; sg = sizes(g)
    tr = true_tables(counts(yh, g), fh, sg, ph >= 0, ph)
    out['true_realgroup'] = evaluate(tr, counts(ye, g), ve) + naming(tr, counts(y, g), pat, ~none)
    fit = em(*make_h(ct, sz, pat, none), pc=pc)
    out['learn0'] = evaluate(fit, ce, ve) + naming(fit, ct, pat, ~none)
    out['em_iters'] = fit['it']
    nonM = np.flatnonzero(pat >= 0)
    perm = rng.permutation(nonM)
    for A in answers:
        ans = np.zeros(n_train, bool); ans[perm[:A]] = True
        known = (pat < 0) | ans
        fitA = em(*make_h(ct, sz, pat, ans), pc=pc)
        out[f'learn{A}'] = evaluate(fitA, ce, ve) + naming(fitA, ct, pat, ~ans)
        LL = obs_loglik(y, known, 1 - false)
        g = reassign(LL, margin); sg = sizes(g)
        cg, cge = counts(y, g), counts(ye, g)
        fitR = em(*make_h(cg, sg, pat, ans), pc=pc)
        out[f're{A}'] = evaluate(fitR, cge, ve) + naming(fitR, cg, pat, ~ans)
        sw = w['real'] != NOM
        out[f'found{A}'] = float((g[sw] == w['real'][sw]).mean()) if sw.any() else np.nan
        out[f'flag{A}'] = float((g[sw] != NOM[sw]).mean()) if sw.any() else np.nan
        out[f'fa{A}'] = float((g[~sw] != NOM[~sw]).mean())
        out[f'anyfa{A}'] = float((g[~sw] != NOM[~sw]).any())
        out[f'allfound{A}'] = float((g[sw] == w['real'][sw]).all()) if sw.any() else np.nan
    return out

if __name__ == '__main__':
    swapped = sys.argv[1] == 'swapped'; fam_mode = sys.argv[2]
    a, b = int(sys.argv[3]), int(sys.argv[4]); fn = sys.argv[5]
    kw = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
    t0 = time.time()
    with open(fn, 'a') as fh:
        for s in range(a, b):
            r = run_world([101, s], swapped, fam_mode, **kw)
            r['seed'] = s
            fh.write(json.dumps(r) + '\n')
    print('done', b - a, 'worlds', round(time.time() - t0, 1), 's')
