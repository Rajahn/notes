"""E7: size of the instance-wise (0/1) Pareto front on 450 cases, computed with dossier.mark_frontiers."""
import numpy as np
from fractions import Fraction
from a3_common import dossier

N, ERR = 450, 63            # V8 visible: 41 TP / 8 FP / 55 FN -> 63 errors


def make_point(i, correct, tp, n_pos=96):
    fp = len([c for c in range(N) if c >= n_pos and c not in correct])
    tpn = len(tp)
    return {'id': 'p%d' % i, 'eligible': True, '_correct': set(correct), '_tp': set(tp),
            '_p': Fraction(tpn, tpn + fp) if tpn + fp else None, '_r': Fraction(tpn, n_pos),
            '_cost': 2 * fp + (n_pos - tpn), '_rows': [None] * N}


def simulate(M, fix_mean, harm_mean, chain, rng, hard_share=0.5):
    # cases 0..95 positive; champion misses positives 0..54 (FN) and has FPs on 96..103
    champion = set(range(N)) - set(range(55)) - set(range(96, 104))
    tp0 = set(range(55, 96))
    errors = sorted(set(range(N)) - champion)
    weights = np.array([1.0 if rng.random() > hard_share else 0.05 for _ in errors]); weights /= weights.sum()
    near_correct = sorted(champion)[:120]          # harms concentrate on cases similar to targets
    points = [make_point(0, champion, tp0)]
    current = set(champion)
    for i in range(1, M + 1):
        parent = current if chain else champion
        k = rng.poisson(fix_mean); h = rng.poisson(harm_mean)
        fixed = set(rng.choice(errors, size=min(k, len(errors)), replace=False, p=weights)) if k else set()
        harmed = set(rng.choice(near_correct, size=h, replace=False)) if h else set()
        correct = (parent | fixed) - harmed
        tp = {c for c in correct if c < 96}
        points.append(make_point(i, correct, tp))
        if chain and rng.random() < 0.3:
            current = correct
    dossier.mark_frontiers(points)
    return sum(p['instance_pareto'] for p in points), sum(p['metric_pareto'] for p in points)


rng = np.random.default_rng(7)
for M in (10, 25, 52):
    for fix_mean, harm_mean in ((3, 0.5), (3, 1.5), (5, 3)):
        for chain in (False, True):
            sizes = [simulate(M, fix_mean, harm_mean, chain, rng) for _ in range(200)]
            inst = np.array([s[0] for s in sizes]); met = np.array([s[1] for s in sizes])
            print('archive %2d (+champion) fix~Pois(%d) harm~Pois(%.1f) %-9s instance front: mean %.1f (%.0f%%)  '
                  'metric front: mean %.1f' % (M, fix_mean, harm_mean, 'lineage' if chain else 'siblings',
                                               inst.mean(), 100 * inst.mean() / (M + 1), met.mean()))
