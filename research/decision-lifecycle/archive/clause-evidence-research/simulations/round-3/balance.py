"""Where should the next look go? Evidence piles up inside each fact, the verdict needs the weakest fact to pass. (synthetic)
Facts of one ticket differ in how fast evidence accumulates; repeated looks at the same picture saturate."""
import numpy as np
rng = np.random.default_rng(5); T, K, CAP = 40000, 3, 12
truth = np.ones((T, K), bool); non = rng.random(T) >= .29
f = rng.choice(K, T, p=[.35, .45, .20]); truth[non, f[non]] = False
rate = rng.choice([.35, .7, 1.4], (T, K))                 # separation per look; differs per ticket and fact, unknown to the policy
shared = rng.standard_normal((T, K))                      # part of the noise that every further look at the same picture repeats
def run(policy, rho, line, per_fact_need):
    L = np.zeros((T, K)); n = np.zeros((T, K), int); open_ = np.ones(T, bool); cost = np.zeros(T, int)
    for step in range(CAP):
        if not open_.any(): break
        if policy == "round robin": k = np.full(T, step % K)
        elif policy == "weakest fact first": k = np.argmin(np.where(n < CAP, L, 1e9), 1)
        elif policy == "strongest fact first": k = np.argmax(np.where(L >= per_fact_need, -1e9, L), 1)
        idx = np.where(open_)[0]; kk = k[idx]; r = rate[idx, kk]
        eps = np.sqrt(rho) * shared[idx, kk] + np.sqrt(1 - rho) * rng.standard_normal(len(idx))
        L[idx, kk] += r * (r * truth[idx, kk] + eps) - r * r / 2; n[idx, kk] += 1; cost[idx] += 1
        open_ &= ~((L.min(1) >= per_fact_need) | (L.min(1) <= -line))
    hit = L.min(1) >= per_fact_need; m = ~non
    return hit[m].mean(), hit[~m].mean(), cost.mean(), cost[m].mean()
for rho in (0., .5):
    print("repeated looks share", rho, "of their noise")
    for need in (2.5, 3.5):
        for p in ("round robin", "strongest fact first", "weakest fact first"):
            a = run(p, rho, 3., need); print(f"   need {need} per fact, {p:22s} M proven {a[0]:.3f}  non-M let through {a[1]:.4f}  looks per ticket {a[2]:.1f} (M: {a[3]:.1f})")
