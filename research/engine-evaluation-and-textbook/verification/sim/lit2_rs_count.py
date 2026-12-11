"""Exact enumeration of deterministic reasoning-shortcut optima (Marconato et al. 2023, Thm 2)
for OR-type knowledge  Y = G1 v ... v Gk  (a 'any defect => liable' rule), full support.
Counts maps alpha: G -> C (C = G = {0,1}^k) with  beta(alpha(g)) == beta(g) for all g in supp(G)."""
import itertools

def beta_or(c): return int(any(c))

def all_maps(k):
    G = list(itertools.product([0, 1], repeat=k))
    for img in itertools.product(G, repeat=len(G)):
        yield dict(zip(G, img))

def disentangled_maps(k):
    per = [(0, 1), (1, 0), (0, 0), (1, 1)]  # alpha_j(0), alpha_j(1): id, flip, const0, const1
    G = list(itertools.product([0, 1], repeat=k))
    for choice in itertools.product(per, repeat=k):
        yield {g: tuple(choice[j][g[j]] for j in range(k)) for g in G}

def count(maps, k, extra=lambda a: True):
    G = list(itertools.product([0, 1], repeat=k))
    n = 0
    for a in maps:
        if all(beta_or(a[g]) == beta_or(g) for g in G) and extra(a):
            n += 1
    return n

for k in (2, 3):
    G = list(itertools.product([0, 1], repeat=k))
    closed = (2 ** k - 1) ** (2 ** k - 1)  # 1^{#neg g} * (#pos c)^{#pos g}
    if k == 2:
        n_all = count(all_maps(k), k)
    else:
        n_all = None  # 8^8 = 16.7M maps; use closed form
    n_dis = count(disentangled_maps(k), k)
    # partial concept supervision on S = {single-cause points} for concept 1 only (an audit of 'soil' on
    # pure-soil and pure-other cases), combined with likelihood: alpha_1(g) == g_1 for g in S
    S = [g for g in G if sum(g) == 1]
    sup1 = lambda a: all(a[g][0] == g[0] for g in S)
    n_dis_sup1 = count(disentangled_maps(k), k, sup1)
    supall = lambda a: all(a[g] == g for g in S)
    n_dis_supall = count(disentangled_maps(k), k, supall)
    print(f"k={k}: unrestricted closed-form={closed}" + (f" (enumerated={n_all})" if n_all is not None else ""),
          f"| disentangled={n_dis} | disent.+audit concept1 on single-cause cases={n_dis_sup1}",
          f"| disent.+audit all concepts on single-cause cases={n_dis_supall}")

print("\n-- entangled single-extractor model (localSoil analogue) --")
# Ground truth: g1 = stain, g2 = pilling/broken-dot. Knowledge: Y = g1 v g2.
# Program: Yhat = c1 v c2, with c2 = g2 extracted faithfully by another branch,
# and c1 = h(g1, g2) an arbitrary Boolean function (the 'stain' question may react to pilling).
G = list(itertools.product([0, 1], repeat=2))
hs = list(itertools.product([0, 1], repeat=4))  # h values on G in order (0,0),(0,1),(1,0),(1,1)
def ok(h, comp=False):
    H = dict(zip(G, h))
    for g in G:
        c1 = H[g] and not (comp and g[1])   # competing negative concept: c1_eff = h AND NOT pilling
        if int(c1 or g[1]) != int(g[0] or g[1]):
            return False
    return True
sols = [h for h in hs if ok(h)]
print("Y-only optimal h:", len(sols), sols, "(intended h=g1 is (0,0,1,1))")
sols_audit = [h for h in sols if h[1] == 0]   # label-blind audit on pure-pilling cases: h(0,1)=0
print("+ label-blind audit on pure-pilling cases:", len(sols_audit), sols_audit)
sols_comp = sorted({tuple(int(dict(zip(G, h))[g] and not g[1]) for g in G) for h in hs if ok(h, True)})
print("effective c1 under competing-negative-concept:", sols_comp, "-> semantics pinned to g1 AND NOT g2")
# Without the other branch (c2 absent): Yhat = c1 only
sols_nobranch = [h for h in hs if all(dict(zip(G, h))[g] == int(g[0] or g[1]) for g in G)]
print("if no pilling branch exists, Y-only forces c1 = g1 v g2 (polysemantic by construction):", sols_nobranch)
