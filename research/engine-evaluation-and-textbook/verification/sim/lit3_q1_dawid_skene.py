"""Q1: Dawid-Skene style latent-class fits to the 5-annotator vote histogram.

Data (docs/design-and-iteration/03-iteration-experiments-postmortem.md, table in section 1):
  votes k = 0..5 (number of annotators out of 5 saying "liable"):
  534, 25, 31, 14, 16, 140   (n = 760)

Only the histogram is available, so annotators must be treated as exchangeable
(homogeneous). Per-annotator confusion matrices (full Dawid-Skene) are NOT identifiable
from a histogram.
"""
import numpy as np
from scipy import optimize, stats
from scipy.special import comb, betaln, gammaln

N_K = np.array([534, 25, 31, 14, 16, 140], dtype=float)
N = N_K.sum()
K = np.arange(6)
J = 5


def binom_pmf(p):
    return comb(J, K) * p ** K * (1 - p) ** (J - K)


def loglik(probs):
    probs = np.clip(probs, 1e-300, 1)
    return float((N_K * np.log(probs)).sum())


def saturated_ll():
    return loglik(N_K / N)


def gof(name, probs, n_params):
    exp = N * probs
    df = 5 - n_params
    chi2 = float(((N_K - exp) ** 2 / exp).sum())
    ll = loglik(probs)
    G2 = 2 * (saturated_ll() - ll)
    p_chi = stats.chi2.sf(chi2, df) if df > 0 else float('nan')
    p_G = stats.chi2.sf(G2, df) if df > 0 else float('nan')
    aic = -2 * ll + 2 * n_params
    bic = -2 * ll + n_params * np.log(N)
    print(f"--- {name}: params={n_params}, df={df}")
    print("    observed :", N_K.astype(int).tolist())
    print("    expected :", [round(float(x), 2) for x in exp])
    print(f"    logL={ll:.3f}  Pearson chi2={chi2:.2f} (p={p_chi:.3g})  G2={G2:.2f} (p={p_G:.3g})  AIC={aic:.2f} BIC={bic:.2f}")
    return dict(ll=ll, chi2=chi2, G2=G2, aic=aic, bic=bic)


# ---------- Model A: 2 latent classes, homogeneous, conditionally independent ----------
def em_two_class(pi=0.2, s=0.9, t=0.9, iters=5000):
    for _ in range(iters):
        l1 = pi * binom_pmf(s)
        l0 = (1 - pi) * binom_pmf(1 - t)
        r = l1 / (l1 + l0)                          # posterior P(Z=1 | k)
        pi_new = (N_K * r).sum() / N
        s_new = (N_K * r * K).sum() / (J * (N_K * r).sum())
        t_new = (N_K * (1 - r) * (J - K)).sum() / (J * (N_K * (1 - r)).sum())
        if max(abs(pi_new - pi), abs(s_new - s), abs(t_new - t)) < 1e-13:
            break
        pi, s, t = pi_new, s_new, t_new
    return pi, s, t, r


pi, s, t, postA = em_two_class()
probsA = pi * binom_pmf(s) + (1 - pi) * binom_pmf(1 - t)
print("Model A (2-class homogeneous CI): pi=%.4f  s(sensitivity)=%.4f  t(specificity)=%.4f" % (pi, s, t))
print("    posterior P(Z=1|k):", [round(float(x), 4) for x in postA])
gA = gof("Model A", probsA, 3)
# where does the misfit come from? standardized residuals
expA = N * probsA
print("    Pearson residuals:", [round(float(x), 2) for x in (N_K - expA) / np.sqrt(expA)])

# ---------- Model B: 3 latent classes (clear-neg, clear-pos, ambiguous) ----------
def em_three_class(w=(0.7, 0.18, 0.12), a=(0.01, 0.99, 0.5), iters=20000, fix_q=None):
    w = np.array(w, float); a = np.array(a, float)
    for _ in range(iters):
        L = np.stack([w[c] * binom_pmf(a[c]) for c in range(3)])  # 3 x 6
        R = L / L.sum(0)
        w_new = (R * N_K).sum(1) / N
        a_new = (R * N_K * K).sum(1) / (J * (R * N_K).sum(1))
        if fix_q is not None:
            a_new[2] = fix_q
        if np.max(np.abs(w_new - w)) + np.max(np.abs(a_new - a)) < 1e-13:
            w, a = w_new, a_new
            break
        w, a = w_new, a_new
    probs = sum(w[c] * binom_pmf(a[c]) for c in range(3))
    L = np.stack([w[c] * binom_pmf(a[c]) for c in range(3)])
    return w, a, probs, L / L.sum(0)


best = None
rng = np.random.default_rng(0)
for _ in range(200):
    w0 = rng.dirichlet([5, 2, 1]); a0 = np.sort(rng.uniform(0, 1, 3))
    w, a, probs, R = em_three_class(w=(w0[0], w0[1], w0[2]), a=(a0[0], a0[2], a0[1]))
    ll = loglik(probs)
    if best is None or ll > best[0] + 1e-9:
        best = (ll, w, a, probs, R)
