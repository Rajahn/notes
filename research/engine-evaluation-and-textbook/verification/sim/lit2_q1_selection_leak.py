"""Q1: the selection channel. Hard Boolean outputs stop per-case soft leakage, but choosing (prompt, tau,
penalty...) by end-label agreement on `visible` transmits up to log2|H| bits about the visible labels.
(1) Occam / Hoeffding + union bound slack; (2) winner's-curse simulation with equally good, correlated
candidates on the actual split sizes (visible 96 pos / 354 neg)."""
import math, random

def occam(n, H, delta=0.05):
    return math.sqrt((math.log(H) + math.log(1 / delta)) / (2 * n))

print("Occam slack (two-sided would add ln2): sqrt((ln|H| + ln(1/delta)) / 2n), delta=0.05")
for H in (5, 60, 60 * 20, 60 * 20 * 50):
    print(f"|H|={H:>6} ({math.log2(H):5.1f} bits): n=450 all cases -> {occam(450, H):.3f};"
          f" n=96 positives (recall) -> {occam(96, H):.3f}; n=44 check positives -> {occam(44, H):.3f}")

def winners_curse(H, rho, tpr=0.5, fpr=0.02, npos=96, nneg=354, trials=400, seed=3):
    """All H candidates have identical TRUE tpr/fpr. Each case has a shared latent z; candidate j fires
    if sqrt(rho)*z + sqrt(1-rho)*eps_j < threshold (Gaussian copula -> pairwise latent correlation rho)."""
    rnd = random.Random(seed)
    from statistics import NormalDist
    N = NormalDist()
    tp_t, fp_t = N.inv_cdf(tpr), N.inv_cdf(fpr)
    true_L = 2 * nneg * fpr + npos * (1 - tpr)
    gains = []
    for _ in range(trials):
        zp = [rnd.gauss(0, 1) for _ in range(npos)]
        zn = [rnd.gauss(0, 1) for _ in range(nneg)]
        best = None
        for _ in range(H):
            tp = sum(math.sqrt(rho) * z + math.sqrt(1 - rho) * rnd.gauss(0, 1) < tp_t for z in zp)
            fp = sum(math.sqrt(rho) * z + math.sqrt(1 - rho) * rnd.gauss(0, 1) < fp_t for z in zn)
            L = 2 * fp + (npos - tp)
            best = L if best is None or L < best else best
        gains.append(true_L - best)
    return true_L, sum(gains) / len(gains)

print("\nWinner's curse: expected optimism (true L2 - selected visible L2) when all candidates are equally good")
for H in (5, 20, 60):
    for rho in (0.0, 0.683):
        L, g = winners_curse(H, rho)
        print(f"|H|={H:<3} rho={rho:<5}: true E[L2]={L:.1f}, expected optimism of the winner = {g:.1f} L2 units")

print("\nPer-case leakage cap of a HARD concept: I(Y; C_hat | C) <= H(C_hat | C) <= h_b(eps)  (C_hat = C xor E)")
def hb(p):
    return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
for eps in (0.01, 0.05, 0.10, 0.20):
    print(f"eps={eps:<4}: h_b = {hb(eps):.3f} bits per concept")
print("Four-state output (true/false/unknown) given C: H <= log2(3) = %.3f bits; e.g. (1-eps-u, eps, u)=(0.8,0.05,0.15): %.3f bits"
      % (math.log2(3), -sum(p * math.log2(p) for p in (0.8, 0.05, 0.15))))
