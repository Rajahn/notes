"""Fixed-confidence BAI: uniform, successive elimination, LUCB, lower bound."""
import numpy as np, math
rng = np.random.default_rng(40)
mu = np.array([0.90, 0.80, 0.75, 0.70, 0.60])
K = len(mu); delta = 0.05
gaps = mu[0] - mu; gaps[0] = gaps[1]
H = np.sum(gaps ** -2.0)
print("gaps", gaps, "H", H)
# uniform
n_unif = math.ceil(2 * math.log(2 * K / delta) / gaps[1] ** 2)
print("uniform per arm", 2 * math.log(2 * K / delta) / gaps[1] ** 2, n_unif, "total", K * n_unif)

def c(u):
    return np.sqrt(np.log(4 * K * u ** 2 / delta) / (2 * u))

# theorem bound t_i <= 16/D^2 ln(256K/(delta D^4))
tb = 16 / gaps ** 2 * np.log(256 * K / (delta * gaps ** 4))
print("thm bound t_i", tb.round(0), "sum", tb.sum().round(0))
# exact t_i: first t with c_t < D/4
ex = []
for D in gaps:
    t = 1
    while not c(t) < D / 4: t += 1
    ex.append(t)
print("exact first t with c_t<D/4", ex, "sum", sum(ex))

def se_run():
    alive = list(range(K)); s = np.zeros(K); t = 0; pulls = np.zeros(K, int)
    while len(alive) > 1:
        t += 1
        for i in alive:
            s[i] += rng.random() < mu[i]; pulls[i] += 1
        m = s[alive] / t; r = c(t)
        best = m.max()
        alive = [i for i, mi in zip(alive, m) if not (best - mi > 2 * r)]
    return alive[0], pulls

def lucb_run():
    s = np.zeros(K); u = np.ones(K)
    for i in range(K): s[i] += rng.random() < mu[i]
    while True:
        m = s / u; r = c(u)
        h = int(np.argmax(m))
        ucb = m + r; ucb[h] = -np.inf
        l = int(np.argmax(ucb))
        if m[h] - r[h] > m[l] + r[l]:
            return h, u.astype(int)
        for i in (h, l):
            s[i] += rng.random() < mu[i]; u[i] += 1

for name, f in (("SE", se_run), ("LUCB", lucb_run)):
    R = 2000; tot = []; err = 0; per = np.zeros(K)
    for _ in range(R):
        w, p = f(); tot.append(p.sum()); per += p; err += (w != 0)
    tot = np.array(tot)
    print(name, "mean", tot.mean().round(0), "median", np.median(tot), "p10,p90", np.percentile(tot, [10, 90]),
          "err", err / R, "per arm", (per / R).round(0))

def kl(p, q):
    return p * math.log(p / q) + (1 - p) * math.log((1 - p) / (1 - q))
kld = kl(delta, 1 - delta); print("kl(d,1-d)", kld, "ln(1/2.4d)", math.log(1 / (2.4 * delta)))
lb = [1 / kl(mu[0], mu[1])] + [1 / kl(mu[a], mu[0]) for a in range(1, K)]
print("1/kl terms", np.round(lb, 1), "sum", sum(lb), "LB", sum(lb) * kld, "LB(2.4)", sum(lb) * math.log(1 / (2.4 * delta)))
# chi-square style: mu1(1-mu1)/D^2 ... compare
print("var-weighted H", sum(mu[0]*(1-mu[0])/gaps[1:]**2)+mu[1]*(1-mu[1])/gaps[1]**2)
# regret-vs-identification illustration: allocation for 1000 pulls
