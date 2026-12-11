#!/usr/bin/env python3
"""Q5: budget ledger and a toy precedence-constrained stochastic knapsack for the four activity types.

All gain parameters below are ILLUSTRATIVE ASSUMPTIONS (marked), only the counts N, P0 numbers, B=4000,
815 baseline calls, 1.5% base rate, 24-case pilot +2/0 and surfaceResidue +5/+3 come from the repository's
experiment postmortem (docs/design-and-iteration/03-iteration-experiments-postmortem.md, lines 70, 79, 82, 94).
"""
import itertools, math

B, USED = 4000, 815
R = B - USED
NV, NC = 450, 224
P0V_POS, P0C_POS = 38 + 7, 18 + 4          # P0 predicted positives on visible / check
PANEL_V = NV - P0V_POS                      # one panel call per P0-unconfirmed visible case
PANEL_C = NC - P0C_POS
print("remaining budget R = %d - %d = %d calls" % (B, USED, R))
print("one wide-panel pass: visible %d calls, check (judge --live) %d calls" % (PANEL_V, PANEL_C))
print("full passes affordable (visible+check per pass = %d): %.2f" % (PANEL_V + PANEL_C, R / (PANEL_V + PANEL_C)))

# Bayesian view of the pilot (Beta(1,1) prior on marginal precision q)
def beta_tail(a, b, x):
    # P(q > x) for Beta(a,b) with integer a,b, via binomial identity
    n = a + b - 1
    return sum(math.comb(n, j) * x ** j * (1 - x) ** (n - j) for j in range(0, a))
for tp, fp in [(2, 0), (5, 3), (6, 0), (6, 1)]:
    print("pilot %dTP/%dFP, Beta(1,1) prior: P(q>2/3)=%.3f  P(q>0.8)=%.3f" % (
        tp, fp, beta_tail(tp + 1, fp + 1, 2 / 3), beta_tail(tp + 1, fp + 1, 0.8)))

# Toy instance: items with cost (visible + check supplement), success prob, gain in L2 if success, precedence
# ASSUMED numbers, for structure only.
items = {
    # name: (cost_visible, cost_check, p_success, dTP, dFP, requires)
    "W_panel":   (PANEL_V + 48, 0,      0.6, 8, 3, ()),          # pilot re-read 24x2 + full pass; enables routing
    "S_ocr":     (45, 22,               0.8, 5, 0, ("W_panel",)),   # routed closure s=10%, check s*224
    "S_scale":   (30, 15,               0.5, 3, 1, ("W_panel",)),
    "P_surface": (30, 6,                0.7, 4, 0, ()),            # purify stepping stone: keep ~4TP, drop to ~0FP
    "C_panel":   (0, PANEL_C,           1.0, 0, 0, ("W_panel",)),  # check supplement for panel mechanisms
}


def value(sel):
    ev = 0.0
    for n in sel:
        cv, cc, p, dtp, dfp, req = items[n]
        ev += p * (dtp - 2 * dfp)          # expected reduction of L2 = 2FP + FN
    return ev


def cost(sel):
    return sum(items[n][0] + items[n][1] for n in sel)


def ok(sel):
    s = set(sel)
    if any(r not in s for n in s for r in items[n][5]):
        return False
    # hold: a panel mechanism cannot be adopted without its check supplement
    if "W_panel" in s and "C_panel" not in s:
        return False
    return True


for budget in (R, 700, 500, 300):
    best = max((sel for r in range(len(items) + 1) for sel in itertools.combinations(items, r)
                if ok(sel) and cost(sel) <= budget), key=lambda s: (value(s), -cost(s)))
    # ratio-greedy respecting precedence (enablers are only taken with a dependent)
    print("budget %4d: optimum %s cost %d, expected L2 reduction %.2f" % (budget, list(best), cost(best), value(best)))

# Ratio greedy that ignores precedence/enabling value
ratio = sorted(((value((n,)) / max(1, items[n][0] + items[n][1]), n) for n in items), reverse=True)
print("myopic value/cost ranking (ignores that W enables S and needs C):", [(n, round(r, 4)) for r, n in ratio])
