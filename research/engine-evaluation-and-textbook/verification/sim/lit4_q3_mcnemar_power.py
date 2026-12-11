#!/usr/bin/env python3
"""Q3: minimum detectable effect of paired comparisons on the blind set (44 pos / 180 neg), and power.

Tests:
  * exact McNemar = exact sign test on discordant pairs (fixed f vs harmed h), one- and two-sided
  * the gate actually implemented in cli/iteration/judge.py + objective.py:
      verdict from a paired percentile bootstrap (95%, 1000 resamples, case-level), CONTRACTS / EXPANDS / ...
      cost_check.not_worse: cost_delta = 2*dFP + dFN <= 0 (FP:FN = 2:1)
"""
import math
import numpy as np

RNG = np.random.default_rng(20261208)
ALPHAS = (0.05, 0.10)


def sign_p_one(f, h):
    n = f + h
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(f, n + 1)) / 2 ** n


def sign_p_two(f, h):
    return min(1.0, 2 * sign_p_one(max(f, h), min(f, h)))


def mde_table():
    print('== minimum fixes f (with h harms) for the exact McNemar / sign test to reject')
    print('   h | one-sided a=.05 | one-sided a=.10 | two-sided a=.05 | two-sided a=.10')
    for h in range(0, 7):
        row = []
        for test in (sign_p_one, sign_p_two):
            for a in ALPHAS:
                f = next(f for f in range(h + 1, 400) if test(f, h) <= a)
                row.append(f)
        print('   %d | %15d | %15d | %15d | %15d   (net = f-h: %s)'
              % (h, row[0], row[1], row[2], row[3], [r - h for r in row]))
    print('   p-values for the deterministic case f=4 TP gained, h=1 FP added: one-sided %.4f, two-sided %.4f'
          % (sign_p_one(4, 1), sign_p_two(4, 1)))
    print('   recall-only McNemar (positives only, h=0): f=4 one-sided p=%.4f, f=5 p=%.4f'
          % (sign_p_one(4, 0), sign_p_one(5, 0)))


# parent = P0 on check: TP18 FN26 FP4 TN176
PARENT = dict(tp=18, fn=26, fp=4, tn=176)
CATS = ['TP>TP', 'TP>FN', 'FN>TP', 'FN>FN', 'FP>FP', 'FP>TN', 'TN>FP', 'TN>TN']


def draw_candidate(p_fix, p_harm_pos, p_new_fp, p_rm_fp):
    """Category counts after the candidate changes cases independently with the given probabilities."""
    harm = RNG.binomial(PARENT['tp'], p_harm_pos)
    fix = RNG.binomial(PARENT['fn'], p_fix)
    new_fp = RNG.binomial(PARENT['tn'], p_new_fp)
    rm_fp = RNG.binomial(PARENT['fp'], p_rm_fp)
    return np.array([PARENT['tp'] - harm, harm, fix, PARENT['fn'] - fix,
                     PARENT['fp'] - rm_fp, rm_fp, new_fp, PARENT['tn'] - new_fp])


def metrics(counts):
    """counts[..., 8] -> parent/candidate precision and recall (nan where undefined)."""
    c = counts
    p_tp = c[..., 0] + c[..., 1]
    p_fn = c[..., 2] + c[..., 3]
    p_fp = c[..., 4] + c[..., 5]
    c_tp = c[..., 0] + c[..., 2]
    c_fn = c[..., 1] + c[..., 3]
    c_fp = c[..., 4] + c[..., 6]
    with np.errstate(invalid='ignore', divide='ignore'):
        return ((p_tp / (p_tp + p_fp), p_tp / (p_tp + p_fn)), (c_tp / (c_tp + c_fp), c_tp / (c_tp + c_fn)))


def percentile(values):
    """objective._percentiles: needs >= 50 defined values; nearest-rank at 2.5% / 97.5%."""
    v = np.sort(values[~np.isnan(values)])
    if len(v) < 50:
        return None
    pick = lambda q: v[min(len(v) - 1, max(0, int(math.floor(q * (len(v) - 1) + 0.5))))]
    return pick(0.025), pick(0.975)


def verdict(counts, resamples=1000):
    n = counts.sum()
    boot = RNG.multinomial(n, counts / n, size=resamples)
    (pp, pr), (cp, cr) = metrics(boot)
    (pp0, pr0), (cp0, cr0) = metrics(counts)
    delta = {'precision': cp0 - pp0, 'recall': cr0 - pr0}
    iv = {'precision': percentile(cp - pp), 'recall': percentile(cr - pr)}
    sign = {k: 0 if iv[k] is None else (1 if iv[k][0] > 0 else -1 if iv[k][1] < 0 else 0) for k in iv}
    if any(math.isnan(v) for v in delta.values()):
        return 'UNDEFINED'
    pairs = (('precision', 'recall'), ('recall', 'precision'))
    moved = lambda a, b, s: sign[a] == s and s * delta[b] >= 0
    opposed = lambda a, b, s: sign[a] == s and s * delta[b] < 0
    expands = any(moved(a, b, 1) for a, b in pairs)
    contracts = any(moved(a, b, -1) for a, b in pairs)
    if any(opposed(a, b, s) for a, b in pairs for s in (1, -1)) or (expands and contracts):
        return 'TRADEOFF'
    return 'EXPANDS' if expands else 'CONTRACTS' if contracts else 'INDISTINGUISHABLE'


