#!/usr/bin/env python3
"""Q3: submodular/supermodular structure of OR-unions and AND-purification; precision is neither.

Each module i has hit set A_i on positives and B_i on negatives (as frozensets of case ids).
"""
from fractions import Fraction as F
import itertools, random


def cov(mods, S, key):
    out = set()
    for i in S:
        out |= mods[i][key]
    return len(out)


def prec(mods, S):
    tp, fp = cov(mods, S, 0), cov(mods, S, 1)
    return F(tp, tp + fp) if tp + fp else None


def check_submodular(f, ground, name):
    """Return a violation of f(S+x)-f(S) >= f(T+x)-f(T) for S subset T, x not in T, or None."""
    for r in range(len(ground) + 1):
        for T in itertools.combinations(ground, r):
            T = set(T)
            for s in range(len(T) + 1):
                for S in itertools.combinations(sorted(T), s):
                    S = set(S)
                    for x in ground:
                        if x in T:
                            continue
                        a = (f(S | {x}), f(S))
                        b = (f(T | {x}), f(T))
                        if None in a or None in b:
                            continue
                        if a[0] - a[1] < b[0] - b[1]:
                            return ("NOT submodular", sorted(S), sorted(T), x, a[0] - a[1], b[0] - b[1])
    return None


def check_supermodular(f, ground):
    g = lambda S: None if f(S) is None else -f(S)
    return check_submodular(g, ground, "neg")


