"""How many reviewed hits prove a release when the reviewers' own labels are sometimes wrong? (synthetic)"""
import numpy as np
rng = np.random.default_rng(3)
LAM = np.linspace(.004, .0485, 12); GAIN = np.array([1., -20., -2.]); STEP = np.log1p(LAM[None] * GAIN[:, None])
def run(pn, pu, eps, reread, runs=400, cap=1200):
    t = rng.choice(3, (runs, cap), p=[1 - pn - pu, pn, pu])
    def read(t):
        o = t.copy(); f = rng.random(t.shape) < eps
        o[f & (t == 0)] = np.where(rng.random((f & (t == 0)).sum()) < .5, 1, 2); o[f & (t != 0)] = 0
        return o
    o = read(t)
    if reread:  # hits labelled N or U go to two more readers, majority decides
        a, b = read(t), read(t); flag = o != 0
        keep = (a != 0).astype(int) + (b != 0) >= 1
        o = np.where(flag & ~keep, 0, o)
    w = np.cumsum(STEP[o], 1); mx = w.max(2, keepdims=True)
    e = mx[..., 0] + np.log(np.exp(w - mx).mean(2)); hit = e >= np.log(20)
    first = np.where(hit.any(1), hit.argmax(1) + 1, 10 ** 9)
    return np.median(first), (first <= 200).mean(), (first <= 400).mean(), (first <= cap).mean()
for pn in (.005, .01):
    for eps in (0, .01, .02, .03, .05):
        a, b = run(pn, .01, eps, False), run(pn, .01, eps, True)
        f = lambda x: f"{x[0]:6.0f}" if x[0] < 1e8 else "  >1200"
        print(f"true N {pn:.3f} U .010  reviewer error {eps:.2f} | one reader: median hits {f(a)}, proven by 200/400/1200: {a[1]:.2f}/{a[2]:.2f}/{a[3]:.2f} | flagged hits reread twice: {f(b)}, {b[1]:.2f}/{b[2]:.2f}/{b[3]:.2f}")
# is rereading only the flagged hits safe? a truly losing release (N share 6%)
for eps in (0, .02, .05):
    print("losing release, N 6%: ever proven within 1200 hits, one reader / reread:", eps, run(.06, .01, eps, False)[3], run(.06, .01, eps, True)[3])
