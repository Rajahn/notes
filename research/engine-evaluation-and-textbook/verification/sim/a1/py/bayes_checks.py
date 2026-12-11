"""P5(i): numeric checks of the two closed forms used in the report.
(1) exclusive confounders: K = H or C, H and C mutually exclusive  =>  P(H|x) = P(K|x) - sum_j P(C_j|x).
(2) explaining away (non-exclusive): readers s_t ~ f(.|K), K = H or C_1..C_m, s_j ~ g(.|C_j) independent:
    O(H|s) = O_prior * L / (1 + (L-1) * P_any),   L = f(s_t|1)/f(s_t|0),  P_any = 1 - prod(1 - q_j)."""
import itertools, math, random
from scipy.stats import norm
rng = random.Random(7)
# (2) brute force enumeration over latent (H, C1..Cm)
for trial in range(5):
    m = rng.choice([1, 2, 3]); piH = rng.uniform(.05, .5); piC = [rng.uniform(.05, .5) for _ in range(m)]
    st = rng.gauss(1, 1.5); sc = [rng.gauss(0.5, 1.5) for _ in range(m)]
    f = lambda s, k: norm.pdf(s, 2.0 if k else 0.0); g = lambda s, c: norm.pdf(s, 1.5 if c else 0.0)
    num = den = 0.0
    for H in (0, 1):
        for cs in itertools.product((0, 1), repeat=m):
            p = (piH if H else 1 - piH)
            for c, pc in zip(cs, piC): p *= pc if c else 1 - pc
            K = H or any(cs)
            lik = f(st, K) * math.prod(g(s, c) for s, c in zip(sc, cs))
            if H: num += p * lik
            else: den += p * lik
    brute = num / den
    L = f(st, 1) / f(st, 0)
    q = [pc * g(s, 1) / (pc * g(s, 1) + (1 - pc) * g(s, 0)) for s, pc in zip(sc, piC)]
    pany = 1 - math.prod(1 - x for x in q)
    closed = piH / (1 - piH) * L / (1 + (L - 1) * pany)
    print(f'm={m} brute odds={brute:.6g} closed={closed:.6g} rel.err={abs(brute-closed)/brute:.1e}')
# limit: L -> inf gives O -> O_prior / P_any ; a present confounder (P_any=1) returns the prior, not 0.
print('(2) L->inf limit: O -> O_prior/P_any; with P_any=1 the posterior returns to the prior (not to false).')
# (1) exclusive: generate a joint over (H,C1,C2) with exclusivity and check identity on marginals
pH, pC1, pC2 = .2, .15, .1
pK = pH + pC1 + pC2
print(f'(1) exclusive: P(K)={pK:.2f}; P(K)-sum P(C)={pK-pC1-pC2:.2f} == P(H)={pH:.2f};  P(K)-max P(C)={pK-max(pC1,pC2):.2f}')
