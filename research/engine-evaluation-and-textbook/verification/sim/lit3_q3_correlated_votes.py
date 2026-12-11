"""Q3: correlated weak supervision.

1. Effective number of independent votes n_eff = n / (1 + (n-1) rho).
2. Binormal model: AUC of the average of two probe scores as a function of within-class correlation.
3. When does averaging give exactly zero gain? (garbling condition d2 = rho * d1)
4. FlyingSquid triplet identity: exactness under conditional independence, bias under the measured r_neg.
5. Condorcet majority accuracy with exchangeable correlated votes (beta-binomial).
"""
import numpy as np
from scipy import stats
from scipy.special import betaln, comb

Phi, Phiinv = stats.norm.cdf, stats.norm.ppf

print("1. n_eff = n/(1+(n-1)rho)")
for n in (2, 3, 5, 10):
    print("   n=%2d: " % n + "  ".join(f"rho={r:.3f}->{n / (1 + (n - 1) * r):.3f}" for r in (0.0, 0.3, 0.5, 0.683, 0.9)))
print(f"   measured: n=2, rho=0.683 -> n_eff = {2 / 1.683:.4f}; limit n->inf: 1/rho = {1 / 0.683:.4f}")

print("\n2. Binormal: unit within-class variances, class-mean gaps d1, d2; within-class correlations rho0 (neg), rho1 (pos)")
def auc_single(d):
    return Phi(d / np.sqrt(2))


def auc_avg(d1, d2, rho0, rho1):
    # average s = (x1 + x2)/2: mean gap (d1+d2)/2, var0 = (1+rho0)/2, var1 = (1+rho1)/2
    return Phi(((d1 + d2) / 2) / np.sqrt((1 + rho0) / 2 + (1 + rho1) / 2))


def auc_opt_linear(d1, d2, rho):
    # equal covariance in both classes: Fisher LDA, d_opt^2 = mu' S^-1 mu
    S = np.array([[1, rho], [rho, 1]])
    mu = np.array([d1, d2])
    return Phi(np.sqrt(mu @ np.linalg.solve(S, mu)) / np.sqrt(2))

d0 = np.sqrt(2) * Phiinv(0.606)
print(f"   AUC 0.606 <-> d' = sqrt(2)*Phi^-1(0.606) = {d0:.4f}")
print("   equal-quality probes (d1=d2), rho0=rho1=rho: AUC_avg = Phi(d'/sqrt(1+rho))")
for r in (0.0, 0.2, 0.4, 0.6, 0.683, 0.8, 0.9, 1.0):
    a = auc_avg(d0, d0, r, r)
    print(f"     rho={r:5.3f}: AUC_avg={a:.4f}  gain={a - 0.606:+.4f}")
print("   general closed form: AUC_avg(rho) = Phi( d' / sqrt(1 + rho) ),  gain(rho) = Phi(d'/sqrt(1+rho)) - Phi(d'/sqrt 2)")
for base in (0.606, 0.70, 0.80):
    d = np.sqrt(2) * Phiinv(base)
    print(f"   base AUC {base}: " + "  ".join(f"rho={r}:{auc_avg(d, d, r, r) - base:+.4f}" for r in (0.0, 0.3, 0.683, 0.9)))
print("   rho only among negatives (rho1=0) vs both classes:")
print(f"     rho0=0.683, rho1=0    : AUC_avg = {auc_avg(d0, d0, 0.683, 0):.4f}")
print(f"     rho0=0.683, rho1=0.683: AUC_avg = {auc_avg(d0, d0, 0.683, 0.683):.4f}")
print(f"     rho0=0.683, rho1=0.95 : AUC_avg = {auc_avg(d0, d0, 0.683, 0.95):.4f}")

print("\n3. Unequal quality: zero gain of the simple average over the better probe when d2 <= d1*(sqrt(2(1+rho)) - 1)")
k = np.sqrt(2 * 1.683) - 1
print(f"   rho=0.683: d2/d1 <= {k:.4f}, i.e. AUC2 <= {auc_single(d0 * k):.4f} when AUC1 = 0.606")
print("   optimal linear weights add nothing iff d2 = rho*d1 (probe 2 is a garbling of probe 1 w.r.t. Y):")
for ratio in (0.683, 0.8, 0.9, 1.0):
    print(f"     d2/d1={ratio:5.3f}: best single {0.606:.4f}  simple avg {auc_avg(d0, d0 * ratio, 0.683, 0.683):.4f}  optimal LDA {auc_opt_linear(d0, d0 * ratio, 0.683):.4f}")
# sampling noise of an AUC difference with 390 negatives and ~? positives
n0 = 390
for n1 in (60, 100, 140):
    # Hanley-McNeil SE for AUC=0.606
    A = 0.606; q1 = A / (2 - A); q2 = 2 * A * A / (1 + A)
    se = np.sqrt((A * (1 - A) + (n1 - 1) * (q1 - A * A) + (n0 - 1) * (q2 - A * A)) / (n0 * n1))
    print(f"   Hanley-McNeil SE(AUC=0.606) with n0=390, n1={n1}: {se:.4f} (predicted equal-quality gain {auc_avg(d0, d0, 0.683, 0.683) - 0.606:+.4f})")

print("\n4. FlyingSquid triplet: lambda_i in {-1,+1}, Y in {-1,+1}; if lambda_i indep lambda_j | Y then")
print("   E[l_i l_j] = a_i a_j with a_i = E[l_i Y]  =>  |a_i| = sqrt(|E[l_i l_j] E[l_i l_k] / E[l_j l_k]|)")
rng = np.random.default_rng(7)
n = 400000
Y = np.where(rng.random(n) < 0.3, 1, -1)
acc = np.array([0.80, 0.75, 0.70])   # P(l_i = Y)


def sample(corr_neg=0.0):
    # l1, l2 share a common-mode false-positive component on negatives
    L = np.empty((3, n))
    for i in range(3):
        L[i] = np.where(rng.random(n) < acc[i], Y, -Y)
    if corr_neg > 0:
        neg = Y == -1
        copy = rng.random(n) < corr_neg      # with prob c, l2 copies l1 on negatives
        L[1] = np.where(neg & copy, L[0], L[1])
    return L

for c in (0.0, 0.7):
    L = sample(c)
    M = L @ L.T / n
    true_a = (L * Y).mean(1)
    est = [np.sqrt(abs(M[0, 1] * M[0, 2] / M[1, 2])), np.sqrt(abs(M[0, 1] * M[1, 2] / M[0, 2])), np.sqrt(abs(M[0, 2] * M[1, 2] / M[0, 1]))]
    neg = Y == -1
    rneg = np.corrcoef(L[0][neg], L[1][neg])[0, 1]
    print(f"   common-mode copy prob {c}: r_neg(l1,l2)={rneg:+.3f}; true a={np.round(true_a, 4)}; triplet estimate={np.round(est, 4)}")

print("\n5. Condorcet: majority of n exchangeable votes, each correct w.p. p, pairwise correlation rho (beta-binomial)")
def maj_acc(n, p, rho):
    if rho == 0:
        return stats.binom.sf(n // 2, n, p)
    ab = 1 / rho - 1
    a, b = p * ab, (1 - p) * ab
    ks = np.arange(n + 1)
    pmf = comb(n, ks) * np.exp(betaln(ks + a, n - ks + b) - betaln(a, b))
    return pmf[ks > n / 2].sum()
for p in (0.6, 0.7, 0.8):
    print(f"   p={p}: " + "  ".join(f"n={n},rho={r}:{maj_acc(n, p, r):.3f}" for n in (5, 25) for r in (0.0, 0.3, 0.683)))
