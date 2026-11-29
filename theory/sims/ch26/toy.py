import itertools
PA, PB, PP = 0.8, 0.4, 0.2
U = ['霉', '软', '好']; PU = {1: (0.6, 0.3, 0.1), 0: (0.05, 0.25, 0.7)}
V = ['渗', '无'];      PV = {1: (0.9, 0.1),      0: (0.1, 0.9)}
def wu(a, b, p):  return 'O' if a == 0 else ('S' if (b or p) else 'B')   # 规则戊
def jia(a, b, p): return 'O' if a == 0 else ('S' if b else 'B')          # 规则甲
CASES = []
for a, b, p in itertools.product((0, 1), repeat=3):
    w = (PA if a else 1-PA)*(PB if b else 1-PB)*(PP if p else 1-PP)
    for i, u in enumerate(U):
        for j, v in enumerate(V):
            CASES.append((w*PU[b][i]*PV[p][j], a, b, p, u, v))
ALLZ = list(itertools.product((0, 1), repeat=3))
def lik(z, q):
    out = 1.0
    for zj, qj in zip(z, q): out *= qj if zj else 1-qj
    return out
def abduce(q, y, kb, mode, rho=0.0):
    zt = tuple(int(x >= 0.5) for x in q)
    if mode == 'soft':
        pz = {z: lik(z, q)*((1-rho) if kb(*z) == y else rho/2) for z in ALLZ}
        s = sum(pz.values()); return {z: w/s for z, w in pz.items() if w > 0}
    if kb(*zt) == y: return {zt: 1.0}
    cons = [z for z in ALLZ if kb(*z) == y]
    d = min(sum(x != t for x, t in zip(z, zt)) for z in cons)
    cand = [z for z in cons if sum(x != t for x, t in zip(z, zt)) == d]
    return {max(cand, key=lambda z: lik(z, q)): 1.0}
def ylist(y, noise):
    return [(y, 1-noise)] + ([(x, noise/2) for x in 'SBO' if x != y] if noise else [])
def step(thb, thp, kb_b, kp, kb=wu, mode='hard', learn_p=False, noise=0.0, rho=0.0, use_a0=True):
    nb = {k: [0.0, 0.0] for k in thb}; npp = {k: [0.0, 0.0] for k in thp}
    for w, a, b, p, u, v in CASES:
        if a == 0 and not use_a0: continue
        for y, py in ylist(wu(a, b, p), noise):
            q = (float(a), thb[kb_b(u, v)], thp[kp(u, v)])
            for z, r in abduce(q, y, kb, mode, rho).items():
                nb[kb_b(u, v)][0] += w*py*r*z[1]; nb[kb_b(u, v)][1] += w*py*r
                npp[kp(u, v)][0] += w*py*r*z[2]; npp[kp(u, v)][1] += w*py*r
    thb = {k: (s/t if t else thb[k]) for k, (s, t) in nb.items()}
    if learn_p: thp = {k: (s/t if t else thp[k]) for k, (s, t) in npp.items()}
    return thb, thp
def acc(th, key, idx):
    return sum(c[0] for c in CASES if int(th[key(c[4], c[5])] >= 0.5) == c[idx])
def vacc(thb, thp, kb_b, kp, kb):
    return sum(c[0] for c in CASES
               if kb(c[1], int(thb[kb_b(c[4], c[5])] >= .5), int(thp[kp(c[4], c[5])] >= .5)) == wu(*c[1:4]))
def loglik(thb, thp, kb_b, kp):
    import math
    s = 0.0
    for w, a, b, p, u, v in CASES:
        y = wu(a, b, p); q = (float(a), thb[kb_b(u, v)], thp[kp(u, v)])
        s += w*math.log(sum(lik(z, q) for z in ALLZ if wu(*z) == y))
    return s
narrow = lambda u, v: u
onlyv = lambda u, v: v
wide = lambda u, v: (u, v)
def postb(u):
    i = U.index(u); return PB*PU[1][i]/(PB*PU[1][i]+(1-PB)*PU[0][i])
def postp(v):
    j = V.index(v); return PP*PV[1][j]/(PP*PV[1][j]+(1-PP)*PV[0][j])
