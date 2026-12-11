"""Q2: what does hard thresholding (a garbling) cost?

Part 1  BI-AWGN vs BSC (hard decision) mutual information, and the classic ~2 dB / 2/pi loss.
Part 2  Gaussian location model: Fisher information kept by a 1-bit threshold at offset c, and by a 3-level
        (gate/confirm) quantizer.
Part 3  Decision value: (a) one test at one LLR threshold -> no loss; (b) fusing two independent readings by
        hard AND vs soft LLR sum; (c) moving the threshold after the fact.
"""
import numpy as np
from scipy import stats, integrate, optimize

phi, Phi, Q = stats.norm.pdf, stats.norm.cdf, stats.norm.sf


def h2(p):
    p = np.clip(p, 1e-300, 1 - 1e-16)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def I_biawgn(snr):  # X uniform +-1, Y = X + N(0, sigma^2), snr = 1/sigma^2
    sig = 1 / np.sqrt(snr)
    f = lambda y: 0.5 * (phi(y, 1, sig) + phi(y, -1, sig))
    integrand = lambda y: phi(y, 1, sig) * np.log2(phi(y, 1, sig) / f(y))
    val, _ = integrate.quad(integrand, -1 - 12 * sig, 1 + 12 * sig, limit=400)
    return val


def I_bsc(snr):
    return 1 - h2(Q(np.sqrt(snr)))


print("Part 1: binary input AWGN, soft output vs hard decision (sign) output")
print(" SNR(dB)   I_soft    I_hard   ratio")
for db in (-20, -10, -5, 0, 3, 6, 10):
    snr = 10 ** (db / 10)
    a, b = I_biawgn(snr), I_bsc(snr)
    print(f" {db:6.1f}  {a:8.5f}  {b:8.5f}  {b / a:6.4f}")
print(f" low-SNR limit of ratio: 2/pi = {2 / np.pi:.4f}  -> power penalty 10log10(pi/2) = {10 * np.log10(np.pi / 2):.3f} dB")
# SNR needed to reach a fixed rate
for R in (0.1, 0.5, 0.8):
    s_soft = optimize.brentq(lambda d: I_biawgn(10 ** (d / 10)) - R, -30, 20)
    s_hard = optimize.brentq(lambda d: I_bsc(10 ** (d / 10)) - R, -30, 20)
    print(f" rate {R}: SNR needed soft {s_soft:6.2f} dB, hard {s_hard:6.2f} dB, gap {s_hard - s_soft:.2f} dB")

print("\nPart 2: Gaussian location Y ~ N(theta, 1); Fisher info of T = 1[Y > c] relative to I_Y(theta) = 1")
for d in (0, 0.5, 1, 1.5, 2, 3):
    J = phi(d) ** 2 / (Phi(d) * (1 - Phi(d)))
    print(f"  |c - theta| = {d:3.1f}:  I_T / I_Y = {J:.4f}")


def fisher_quant(cuts):
    edges = np.concatenate([[-np.inf], np.sort(cuts), [np.inf]])
    J = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        p = Phi(hi) - Phi(lo)
        dp = phi(lo) - phi(hi)  # derivative wrt theta at theta = 0 (cut positions relative to theta)
        J += dp ** 2 / p
    return J

print("  3-level quantizer (gate cut g, confirm cut c), theta = 0, relative Fisher info:")
for g, c in ((-0.6, 0.6), (-1, 1), (-0.3, 1.5), (0.0, 2.0)):
    print(f"    cuts ({g:+.1f}, {c:+.1f}) -> {fisher_quant([g, c]):.4f}")
best = optimize.minimize(lambda x: -fisher_quant(x), [-0.5, 0.5])
print(f"    optimal symmetric 3-level: cuts {np.round(best.x, 4)} -> {-best.fun:.4f}")

