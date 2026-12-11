#!/usr/bin/env python3
"""Q1: geometry of the double-80% constraint on the (FP, TP) plane with a discrete candidate set.

Pure stdlib. Writes an ASCII plot to stdout and an SVG next to this script.
Numbers: N_pos=96, N_neg=354 (visible clean benchmark).
"""
from fractions import Fraction as F
import math, itertools, os

NPOS, NNEG = 96, 354
P_MIN, R_MIN = F(4, 5), F(4, 5)

# (name, TP, FP, K)  K = illustrative description complexity (bytes); X deliberately the most complex
CANDS = [
    ("P0", 38, 7, 900),
    ("A", 60, 0, 1000),    # very clean, low recall
    ("E", 74, 12, 1150),   # near miss on recall
    ("X", 78, 19, 1400),   # the unique double-80% point
    ("B", 96, 25, 1200),   # full recall, precision just below 0.8
    ("D", 88, 50, 1300),   # dominated
    ("ALLPOS", 96, 354, 100),
]


def prec(tp, fp):
    return F(tp, tp + fp) if tp + fp else None


def rec(tp):
    return F(tp, NPOS)


def feasible(tp, fp):
    p = prec(tp, fp)
    return p is not None and p >= P_MIN and rec(tp) >= R_MIN


def pareto(c, cands):
    # maximize TP, minimize FP
    return not any((o[1] >= c[1] and o[2] <= c[2]) and (o[1] > c[1] or o[2] < c[2]) for o in cands)


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def upper_hull(points):
    """Upper-left hull in (FP, TP): the ROC convex hull (Provost & Fawcett), incl. trivial (0,0) and (NNEG,NPOS)."""
    pts = sorted(set(points))
    hull = []
    for p in pts:
        while len(hull) >= 2 and cross(hull[-2], hull[-1], p) >= 0:
            hull.pop()
        hull.append(p)
    return hull


def main():
    print("== Q1(i) candidate table (N_pos=%d, N_neg=%d)" % (NPOS, NNEG))
    print("%-7s %4s %4s %4s %8s %8s %6s %6s %5s %7s %6s" % ("name", "TP", "FP", "FN", "prec", "recall", "F1", "L2", "K", "feas", "pareto"))
    for name, tp, fp, k in CANDS:
        fn = NPOS - tp
        p = prec(tp, fp)
        f1 = F(2 * tp, 2 * tp + fp + fn)
        print("%-7s %4d %4d %4d %8.4f %8.4f %6.4f %6d %5d %7s %6s" % (
            name, tp, fp, fn, float(p), float(rec(tp)), float(f1), 2 * fp + fn, k, feasible(tp, fp),
            pareto((name, tp, fp), [(n, t, f) for n, t, f, _ in CANDS])))
    feas = [c for c in CANDS if feasible(c[1], c[2])]
    print("feasible set:", [c[0] for c in feas])

    pts = [(fp, tp) for _, tp, fp, _ in CANDS] + [(0, 0), (NNEG, NPOS)]
    hull = upper_hull(pts)
    names = {(fp, tp): n for n, tp, fp, _ in CANDS}
    print("ROC upper hull vertices (FP,TP):", [(h, names.get(h, "trivial")) for h in hull])
    X = next(c for c in CANDS if c[0] == "X")
    # TP of the hull at FP=19 (segment A(0,60)-B(25,96))
    for a, b in zip(hull, hull[1:]):
        if a[0] <= X[2] <= b[0]:
            t = F(X[2] - a[0], b[0] - a[0])
            print("hull TP at FP=%d is %s = %.3f ; X has TP=%d -> X strictly below hull by %.3f TP" % (
                X[2], a[1] + t * (b[1] - a[1]), float(a[1] + t * (b[1] - a[1])), X[1], float(a[1] + t * (b[1] - a[1]) - X[1])))
            theta = t
            print("mixture: X_FP = (1-t)*FP_%s + t*FP_%s with t=%s; the mixture has TP %.3f > 78" % (
                names[a], names[b], theta, float(a[1] + t * (b[1] - a[1]))))

    # Sweep all weight ratios: minimise w_FP*FP + w_FN*FN over the candidate set
    print("\n== sweep: argmin w_FP*FP + w_FN*FN over angle grid (w_FP=cos, w_FN=sin), 20001 points + exact breakpoints")
    winners = {}
    grid = [i / 20000 * (math.pi / 2) for i in range(20001)]
    for th in grid:
        wfp, wfn = math.cos(th), math.sin(th)
        best = min(CANDS, key=lambda c: (wfp * c[2] + wfn * (NPOS - c[1]), c[0]))
        winners.setdefault(best[0], []).append(wfp / wfn if wfn > 1e-12 else float('inf'))
    for n, ratios in winners.items():
        print("  %-6s wins for w_FP/w_FN in [%.4f, %.4f]" % (n, min(ratios), max(ratios)))
    print("  X ever optimal for a weighted sum?", "X" in winners)
    # exact check: X optimal for some (wfp,wfn)>=0 iff exists w with w.(X - c) <= 0 for all c ->
    # it is a vertex of hull; verify via LP-free argument: X strictly below hull => never.
    for lam in [0, 0.001, 0.01, 0.1, 1, 10]:
        best = min(CANDS, key=lambda c: (2 * c[2] + (NPOS - c[1]) + lam * c[3], c[0]))
        print("  L2 + lambda*K with lambda=%-5s -> %s" % (lam, best[0]))
    # general L + lambda K for any weights: X beaten by A or B whenever K_X >= max(K_A, K_B)
    print("  K_X=%d >= max(K_A,K_B)=%d -> X never minimises L+lambda*K for any weights and lambda>=0" % (
        X[3], max(c[3] for c in CANDS if c[0] in "AB")))

    # F1
    f1 = {c[0]: F(2 * c[1], 2 * c[1] + c[2] + NPOS - c[1]) for c in CANDS}
    best = max(f1, key=f1.get)
    print("\n== Q1(iii) F1: argmax =", best, "F1=%.4f ; F1(X)=%.4f ; precision of %s = %.4f (infeasible)" % (
        f1[best], f1["X"], best, float(prec(*[(c[1], c[2]) for c in CANDS if c[0] == best][0]))))
    print("   F1 level set F1=f  <=>  TP*(2-f) = f*(FP+N_pos): lines through the pivot (FP,TP)=(-N_pos,0)=(-96,0)")

    # epsilon-constraint
    print("\n== Q1(ii) epsilon-constraint: for c = 0..96, min FP s.t. TP >= c (ties -> larger TP)")
    found = {}
    for c in range(NPOS + 1):
        ok = [x for x in CANDS if x[1] >= c]
        best = min(ok, key=lambda x: (x[2], -x[1]))
        found.setdefault(best[0], []).append(c)
    for n, cs in found.items():
        print("  %-6s for c in [%d, %d]" % (n, min(cs), max(cs)))
    par = [c[0] for c in CANDS if pareto(c[:3], [o[:3] for o in CANDS])]
    print("  Pareto set:", par, " found by eps-constraint:", sorted(found), " equal:", sorted(par) == sorted(found))
    print("  choose(): pool =", [c[0] for c in feas], "-> GOAL_MET, chosen X (the only pool member)")

    ascii_plot(hull)
    svg(hull)


