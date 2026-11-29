import itertools
# population-level ABL toy
PA, PB, PP = 0.8, 0.4, 0.2
U = ['霉', '软', '好']
PU = {1: [0.6, 0.3, 0.1], 0: [0.05, 0.25, 0.7]}
V = ['渗', '无']
PV = {1: [0.9, 0.1], 0: [0.1, 0.9]}

def wu(a, b, p):  # 规则戊
    if a == 0: return 'O'
    return 'S' if (b or p) else 'B'
def jia(a, b, p):
    if a == 0: return 'O'
    return 'S' if b else 'B'

cases = []  # (prob, a,b,p,u,v)
for a, b, p in itertools.product([0, 1], repeat=3):
    pr = (PA if a else 1-PA)*(PB if b else 1-PB)*(PP if p else 1-PP)
    for iu, u in enumerate(U):
        for iv, v in enumerate(V):
            cases.append((pr*PU[b][iu]*PV[p][iv], a, b, p, u, v))
assert abs(sum(c[0] for c in cases)-1) < 1e-12

def post_b(u):
    iu = U.index(u); return PB*PU[1][iu]/(PB*PU[1][iu]+(1-PB)*PU[0][iu])
def post_p(v):
    iv = V.index(v); return PP*PV[1][iv]/(PP*PV[1][iv]+(1-PP)*PV[0][iv])
R = {v: post_p(v) for v in V}

def lik(z, q):
    s = 1.0
    for zj, qj in zip(z, q):
        s *= qj if zj else 1-qj
    return s

def ham(z, w): return sum(x != y for x, y in zip(z, w))

def abduce(q, y, kb, mode):
    zt = tuple(int(x >= 0.5) for x in q)
    allz = list(itertools.product([0, 1], repeat=3))
    cons = [z for z in allz if kb(*z) == y]
    if mode == 'soft':
        ws = [lik(z, q) for z in cons]; s = sum(ws)
        if s == 0: return {zt: 1.0}
        return {z: w/s for z, w in zip(cons, ws)}
    if kb(*zt) == y: return {zt: 1.0}
    if mode == 'map':
        best = max(cons, key=lambda z: lik(z, q)); return {best: 1.0}
    dmin = min(ham(z, zt) for z in cons)
    cand = [z for z in cons if ham(z, zt) == dmin]
    best = max(cand, key=lambda z: lik(z, q))
    return {best: 1.0}

def acc_b(th):
    return sum(c[0] for c in cases if int(th[(c[4], c[5])] >= 0.5) == c[2])

def run(th0, kb=wu, mode='hard', use_a0=True, learn_p=False, rp0=None, iters=30, noise=0.0, verbose=False):
    th = dict(th0)
    rp = dict(rp0) if rp0 else dict(R)
    hist = []
    for it in range(iters+1):
        hist.append((it, acc_b(th), dict(th), dict(rp)))
        if it == iters: break
        num = {k: 0.0 for k in th}; den = {k: 0.0 for k in th}
        nump = {v: 0.0 for v in V}; denp = {v: 0.0 for v in V}
        for pr, a, b, p, u, v in cases:
            ytrue = wu(a, b, p)
            ys = [(ytrue, 1-noise)]
            if noise > 0:
                others = [x for x in 'SBO' if x != ytrue]
                ys += [(x, noise/2) for x in others]
            for y, py in ys:
                if a == 0 and not use_a0: continue
                q = (float(a), th[(u, v)], rp[v])
                dist = abduce(q, y, kb, mode)
                for z, w in dist.items():
                    num[(u, v)] += pr*py*w*z[1]; den[(u, v)] += pr*py*w
                    nump[v] += pr*py*w*z[2]; denp[v] += pr*py*w
        th = {k: (num[k]/den[k] if den[k] > 0 else th[k]) for k in th}
        if learn_p:
            rp = {v: nump[v]/denp[v] for v in V}
    return hist

if __name__ == '__main__':
    truth = {(u, v): post_b(u) for u in U for v in V}
    print('post b', {u: round(post_b(u), 4) for u in U}, 'post p', {v: round(R[v], 4) for v in V})
    print('bayes acc b', round(acc_b(truth), 4))
    th0 = {('霉', '渗'): .9, ('霉', '无'): .9, ('软', '渗'): .7, ('软', '无'): .7, ('好', '渗'): .6, ('好', '无'): .1}
    print('init acc b', round(acc_b(th0), 4))
    for name, kw in [('hard', {}), ('hard_noa0', {'use_a0': False}), ('map', {'mode': 'map'}), ('soft', {'mode': 'soft'}),
                     ('soft_noa0', {'mode': 'soft', 'use_a0': False}),
                     ('jia_hard', {'kb': jia}), ('jia_soft', {'kb': jia, 'mode': 'soft'}), ('jia_hard_noa0', {'kb': jia, 'use_a0': False})]:
        h = run(th0, **kw)
        print(name, [round(x[1], 4) for x in h[:6]], round(h[-1][1], 4), {k: round(v, 3) for k, v in h[-1][2].items()})