ll, wB, aB, probsB, RB = best
print("\nModel B (3-class, free rates): weights(neg,pos,amb)=", np.round(wB, 4), " rates=", np.round(aB, 4))
gB = gof("Model B (saturated: 5 params on 5 df)", probsB, 5)
print("    posterior class | k (rows neg,pos,amb):")
for row in RB:
    print("     ", [round(float(x), 4) for x in row])

# B1: ambiguous rate fixed at 0.5 (a genuine coin-flip class) -> 4 params, 1 df
best = None
for _ in range(200):
    w0 = rng.dirichlet([5, 2, 1]); a0 = rng.uniform(0, 0.2), rng.uniform(0.8, 1)
    w, a, probs, R = em_three_class(w=tuple(w0), a=(a0[0], a0[1], 0.5), fix_q=0.5)
    l = loglik(probs)
    if best is None or l > best[0] + 1e-9:
        best = (l, w, a, probs, R)
_, wB1, aB1, probsB1, RB1 = best
print("\nModel B1 (3-class, ambiguous rate fixed 0.5): weights=", np.round(wB1, 4), " rates=", np.round(aB1, 4))
gB1 = gof("Model B1", probsB1, 4)

# ---------- Model C: single Beta-Binomial (continuous item difficulty, no classes) ----------
def bb_pmf(al, be):
    return np.exp(gammaln(J + 1) - gammaln(K + 1) - gammaln(J - K + 1) + betaln(K + al, J - K + be) - betaln(al, be))

res = optimize.minimize(lambda x: -loglik(bb_pmf(np.exp(x[0]), np.exp(x[1]))), [np.log(0.3), np.log(0.8)], method='Nelder-Mead',
                        options=dict(xatol=1e-12, fatol=1e-12, maxiter=20000))
alC, beC = np.exp(res.x)
probsC = bb_pmf(alC, beC)
print("\nModel C (Beta-Binomial, item propensity p_i ~ Beta(a,b)): a=%.4f b=%.4f mean=%.4f ICC(rho)=%.4f" % (alC, beC, alC / (alC + beC), 1 / (alC + beC + 1)))
gC = gof("Model C", probsC, 2)

# ---------- (iii) ceilings ----------
print("\n=== (iii) Ceilings when the single-annotator label is the reference ===")
print("Model A: perfect latent-truth classifier, scored against ONE annotator's label")
prec_A = s
rec_A = pi * s / (pi * s + (1 - pi) * (1 - t))
print(f"    precision ceiling = s = {prec_A:.4f};  recall ceiling = P(Z=1|Y1=1) = {rec_A:.4f}")

def frontier_three(w, a, label="B"):
    neg, pos, amb = 0, 1, 2
    tot_yes = (w * a).sum()           # P(Y1 = 1)
    print(f"Model {label}: P(single label = yes) = {tot_yes:.4f}")
    # classifier = 'clear-pos only'
    P1 = a[pos]; R1 = w[pos] * a[pos] / tot_yes
    # classifier = 'clear-pos + ambiguous'
    P2 = (w[pos] * a[pos] + w[amb] * a[amb]) / (w[pos] + w[amb]); R2 = (w[pos] * a[pos] + w[amb] * a[amb]) / tot_yes
    print(f"    predict clear-pos only      : precision={P1:.4f} recall={R1:.4f}")
    print(f"    predict clear-pos + ambiguous: precision={P2:.4f} recall={R2:.4f}")
    # randomized mixtures between the two corner points: can both be >= 0.8?
    best = None
    for f in np.linspace(0, 1, 100001):
        tp = w[pos] * a[pos] + f * w[amb] * a[amb]
        pp = w[pos] + f * w[amb]
        P, R = tp / pp, tp / tot_yes
        if best is None or min(P, R) > min(best[1], best[2]):
            best = (f, P, R)
    print(f"    best max-min(P,R) on frontier: include fraction f={best[0]:.3f} of ambiguous -> P={best[1]:.4f} R={best[2]:.4f}")
    # against the 5-vote MAJORITY as reference
    maj = [1 - stats.binom.cdf(2, J, x) for x in a]
    tot_maj = (w * np.array(maj)).sum()
    print(f"    P(5-vote majority = yes | class) = {np.round(maj, 4)} ; P(maj=yes) = {tot_maj:.4f}")
    Pm1 = maj[pos]; Rm1 = w[pos] * maj[pos] / tot_maj
    Pm2 = (w[pos] * maj[pos] + w[amb] * maj[amb]) / (w[pos] + w[amb]); Rm2 = (w[pos] * maj[pos] + w[amb] * maj[amb]) / tot_maj
    print(f"    vs majority: clear-pos only P={Pm1:.4f} R={Rm1:.4f}; clear-pos+amb P={Pm2:.4f} R={Rm2:.4f}")

frontier_three(wB, aB, "B")
frontier_three(wB1, aB1, "B1")

