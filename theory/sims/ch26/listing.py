import itertools
PA, PB, PP = 0.8, 0.4, 0.2                     # a、b、p 为 1 的比例
PU = {1: {'霉': .6, '软': .3, '好': .1}, 0: {'霉': .05, '软': .25, '好': .7}}
PV = {1: {'渗': .9, '无': .1}, 0: {'渗': .1, '无': .9}}
def wu(a, b, p):                                # 规则戊：知识库
    return 'O' if a == 0 else ('S' if b or p else 'B')
CASES = [((PA if a else 1-PA) * (PB if b else 1-PB) * (PP if p else 1-PP)
          * PU[b][u] * PV[p][v], a, b, p, u, v)
         for a, b, p in itertools.product((0, 1), repeat=3)
         for u in PU[1] for v in PV[1]]
R = {'渗': 0.18/0.26, '无': 0.02/0.74}          # 固定的 p 读取器
ALLZ = list(itertools.product((0, 1), repeat=3))
def lik(z, q):                                  # 感知模型给 z 的概率
    out = 1.0
    for zj, qj in zip(z, q):
        out *= qj if zj else 1 - qj
    return out
def abduce(q, y, mode):
    cons = [z for z in ALLZ if wu(*z) == y]
    if mode == 'soft':                          # 全部一致解释，按概率加权
        s = sum(lik(z, q) for z in cons)
        return {z: lik(z, q) / s for z in cons}
    zt = tuple(int(x >= 0.5) for x in q)        # 伪标签
    if wu(*zt) == y:
        return {zt: 1.0}
    d = min(sum(x != t for x, t in zip(z, zt)) for z in cons)
    cand = [z for z in cons if sum(x != t for x, t in zip(z, zt)) == d]
    return {max(cand, key=lambda z: lik(z, q)): 1.0}  # 最小修正，按置信度挑
def abl_round(th, mode):
    num = {u: 0.0 for u in th}; den = {u: 0.0 for u in th}
    for w, a, b, p, u, v in CASES:
        for z, r in abduce((float(a), th[u], R[v]), wu(a, b, p), mode).items():
            num[u] += w * r * z[1]; den[u] += w * r
    return {u: num[u] / den[u] for u in th}     # 重新训练 = 按修正后的标签数数
def acc_b(th):
    return sum(w for w, a, b, p, u, v in CASES if int(th[u] >= 0.5) == b)
for mode in ('hard', 'soft'):
    th = {'霉': 0.45, '软': 0.70, '好': 0.10}
    for t in range(6):
        print(mode, t, round(acc_b(th), 4), {u: round(x, 3) for u, x in th.items()})
        th = abl_round(th, mode)
