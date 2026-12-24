"""第 4 章：事实看错一点，最后的结论会错多少；重复看几遍有没有用；下一步该补哪一样材料。"""
import math
from common import pct


def log_beta(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def beta_binom(k, n, a, b):
    log = (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
           + log_beta(k + a, n - k + b) - log_beta(a, b))
    return math.exp(log)


print("一、每个事实都要认对，结论才对（各事实的错互不相关时）")
print("每个事实的准确率   1 个     2 个     3 个     4 个     5 个")
for q in (0.90, 0.95, 0.98, 0.99):
    print(f"{pct(q):>14}   " + "  ".join(f"{pct(q**m):>6}" for m in range(1, 6)))

print()
print("二、同一个系统把同一张图重复看 n 遍，再取多数")
print("单次看错的概率 20%。相关程度 0 表示每遍的错互不相关，1 表示要错一起错")
print("相关程度    看 3 遍     看 5 遍     看 9 遍     看 5 遍相当于几次独立的看")
for rho in (0.0, 0.2, 0.5, 0.8):
    row = []
    for n in (3, 5, 9):
        need = n // 2 + 1
        if rho == 0:
            err = sum(math.comb(n, k) * 0.2**k * 0.8**(n - k) for k in range(need, n + 1))
        else:
            s = 1 / rho - 1
            err = sum(beta_binom(k, n, 0.2 * s, 0.8 * s) for k in range(need, n + 1))
        row.append(err)
    eff = 5 / (1 + 4 * rho)
    print(f"{rho:>6.1f}     " + "     ".join(f"{pct(e):>6}" for e in row) + f"      {eff:>8.1f}")

print()
print("三、先补哪一样材料（信息的价值）")
print("设判错一次损失 1，现在认为应支持的概率是 50%，直接决定的期望损失是 0.50")
options = {
    "损坏处近照": [(0.5, 0.95), (0.5, 0.05)],
    "外包装照片": [(0.5, 0.60), (0.5, 0.40)],
    "再写一段文字说明": [(0.5, 0.55), (0.5, 0.45)],
}
for name, outcomes in options.items():
    after = sum(w * min(p, 1 - p) for w, p in outcomes)
    print(f"  {name}：补到以后的期望损失 {after:.2f}，价值 {0.5 - after:.2f}")

print()
print("四、把“有多大把握”变成结论：判“支持”的界线定在哪里")
print("设 1000 件里，程序给出的把握和实际一致（把握 0.8 的里面有 80% 应支持）")
bins = [(0.98, 60), (0.92, 40), (0.80, 40), (0.60, 40), (0.40, 50), (0.20, 90), (0.08, 180), (0.02, 500)]
total_pos = sum(p * n for p, n in bins)
print(f"应支持的合计 {total_pos:.1f} 件")
print("判“支持”的界线   判支持的件数   精度     召回")
for cut in (0.95, 0.90, 0.75, 0.55, 0.35):
    chosen = [(p, n) for p, n in bins if p >= cut]
    n = sum(n for _, n in chosen)
    hit = sum(p * n for p, n in chosen)
    print(f"{cut:>10.2f}   {n:>12}   {pct(hit/n):>9}  {pct(hit/total_pos):>7}")
best = 0.0
for i, (p, n) in enumerate(bins):
    before_n = sum(x for _, x in bins[:i])
    before_hit = sum(q * x for q, x in bins[:i])
    take = n if p >= 0.9 else max(0.0, min(n, (before_hit - 0.9 * before_n) / (0.9 - p)))
    if before_n and before_hit / before_n < 0.9:
        break
    best = max(best, (before_hit + p * take) / total_pos)
print(f"精度守住 90% 时，召回最多 {pct(best)}：挪动界线到不了 70%，只能让事实看得更清楚")
