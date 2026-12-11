"""Q5: where is the linear confounder penalty  -lambda * max_c P_c(yes)  a sound log-posterior approximation?

A. Re-implementation of the capsule net score as actually coded
   (engine/service/src/main/java/dsl/provider/ChoiceDecoder.java:262-294) to show: probability scale (no log-odds),
   ladder excess counted twice (cap + violation).
B. Gaussian (LDA) view: optimal weight on a confounder reading = suppressor regression coefficient.
C. Noisy-OR explaining-away view: exact log-odds correction vs linear-in-q and max-over-confounders approximations.
D. Failure: confounder reading positively shifted on true positives (Delta_c > 0) -> penalty lowers AUC.
"""
import numpy as np
from scipy import stats

Phi = stats.norm.cdf


# ---------------- A ----------------
def capsule_net(p_target_yes, p_target_unknown, ladder_yes, conf_yes, slack=0.10, penalty=1.0, unknown_penalty=0.25):
    upper, violation, nxt = p_target_yes, 0.0, p_target_yes
    for premise in reversed(ladder_yes):              # ladder listed easy -> hard
        upper = min(upper, premise + slack)
        violation += max(0.0, nxt - premise - slack)
        nxt = premise
    max_conf = max(conf_yes) if conf_yes else 0.0
    return upper - violation - penalty * max_conf - unknown_penalty * p_target_unknown

print("A. coded net score (probability scale). P_T=0.90, P_easy varies, no confounders, P_T(unknown)=0")
for pe in (0.95, 0.80, 0.70, 0.50):
    v = max(0, 0.90 - pe - 0.10)
    print(f"   P_easy={pe:.2f}: excess v={v:.2f}  net={capsule_net(0.90, 0.0, [pe], []):.2f}  (= P_T - 2v = {0.90 - 2 * v:.2f})")
print("   documented log-odds form log((P+eps)/(Pno+eps)) is NOT what the code computes; code uses P(yes) directly vs a probability cutoff")

# ---------------- B ----------------
print("\nB. Two readings x_T (target probe) and x_C (confounder probe), within-class covariance [[sT^2, r sT sC],[r sT sC, sC^2]],")
print("   class-mean gaps (D_T, D_C). Fisher/LDA weights w = S^-1 D; implied penalty lambda* = -w_C / w_T")
def lam_star(DT, DC, r, sT=1.0, sC=1.0):
    S = np.array([[sT ** 2, r * sT * sC], [r * sT * sC, sC ** 2]])
    w = np.linalg.solve(S, np.array([DT, DC]))
    dopt = np.sqrt(np.array([DT, DC]) @ w)
    return -w[1] / w[0], dopt
for DT, DC, r in ((1.0, 0.0, 0.6), (1.0, -0.3, 0.6), (1.0, 0.0, 0.0), (1.0, 0.6, 0.6), (1.0, 0.8, 0.6)):
    lam, dopt = lam_star(DT, DC, r)
    print(f"   D_T={DT:.1f} D_C={DC:+.1f} r={r:.1f}: lambda*={lam:+.3f}  AUC target alone={Phi(DT / np.sqrt(2)):.4f}  AUC optimal={Phi(dopt / np.sqrt(2)):.4f}")
print("   closed form (sT=sC=1): lambda* = (r*D_T - D_C)/(D_T - r*D_C); with D_C=0: lambda* = r (suppressor = regression slope of x_T on x_C)")

# ---------------- C ----------------
print("\nC. Noisy-OR explaining away. Target reading high (event H). P(H|T=1)=a1, P(H|T=0, no confounder)=b0,")
print("   each active confounder c independently triggers H with prob w_c (leak). q_c = P(C_c active | its own reading).")
a1, b0 = 0.9, 0.05
def exact_llr(q, w):
    # P(H | T=0, q) = 1 - (1-b0) * prod_c (1 - q_c w_c)   (independent confounders, marginalised)
    pH0 = 1 - (1 - b0) * np.prod(1 - np.asarray(q) * np.asarray(w))
    return np.log(a1 / pH0)
