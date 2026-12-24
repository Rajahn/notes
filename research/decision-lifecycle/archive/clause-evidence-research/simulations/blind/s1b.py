"""Study 1 sensitivity: third score (M vs non-M likelihood ratio), honest cut, pseudo-count, sizes, margins, answer errors."""
import numpy as np, sys, time, json
import s1
from s1 import *

def lr_score(tab, c):
    G = [np.where(PATS[:, f][:, None] == 1, tab['F'][f][None, :], tab['T'][f][None, :]) for f in range(3)]
    P = tab['pi'][:, None] * G[0][:, c[:, 0]] * G[1][:, c[:, 1]] * G[2][:, c[:, 2]]
    t = tab['T'][0][c[:, 0]] * tab['T'][1][c[:, 1]] * tab['T'][2][c[:, 2]]
    return np.log(t) - np.log(P.sum(0))

def scores(tab, c):
    L = llr(tab); S = np.stack([L[f][c[:, f]] for f in range(3)], 1)
    return S.min(1), S.sum(1), lr_score(tab, c)

def apply_cut(score, v, cut):
    s = np.round(score, 9) >= cut
    return (s & (v == 0)).sum() / (v == 0).sum(), PAY[v[s]].sum() * 1000 / len(v)

def top7(tab, c, pat, mask):
    m = (pat >= 0) & (pat < 3) & mask
    P = post7(tab, c[m]); return float((P.argmax(0) == pat[m]).mean()) if m.any() else np.nan

def pack(tab, ctr, vtr, ce, ve, pat, mask):
    """[(recall,pay) x 3 at the oracle cut] + [(recall,pay) x 3 with the cut taken on the training tickets] + naming(marg, single, top7)"""
    o = []
    for se, st in zip(scores(tab, ce), scores(tab, ctr)):
        r, p, _ = best_cut(se, ve); o += [r, p]
    for se, st in zip(scores(tab, ce), scores(tab, ctr)):
        _, _, cut = best_cut(st, vtr); o += list(apply_cut(se, ve, cut))
    return o + list(naming(tab, ctr, pat, mask)) + [top7(tab, ctr, pat, mask)]

def run(seed, swapped, fam_mode='real', n_train=1000, n_eval=30000, n_huge=200000, answers=(5, 10, 20, 40, 80), pc=.5,
        margins=(3.,), ans_err=0., nswap=3, pats=None):
    if pats is not None:
        W_ = s1.W; p = np.zeros(7); p[:3] = pats[0] * W_ / W_.sum()
        pr = np.array([W_[0]*W_[1], W_[0]*W_[2], W_[1]*W_[2]]); p[3:6] = pats[1] * pr / pr.sum(); p[6] = pats[2]; s1.PP[:] = p
    rng = np.random.default_rng(seed)
    w = draw_world(rng, swapped)
    if swapped and nswap != 3:
        w['real'] = NOM.copy(); w['real'][4 + rng.permutation(4)[:nswap]] = 0
    pat, false, v, y = draw_tickets(rng, w, n_train, fam_mode)
    pe, fe, ve, ye = draw_tickets(rng, w, n_eval, fam_mode)
    ph, fh, vh, yh = draw_tickets(rng, w, n_huge, fam_mode)
    none = np.zeros(n_train, bool); sz = sizes(NOM); sw = w['real'] != NOM
    ct, ce, ch = counts(y, NOM), counts(ye, NOM), counts(yh, NOM)
    out = {}
    out['true'] = pack(true_tables(ch, fh, sz, None, ph), ct, v, ce, ve, pat, ~none)
    out['learn0'] = pack(em(*make_h(ct, sz, pat, none), pc=pc), ct, v, ce, ve, pat, ~none)
    perm = rng.permutation(np.flatnonzero(pat >= 0))
    for A in answers:
        ans = np.zeros(n_train, bool); ans[perm[:A]] = True
        fa = false.copy()
        if ans_err:                       # a wrong direct answer flips that fact
            fl = rng.random((n_train, 3)) < ans_err
            fa[ans] = np.where(fl[ans], 1 - fa[ans], fa[ans])
        # pattern code as answered (an all-true answer on a non-M ticket is impossible: such a ticket is left hidden)
        pa = pat.copy()
        code = {tuple(p): i for i, p in enumerate(PATS.tolist())}
        bad = np.zeros(n_train, bool)
        for i in np.flatnonzero(ans):
            t = tuple(int(q) for q in fa[i])
            if t in code: pa[i] = code[t]
            else: bad[i] = True
        use = ans & ~bad
        known = (pat < 0) | use
        LL = obs_loglik(y, known, 1 - fa)
        out[f'learn{A}'] = pack(em(*make_h(ct, sz, pa, use), pc=pc), ct, v, ce, ve, pat, ~ans)
        for mg in margins:
            g = reassign(LL, mg); sg = sizes(g); cg, cge = counts(y, g), counts(ye, g)
            key = f're{A}' + ('' if mg == 3. else f'_m{mg:g}')
            out[key] = pack(em(*make_h(cg, sg, pa, use), pc=pc), cg, v, cge, ve, pat, ~ans)
            out['found_' + key] = float((g[sw] == w['real'][sw]).mean()) if sw.any() else np.nan
            out['fa_' + key] = float((g[~sw] != NOM[~sw]).mean())
    return out

LAB = ['min r', 'min pay', 'sum r', 'sum pay', 'LR r', 'LR pay', 'tr-cut min r', 'pay', 'tr-cut sum r', 'pay', 'tr-cut LR r', 'pay', 'name marg', 'name single', 'name top7']
if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2]); kw = json.loads(sys.argv[3]); t0 = time.time()
    if 'margins' in kw: kw['margins'] = tuple(kw['margins'])
    if 'answers' in kw: kw['answers'] = tuple(kw['answers'])
    R = [run([101, s], **kw) for s in range(a, b)]
    print('##', kw, len(R), 'worlds', round(time.time() - t0, 1), 's')
    for k in R[0]:
        V = np.array([r[k] for r in R], float)
        if V.ndim == 2:
            m, se = np.nanmean(V, 0), np.nanstd(V, 0, ddof=1) / np.sqrt(len(V))
            print('%-10s' % k, ' '.join(f'{LAB[i]} {m[i]:.3f}±{se[i]:.3f};' if 'pay' not in LAB[i] else f'{LAB[i]} {m[i]:.1f}±{se[i]:.1f};' for i in range(len(LAB))))
        else: print('%-18s %.4f±%.4f' % (k, np.nanmean(V) if (~np.isnan(V)).any() else np.nan, np.nanstd(V, ddof=1) / np.sqrt(len(V)) if (~np.isnan(V)).any() else np.nan))