def cost_not_worse(counts):
    d_fp = counts[6] - counts[5]
    d_fn = counts[1] - counts[2]
    return 2 * d_fp + d_fn <= 0


def scenario(name, p_fix, p_harm_pos, p_new_fp, p_rm_fp, reps=4000):
    tallies = {}
    mc = {a: 0 for a in ALPHAS}
    mc_rec = {a: 0 for a in ALPHAS}
    passed = 0
    for _ in range(reps):
        c = draw_candidate(p_fix, p_harm_pos, p_new_fp, p_rm_fp)
        f, h = c[2] + c[5], c[1] + c[6]
        for a in ALPHAS:
            mc[a] += sign_p_one(int(f), int(h)) <= a
            mc_rec[a] += sign_p_one(int(c[2]), int(c[1])) <= a
        v = verdict(c)
        tallies[v] = tallies.get(v, 0) + 1
        passed += (v != 'CONTRACTS') and cost_not_worse(c)
    print('-- %s' % name)
    print('   power exact McNemar (all cases, one-sided): a=.05 %.3f | a=.10 %.3f'
          % (mc[0.05] / reps, mc[0.10] / reps))
    print('   power exact McNemar (positives only = recall, one-sided): a=.05 %.3f | a=.10 %.3f'
          % (mc_rec[0.05] / reps, mc_rec[0.10] / reps))
    print('   bootstrap verdicts: %s' % {k: round(v / reps, 3) for k, v in sorted(tallies.items())})
    print('   P(gate passes: verdict != CONTRACTS and cost not worse; gap check not modelled) = %.3f' % (passed / reps))


def deterministic():
    c = np.array([18, 0, 4, 22, 4, 0, 1, 175])     # exactly +4 TP, +1 FP on the blind set
    out = {}
    for _ in range(500):
        v = verdict(c)
        out[v] = out.get(v, 0) + 1
    (pp, pr), (cp, cr) = metrics(c)
    print('-- deterministic +4TP +1FP on blind: precision %.4f -> %.4f, recall %.4f -> %.4f, cost delta %d'
          % (pp, cp, pr, cr, 2 * 1 - 4))
    print('   verdict over 500 bootstrap seeds: %s' % {k: round(v / 500, 3) for k, v in out.items()})


def bootstrap_calibration(reps=3000):
    """Type-I error of 'recall interval excludes 0' when D discordant positives flip direction by a fair coin."""
    print('\n== calibration of the 95% percentile bootstrap on recall under a fair-coin null (D discordant positives)')
    for d in (2, 3, 4, 5, 6, 8, 10, 16):
        hits = 0
        for _ in range(reps):
            f = RNG.binomial(d, 0.5)
            h = d - f
            c = np.array([18 - h, h, f, 26 - f, 4, 0, 0, 176])
            n = c.sum()
            boot = RNG.multinomial(n, c / n, size=1000)
            (_, pr), (_, cr) = metrics(boot)
            iv = percentile(cr - pr)
            hits += iv is not None and (iv[0] > 0 or iv[1] < 0)
        exact = sum(math.comb(d, k) for k in range(d + 1) if sign_p_two(max(k, d - k), min(k, d - k)) <= 0.05) / 2 ** d
        print('   D=%2d: bootstrap two-sided rejection rate %.3f | exact sign test (two-sided a=.05) %.3f'
              % (d, hits / reps, exact))


if __name__ == '__main__':
    mde_table()
    bootstrap_calibration()
    print('\n== power under random realisation on the blind set (parent = P0 check TP18 FN26 FP4 TN176), 4000 reps')
    scenario('true +4 TP (+9.09pp recall) and +1 FP (expected)', 4 / 26, 0, 1 / 176, 0)
    scenario('true +4 TP and 0 FP', 4 / 26, 0, 0, 0)
    scenario('true +8 TP and +2 FP', 8 / 26, 0, 2 / 176, 0)
    scenario('null: +2 TP / -2 TP, +1 FP / -1 FP (zero expected net)', 2 / 26, 2 / 18, 1 / 176, 1 / 4)
    scenario('harmful: -2 TP and +1 FP', 0, 2 / 18, 1 / 176, 0)
    print()
    deterministic()