# Empirical (model-free, exchangeability only): one of the five annotators vs the 5-vote majority
w_yes = K / J
p_y1 = (N_K * w_yes).sum()
p_y1_maj = (N_K * w_yes * (K >= 3)).sum()
maj = (N_K * (K >= 3)).sum()
print(f"\nModel-free: a RANDOM member of the five vs 5-vote majority: precision = {p_y1_maj:.1f}/{p_y1:.1f} = {p_y1_maj / p_y1:.4f}, recall = {p_y1_maj:.1f}/{maj:.0f} = {p_y1_maj / maj:.4f}")
print("Repo measurement: lane01 vs gold5 majority on check(250): precision 49/62 = %.4f" % (49 / 62))

# Decompose the check-set numbers: clean check has 44 pos (lane01 agrees 100%), so on the 26 disputed check items:
yes_dis = 62 - 44; tp_dis = 49 - 44; fp_dis = 13
print(f"Derived on the 26 disputed check items: lane01 says yes on {yes_dis}, of which majority-yes {tp_dis}, majority-no {fp_dis}")
# Under 'lane01 is an exchangeable member of the five', per disputed item:
dis = N_K[1:5]; kk = K[1:5]
p_yes_majno = (dis * (kk / J) * (kk <= 2)).sum() / dis.sum()
p_yes = (dis * (kk / J)).sum() / dis.sum()
print(f"  exchangeable-member model: P(yes & maj-no | disputed) = {p_yes_majno:.4f}, P(yes | disputed) = {p_yes:.4f}")
print(f"  expected yes&maj-no in 26 = {26 * p_yes_majno:.2f}; P(X >= 13) = {stats.binom.sf(12, 26, p_yes_majno):.2e}")
print(f"  expected yes in 26 = {26 * p_yes:.2f}; P(X >= 18) = {stats.binom.sf(17, 26, p_yes):.2e}")
# Most liberal possible member: on a k-vote item a member says yes w.p. <= 1 if it is one of the k yes voters.
# Upper bound on lane01-yes&maj-no if every 1-2-vote item had lane01 among its yes voters: all 1-2 vote items.
print("  => lane01 behaves as a markedly LIBERAL rater on ambiguous items (or is not one of the five):")
print("     13 of its 18 disputed 'yes' are majority-no. Homogeneous-annotator (one-coin) assumption fails for lane01.")

# ---------- (iv) is 100% agreement on the 674 unanimous items necessary or a coincidence? ----------
print("\n=== (iv) 674/674 agreement ===")
print("Case 1: lane01 is one of the five -> agreement on unanimous items is TRUE BY DEFINITION (probability 1, zero information).")
# Case 2: lane01 is an independent sixth annotator with the fitted error rates.
# Model A: P(6th agrees | 5 unanimous) per item
for k_, n_ in ((0, 534), (5, 140)):
    pz1 = postA[k_]
    agree = pz1 * (s if k_ == 5 else 1 - s) + (1 - pz1) * ((1 - t) if k_ == 5 else t)
    print(f"  Model A, k={k_}: P(6th agrees) = {agree:.5f}; P(all {n_} agree) = {agree ** n_:.3e}")
pA = (postA[0] * (1 - s) + (1 - postA[0]) * t) ** 534 * (postA[5] * s + (1 - postA[5]) * (1 - t)) ** 140
print(f"  Model A: P(674/674 agree) = {pA:.3e}")
for label, (w, a, R) in (("B", (wB, aB, RB)), ("B1", (wB1, aB1, RB1))):
    tot = 1.0
    for k_, n_ in ((0, 534), (5, 140)):
        post = R[:, k_]
        agree = sum(post[c] * (a[c] if k_ == 5 else 1 - a[c]) for c in range(3))
        tot *= agree ** n_
        print(f"  Model {label}, k={k_}: P(6th agrees) = {agree:.5f}")
    print(f"  Model {label}: P(674/674 agree) = {tot:.3e}")
# Beta-binomial: posterior of p_i given k=0 is Beta(a, b+5); P(6th says no) = (b+5)/(a+b+5)
ag0 = (beC + 5) / (alC + beC + 5); ag5 = (alC + 5) / (alC + beC + 5)
print(f"  Model C: P(agree|k=0)={ag0:.5f}, P(agree|k=5)={ag5:.5f}, P(674/674) = {ag0 ** 534 * ag5 ** 140:.3e}")

# ---------- lane01 as a 'liberal on ambiguous' rater under Model B ----------
print("\n=== lane01 consistency check under Model B ===")
maj_amb = 1 - stats.binom.cdf(2, J, aB[2])
w_pos, w_amb = wB[1], wB[2]
# rater says yes on all clear positives, on a fraction f of ambiguous items (independently of their majority), never on clear negatives
f = optimize.brentq(lambda f: (w_pos + f * w_amb * maj_amb) / (w_pos + f * w_amb) - 49 / 62, 1e-6, 1)
print(f"  precision vs majority = 49/62 requires yes on f = {f:.3f} of ambiguous items")
print(f"  check-set derivation: lane01 says yes on 18 of 26 disputed = {18 / 26:.3f}")
