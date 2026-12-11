"""E1: leave-one-out (ablate) vs Shapley on an OR-coverage game; redundancy masking; lazy-guard counterfactuals.

All rows are scored with the repository's own classify() and ablate.difference(), FP:FN = 2:1.
"""
import itertools, math
from fractions import Fraction
from a3_common import ablate, row, rows_from_union, OBJ21
from decimal import Decimal

W_FP, W_FN = 2, 1


def L(cases, union):
    return sum(W_FN for c, e in cases.items() if e and c not in union) + \
           sum(W_FP for c, e in cases.items() if not e and c in union)


def value(cases, branches, S):
    """Cost reduction of OR-ing branches S into an empty program (L(empty) - L(S))."""
    u = set().union(*(branches[b] for b in S)) if S else set()
    return L(cases, set()) - L(cases, u)


def shapley(cases, branches):
    names = list(branches)
    n = len(names)
    phi = {b: Fraction(0) for b in names}
    for b in names:
        others = [x for x in names if x != b]
        for k in range(n):
            for S in itertools.combinations(others, k):
                w = Fraction(math.factorial(k) * math.factorial(n - k - 1), math.factorial(n))
                phi[b] += w * (value(cases, branches, set(S) | {b}) - value(cases, branches, set(S)))
    return phi


def closed_form(cases, branches):
    """Coverage game: each case's value is split equally among the branches that cover it."""
    m = {c: sum(c in h for h in branches.values()) for c in cases}
    return {b: sum(Fraction(W_FN if cases[c] else -W_FP, m[c]) for c in h) for b, h in branches.items()}


class U:  # minimal stand-in for ablate.Unit inside difference()
    def __init__(self, name):
        self.name, self.meaning, self.kind, self.description = name, None, "branch", name


def loo(cases, branches):
    full = set().union(*branches.values())
    base = {r['case']: r for r in rows_from_union(cases, full)}
    out = {}
    for b in branches:
        rest = set().union(*(h for x, h in branches.items() if x != b)) if len(branches) > 1 else set()
        d = ablate.difference(U(b), base, rows_from_union(cases, rest), {})
        out[b] = d
    return out


def report(title, cases, branches):
    print('=' * 70)
    print(title)
    full = set().union(*branches.values())
    tp = sum(cases[c] for c in full); fp = len(full) - tp
    print('union TP/FP = %d/%d, precision = %.4f' % (tp, fp, tp / len(full)))
    sh, cf = shapley(cases, branches), closed_form(cases, branches)
    for b, d in loo(cases, branches).items():
        flag_ablate = (Decimal(d['net_cost_delta']) < 0 and '净有害') or (
            d['removed_fp'] >= 3 and d['marginal_precision'] is not None and d['marginal_precision'] < .65 and '低精确率高误报') or ''
        flag_dossier = d['removed_fp'] >= 2 and (d['marginal_precision'] < .8 or Decimal(d['net_cost_delta']) <= 0)
        print('  %s: LOO lost_tp=%d removed_fp=%d dL=%s marginal_precision=%s | ablate note=%r | dossier BASELINE_PURIFY_TARGET=%s'
              ' | Shapley=%s (closed form %s)' % (b, d['lost_tp'], d['removed_fp'], d['net_cost_delta'],
                                                 d['marginal_precision'], flag_ablate, flag_dossier, sh[b], cf[b]))
        assert sh[b] == cf[b]
    return sh


# Example 1: shared TPs, private FPs -> LOO calls both branches harmful, removing both is worse.
cases = {**{'t%d' % i: True for i in range(1, 7)}, 'fA': False, 'fB': False, 'tn': False, 'fn': True}
br = {'A': {'t1', 't2', 't3', 't4', 't5', 't6', 'fA'}, 'B': {'t1', 't2', 't3', 't4', 't5', 't6', 'fB'}}
report('Ex1 TP-redundancy (6 shared TP, 1 private FP each)', cases, br)
print('  L(full)=%d, L(drop A)=%d, L(drop B)=%d, L(drop both)=%d' % (
    L(cases, br['A'] | br['B']), L(cases, br['B']), L(cases, br['A']), L(cases, set())))

# Example 2: shared FPs, private TPs -> LOO never sees the shared FPs.
cases2 = {'t1': True, 't2': True, 't3': True, 't4': True, 'f1': False, 'f2': False, 'tn': False}
br2 = {'A': {'t1', 't2', 'f1', 'f2'}, 'B': {'t3', 't4', 'f1', 'f2'}}
report('Ex2 FP-redundancy (2 shared FP, 2 private TP each)', cases2, br2)

# Example 3: lazy guard. Feature p0 gates a tier-1 read: tier1 = $if not p0 then read else false.
# Recorded run: read dispatched only where p0 is false. Masking feature p0 -> false opens the guard
# on the 45 P0-positive cases, whose read has no frozen receipt -> output incomplete (technical).
print('=' * 70)
print('Ex3 lazy-guard counterfactual (visible P0: 38 TP / 7 FP positive by p0)')
base, after = {}, []
for i in range(38):
    base['tp%d' % i] = row('tp%d' % i, True, predicted_pos=True)
    after.append(row('tp%d' % i, True, status='incomplete'))
for i in range(7):
    base['fp%d' % i] = row('fp%d' % i, False, predicted_pos=True)
    after.append(row('fp%d' % i, False, status='incomplete'))
d = ablate.difference(U('features.p0'), base, after, {})
print('  lost_tp=%d removed_fp=%d dL=%s marginal_precision=%s technical_delta=%d' % (
    d['lost_tp'], d['removed_fp'], d['net_cost_delta'], d['marginal_precision'], d['technical_delta']))
print('  dossier BASELINE_PURIFY_TARGET condition (removed_fp>=2) ->', d['removed_fp'] >= 2,
      '; dossier.baseline_targets does not read technical_delta.')