def main():
    random.seed(0)
    # 1. coverage is submodular: random check
    viol = 0
    for trial in range(300):
        mods = [(frozenset(random.sample(range(12), random.randint(0, 5))),
                 frozenset(random.sample(range(12), random.randint(0, 5)))) for _ in range(4)]
        g = list(range(4))
        for key in (0, 1):
            if check_submodular(lambda S: cov(mods, S, key), g, "cov"):
                viol += 1
    print("Q3.1 coverage TP(S)=|U A_i|, FP(S)=|U B_i|: submodularity violations in 300 random 4-module systems:", viol)

    # 2. precision: smallest counterexamples
    mods = {"m1": (frozenset(), frozenset({"n1"})),          # pure FP module
            "m2": (frozenset({"p1"}), frozenset()),           # pure TP
            "x": (frozenset({"p2"}), frozenset())}
    f = lambda S: prec(mods, S)
    print("Q3.2 precision, modules m1={n1}, m2={p1}, x={p2}:")
    for S in [{"m2"}, {"m2", "x"}, {"m2", "m1"}, {"m2", "m1", "x"}, {"m1"}, {"m1", "x"}]:
        print("   prec(%s) = %s" % (sorted(S), f(S)))
    print("   gain of x at S={m2}: %s ; at T={m1,m2}: %s  -> larger gain at superset: NOT submodular" % (
        f({"m2", "x"}) - f({"m2"}), f({"m1", "m2", "x"}) - f({"m1", "m2"})))
    print("   gain of x at S={m1}: %s ; at T={m1,m2}: %s  -> smaller gain at superset: NOT supermodular" % (
        f({"m1", "x"}) - f({"m1"}), f({"m1", "m2", "x"}) - f({"m1", "m2"})))
    print("   monotone? prec({m2})=%s > prec({m2,m1})=%s -> NOT monotone" % (f({"m2"}), f({"m1", "m2"})))

    # 3. incremental marginal precision >= 0.8 => union >= 0.8 (mediant / weighted average)
    print("Q3.3 incremental (sequential) marginals: parent 38/7 + increments (4,1),(8,2),(12,3) ->")
    tp, fp = 38, 7
    for a, b in [(4, 1), (8, 2), (12, 3)]:
        tp, fp = tp + a, fp + b
        print("   after +%d/%d: precision %.4f (>= min(parent, 0.8))" % (a, b, tp / (tp + fp)))

    # 4. independently measured branches each >= 0.8, union < 0.8
    A1 = (frozenset(range(8)), frozenset({"a", "b"}))
    A2 = (frozenset(range(8)), frozenset({"c", "d"}))
    m = {"A1": A1, "A2": A2}
    print("Q3.4 independent-hit counterexample: A1 = 8TP/2FP (%.3f), A2 = same 8 TP / 2 other FP (%.3f) -> union %d TP / %d FP = %.4f" % (
        prec(m, {"A1"}), prec(m, {"A2"}), cov(m, {"A1", "A2"}, 0), cov(m, {"A1", "A2"}, 1), prec(m, {"A1", "A2"})))
    # partially overlapping variant on top of P0
    P0 = (frozenset(range(100, 138)), frozenset({"f%d" % i for i in range(7)}))
    C1 = (frozenset(set(range(100, 112)) | set(range(0, 8))), frozenset({"g1", "g2"}))      # 20 hits on its own: 20TP? no: 12 old + 8 new
    C2 = (frozenset(set(range(100, 112)) | set(range(0, 8))), frozenset({"h1", "h2", "h3"}))
    mm = {"P0": P0, "C1": C1, "C2": C2}
    print("   on top of P0 (38/7): C1 alone fires 20TP/2FP (%.3f), C2 alone 20TP/3FP (%.3f) measured standalone;" % (
        prec(mm, {"C1"}), prec(mm, {"C2"})))
    for S in [{"P0", "C1"}, {"P0", "C2"}, {"P0", "C1", "C2"}]:
        print("   %-16s TP=%d FP=%d precision=%.4f" % (sorted(S), cov(mm, S, 0), cov(mm, S, 1), prec(mm, S)))

    # 5. leave-one-out marginals (ablate-style) each >= 0.8 but union < 0.8
    B1 = (frozenset({1, 2, 3, 4}), frozenset({"u1"} | {"s%d" % i for i in range(5)}))
    B2 = (frozenset({5, 6, 7, 8}), frozenset({"u2"} | {"s%d" % i for i in range(5)}))
    mb = {"B1": B1, "B2": B2}
    lo1 = (cov(mb, {"B1", "B2"}, 0) - cov(mb, {"B2"}, 0), cov(mb, {"B1", "B2"}, 1) - cov(mb, {"B2"}, 1))
    lo2 = (cov(mb, {"B1", "B2"}, 0) - cov(mb, {"B1"}, 0), cov(mb, {"B1", "B2"}, 1) - cov(mb, {"B1"}, 1))
    print("Q3.5 leave-one-out (ablate) marginals: B1 unique %d TP/%d FP (%.2f), B2 unique %d TP/%d FP (%.2f); union %d/%d = %.4f" % (
        lo1[0], lo1[1], lo1[0] / sum(lo1), lo2[0], lo2[1], lo2[0] / sum(lo2), cov(mb, {"B1", "B2"}, 0), cov(mb, {"B1", "B2"}, 1),
        prec(mb, {"B1", "B2"})))

    # 6. AND purification: m AND g_1 AND ... ; removed sets are unions -> FP(m ^ G) = |B_m| - |U (B_m \ G_j)|
    Bm = set(range(10)); Am = set(range(100, 108))
    gs = {"g1": (set(range(100, 107)), {0, 1, 2, 3, 4, 5, 6}), "g2": (set(range(101, 108)), {4, 5, 6, 7, 8, 9}),
          "g3": (set(range(100, 108)), {0, 1, 2, 3, 4, 5, 6, 7})}   # each g's pass set: (positives passing, negatives passing)

    def andset(G):
        A, B = set(Am), set(Bm)
        for g in G:
            A &= gs[g][0]; B &= gs[g][1]
        return len(A), len(B)
    print("Q3.6 AND purification m^G (m: 8TP/10FP): TP and FP after adding guards")
    for r in range(4):
        for G in itertools.combinations(sorted(gs), r):
            print("   %-16s TP=%d FP=%d" % (list(G), *andset(G)))
    # removed-FP function is coverage of complements -> submodular; remaining TP is monotone decreasing and supermodular
    fp_removed = lambda S: len(Bm) - andset(S)[1]
    tp_lost = lambda S: len(Am) - andset(S)[0]
    print("   removed_FP(G) = |U_j (B_m minus pass_j)|: submodular violations:", check_submodular(fp_removed, sorted(gs), ""))
    print("   lost_TP(G) likewise coverage: submodular violations:", check_submodular(tp_lost, sorted(gs), ""))
    print("   => remaining TP(G)=|A_m|-lost_TP(G) is monotone non-increasing and supermodular")


if __name__ == "__main__":
    main()