print("\nPart 3a: single test, one LLR threshold. Equal-variance binormal, d' = 1, prior pi = 0.2, cost FP:FN = 2:1")
d, pi, cFP, cFN = 1.0, 0.2, 2.0, 1.0
eta = np.log((1 - pi) * cFP / (pi * cFN))  # Bayes LLR threshold
# score y ~ N(0,1) under H0, N(d,1) under H1; LLR = d*y - d^2/2  -> threshold on y
y_star = (eta + d ** 2 / 2) / d
risk = (1 - pi) * cFP * Q(y_star) + pi * cFN * Phi(y_star - d)
print(f"  Bayes risk with continuous y: {risk:.5f}; with stored bit 1[y > {y_star:.3f}]: identical {risk:.5f} (bit is sufficient for THIS decision)")
# but if cost later changes to 1:1, the stored bit cannot be re-thresholded
eta2 = np.log((1 - pi) / pi)
y2 = (eta2 + d ** 2 / 2) / d
risk_soft = (1 - pi) * Q(y2) + pi * Phi(y2 - d)
fpr_b, tpr_b = Q(y_star), Q(y_star - d)
risk_bit = min((1 - pi) * fpr_b + pi * (1 - tpr_b), pi, 1 - pi)  # best use of the old bit (use it, or constant)
print(f"  costs move to 1:1 afterwards: re-threshold continuous y -> risk {risk_soft:.5f}; best rule from stored bit -> {risk_bit:.5f} (+{100 * (risk_bit / risk_soft - 1):.1f}%)")

print("\nPart 3b: fuse two conditionally independent readings y1, y2 (each d' = 1). TPR at fixed FPR")
def tpr_soft(fpr, d1=1.0, d2=1.0):
    D = np.hypot(d1, d2)
    return Q(stats.norm.isf(fpr) - D)


def tpr_and_best(fpr, d1=1.0, d2=1.0):
    # AND of two thresholds a, b: FPR = Q(a)Q(b); maximize TPR = Q(a-d1)Q(b-d2)
    best = 0
    for a in np.linspace(-4, 6, 2001):
        qa = Q(a)
        if qa < fpr:
            break
        b = stats.norm.isf(fpr / qa)
        best = max(best, Q(a - d1) * Q(b - d2))
    return best


def tpr_or_best(fpr, d1=1.0, d2=1.0):
    best = 0
    for a in np.linspace(-1, 8, 2001):
        pa = Q(a)
        if pa > fpr:
            continue
        rest = (fpr - pa) / (1 - pa)
        if rest <= 0:
            continue
        b = stats.norm.isf(rest)
        best = max(best, 1 - (1 - Q(a - d1)) * (1 - Q(b - d2)))
    return best

for fpr in (0.01, 0.05, 0.1, 0.2):
    single = Q(stats.norm.isf(fpr) - 1)
    print(f"  FPR={fpr:4.2f}: single={single:.4f}  soft LLR sum={tpr_soft(fpr):.4f}  best hard AND={tpr_and_best(fpr):.4f}  best hard OR={tpr_or_best(fpr):.4f}")
print("  asymmetric quality d1=2.0 (verifier), d2=0.6 (gate reading):")
for fpr in (0.01, 0.05, 0.1):
    print(f"  FPR={fpr:4.2f}: verifier alone={Q(stats.norm.isf(fpr) - 2):.4f}  soft={tpr_soft(fpr, 2, 0.6):.4f}  best AND={tpr_and_best(fpr, 2, 0.6):.4f}")

print("\nPart 3c: saturation (question design) is upstream of any threshold")
# reading p = sigmoid(a + b*y): if a large (question 'is there any suspicious clue?') most negatives give p > 0.9.
for a in (0.0, 3.0, 5.0):
    b = 1.0
    p_neg = lambda y: 1 / (1 + np.exp(-(a + b * y)))
    frac = Q((np.log(0.9 / 0.1) - a) / b)
    print(f"  offset a={a}: P(p_yes > 0.9 | negative) = {frac:.3f}; ROC/AUC unchanged by monotone map, but with 4-decimal receipts/ties")
# with finite resolution (receipts rounded to 2 decimals), saturation destroys ranking information
rng = np.random.default_rng(1)
n = 200000
y0 = rng.normal(0, 1, n); y1 = rng.normal(1, 1, n)
for a in (0.0, 3.0, 5.0, 7.0):
    def rd(y):
        return np.round(1 / (1 + np.exp(-(a + y))), 2)
    s0, s1 = rd(y0), rd(y1)
    # AUC with ties counted 1/2
    allv = np.concatenate([s0, s1]); ranks = stats.rankdata(allv)
    auc = (ranks[n:].sum() - n * (n + 1) / 2) / (n * n)
    print(f"  offset a={a}: AUC of 2-decimal-rounded P(yes) = {auc:.4f}  (unrounded AUC = {Phi(1 / np.sqrt(2)):.4f}); share of negatives at 1.00 = {(s0 >= 1.0).mean():.3f}")