base = exact_llr([0], [0])
print(f"   LLR without confounders = log(a1/b0) = {base:.3f}")
w = 0.8
lam_small = w * (1 - b0) / b0
print(f"   single confounder, w={w}: exact correction vs linear approx (slope at q=0 = w(1-b0)/b0 = {lam_small:.2f})")
for q in (0.02, 0.05, 0.1, 0.3, 0.6, 0.9):
    exact = base - exact_llr([q], [w])
    print(f"     q={q:.2f}: exact penalty={exact:.3f}  linear(q*{lam_small:.1f})={q * lam_small:.3f}  log(1+lam q)={np.log1p(lam_small * q):.3f}")
print("   two confounders both plausible (q1=q2=0.5, w=0.5): exact vs max-only")
q = [0.5, 0.5]; ww = [0.5, 0.5]
exact2 = base - exact_llr(q, ww)
exact1 = base - exact_llr([0.5], [0.5])
print(f"     exact penalty with both={exact2:.3f}; using only max confounder={exact1:.3f}; under-penalisation={exact2 - exact1:.3f} nats")

# ---------------- D ----------------
print("\nD. Monte Carlo: target probe x_T, confounder probe x_C (probabilities via logistic); penalty lambda in {0, .5, 1}")
rng = np.random.default_rng(3)
n = 200000
def sim(conf_on_pos_shift, r=0.6):
    Y = rng.random(n) < 0.2
    z = rng.multivariate_normal([0, 0], [[1, r], [r, 1]], n)
    xT = z[:, 0] + 1.0 * Y
    xC = z[:, 1] + conf_on_pos_shift * Y
    pT = 1 / (1 + np.exp(-(xT - 1))); pC = 1 / (1 + np.exp(-(xC - 1)))
    out = []
    for lam in (0.0, 0.5, 1.0):
        s = pT - lam * pC
        ranks = stats.rankdata(s); n1 = Y.sum(); n0 = n - n1
        out.append((ranks[Y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
    return out
for shift in (0.0, 0.3, 0.6, 1.0):
    a = sim(shift)
    print(f"   confounder mean shift on positives D_C={shift:.1f} (r=0.6): AUC lam=0 {a[0]:.4f}  lam=0.5 {a[1]:.4f}  lam=1 {a[2]:.4f}")

# ---------------- E ----------------
print("\nE. ConCoRD-style MAP (unary factor = odds p/(1-p) when z=1; relation factor = 1 if satisfied else 1-p_rel).")
print("   Relation 'C -> not T' (mutual exclusion). Brute-force MAP margin for T vs derived clipped-logit penalty.")
import itertools
def logit(p):
    return np.log(p / (1 - p))

def map_margin(pT, pCs, prel):
    best = {0: -np.inf, 1: -np.inf}
    for zT in (0, 1):
        for zC in itertools.product((0, 1), repeat=len(pCs)):
            s = zT * logit(pT) + sum(z * logit(p) for z, p in zip(zC, pCs))
            s += sum(np.log(1 - prel) for z in zC if z == 1 and zT == 1)
            best[zT] = max(best[zT], s)
    return best[1] - best[0]

w = -np.log(1 - 0.9)
for pC in (0.2, 0.5, 0.7, 0.9, 0.99):
    m = map_margin(0.85, [pC], 0.9)
    derived = logit(0.85) - np.clip(logit(pC), 0, w)
    print(f"   pT=0.85, pC={pC:4.2f}, p_rel=0.9: MAP margin={m:+.3f}; logit(pT) - clip(logit pC, 0, -log(1-p_rel)) = {derived:+.3f}")
m2 = map_margin(0.85, [0.8, 0.8], 0.9)
print(f"   two confounders pC=0.8 each: MAP margin={m2:+.3f} (= logit pT - 2*clip = {logit(0.85) - 2 * np.clip(logit(0.8), 0, w):+.3f}); penalties ADD, not max")
print("   PSL/Lukasiewicz exclusion C -> not T: distance to satisfaction = max(0, I(C) + I(T) - 1) (active only when both high)")