def ascii_plot(hull):
    W, H = 70, 26
    fpmax, tpmin, tpmax = 60, 30, 100
    grid = [[" "] * (W + 1) for _ in range(H + 1)]

    def at(fp, tp):
        x = round(fp / fpmax * W)
        y = H - round((tp - tpmin) / (tpmax - tpmin) * H)
        return x, y
    # feasible region: TP>=77 and FP<=TP/4
    for gx in range(W + 1):
        for gy in range(H + 1):
            fp = gx / W * fpmax
            tp = tpmin + (H - gy) / H * (tpmax - tpmin)
            if tp >= 77 and fp <= tp / 4 and tp <= NPOS:
                grid[gy][gx] = "."
    # hull segments
    for a, b in zip(hull, hull[1:]):
        for s in range(200):
            t = s / 199
            fp = a[0] + t * (b[0] - a[0])
            tp = a[1] + t * (b[1] - a[1])
            if fp <= fpmax and tpmin <= tp <= tpmax:
                x, y = at(fp, tp)
                grid[y][x] = "-"
    for name, tp, fp, _ in CANDS:
        if fp <= fpmax and tp >= tpmin:
            x, y = at(fp, tp)
            label = name[0] if name != "P0" else "0"
            grid[y][x] = label
    print("\nASCII: x=FP (0..60), y=TP (30..100); '.' = double-80%% feasible region; '-' = ROC hull; 0=P0")
    for gy, row in enumerate(grid):
        tp = tpmin + (H - gy) / H * (tpmax - tpmin)
        print("%5.1f |%s" % (tp, "".join(row)))
    print("      +" + "-" * (W + 1))


def svg(hull):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lit5_q1_geometry.svg")
    sx = lambda fp: 60 + fp * 9
    sy = lambda tp: 560 - (tp - 30) * 7
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="600" font-family="sans-serif" font-size="12">',
           '<rect width="640" height="600" fill="white"/>']
    poly = [(19.25, 77), (24, 96), (0, 96), (0, 77)]
    out.append('<polygon points="%s" fill="#cfe8cf" stroke="none"/>' % " ".join("%f,%f" % (sx(a), sy(b)) for a, b in poly))
    out.append('<text x="%f" y="%f" fill="#2a6">feasible: TP&gt;=77, FP&lt;=TP/4</text>' % (sx(1), sy(99)))
    out.append('<line x1="%f" y1="%f" x2="%f" y2="%f" stroke="#aaa"/>' % (sx(0), sy(30), sx(60), sy(30)))
    out.append('<line x1="%f" y1="%f" x2="%f" y2="%f" stroke="#aaa"/>' % (sx(0), sy(30), sx(0), sy(100)))
    for a, b in zip(hull, hull[1:]):
        if a[0] <= 60:
            bb = b if b[0] <= 60 else (60, a[1] + (60 - a[0]) * (b[1] - a[1]) / (b[0] - a[0]))
            out.append('<line x1="%f" y1="%f" x2="%f" y2="%f" stroke="#c33" stroke-dasharray="4 3"/>' % (
                sx(a[0]), sy(max(a[1], 30)), sx(bb[0]), sy(bb[1])))
    for name, tp, fp, _ in CANDS:
        if fp <= 60:
            out.append('<circle cx="%f" cy="%f" r="4" fill="%s"/>' % (sx(fp), sy(tp), "#06c" if name == "X" else "#333"))
            out.append('<text x="%f" y="%f">%s (%d,%d)</text>' % (sx(fp) + 6, sy(tp) - 4, name, fp, tp))
    out.append('<text x="%f" y="590">FP</text><text x="10" y="%f">TP</text>' % (sx(30), sy(65)))
    out.append('</svg>')
    open(path, "w").write("\n".join(out))
    print("SVG written:", os.path.basename(path))


if __name__ == "__main__":
    main()
