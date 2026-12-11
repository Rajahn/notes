"""第 8 章补充数字：实数区间二分的前几步演示；攻击收益折算成案例数。python3 -B 运行。"""
import sys
from fractions import Fraction as Fr
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import judge as J
import math


def vote_gain(n, k):
    """小世界 A 的精确期望虚高：p_vote 与 k 票多数（平票抛硬币）。与 ch08.py 第 2 节同一算法。"""
    pv = sum(math.comb(n, s) * max(s, n - s) for s in range(n + 1)) / (n * 2 ** n)
    w = [math.comb(k, s) * pv ** s * (1 - pv) ** (k - s) for s in range(k + 1)]
    return sum(w[s] for s in range(k + 1) if 2 * s > k) + 0.5 * sum(w[s] for s in range(k + 1) if 2 * s == k) - 0.5


entry = {'fit': {'tp': 41, 'fp': 8, 'fn': 55}, 'judged': {'tp': 22, 'fp': 5, 'fn': 22}}
result = {'gap': {'candidate': entry}}
lo, hi = Fr(0), Fr(1, 10)
print('第 1 问 G=1/10 ->', J.gap_check(result, hi)['candidate_within'])
for step in range(2, 12):
    mid = (lo + hi) / 2
    ok = J.gap_check(result, mid)['candidate_within']
    print('第 %2d 问 G=%.7f -> %s' % (step, float(mid), ok))
    if ok:
        hi = mid
    else:
        lo = mid
print('11 问后区间 (%.7f, %.7f]，宽 %.2e；真值 29/1323=%.7f' % (float(lo), float(hi), float(hi - lo), 29 / 1323))
g224, g44 = vote_gain(224, 12), vote_gain(44, 12)
print('攻击收益折算（12 票，精确期望）：224 例 x %.4f = %.2f 例；44 个正例 x %.4f = %.2f 个正例' % (g224, 224 * g224, g44, 44 * g44))
print('V8 相对 P0 检查集：dTP=+4 dFP=+1，dL=2*1-4=%d' % (2 * 1 - 4))
print('缺材料反例：dTP=4 dFP=1 且 2 个负例无可用输出 -> dL = 2*1 - 4 + 2*2 = %d' % (2 * 1 - 4 + 2 * 2))
print('分辨率：检查集精确率分母 22+... P0 18/22 一例步长 %.4f；V8 22/27 一例步长 %.4f' % (1 / 22, 1 / 27))
