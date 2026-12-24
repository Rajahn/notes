"""第 12 章：两批个案的召回差了一大截，差在“个案的构成变了”，还是“同一类个案处理得更差了”。"""
import math
import numpy as np
from common import pad, pct

print("一、Kitagawa 分解（虚构的分组；总数凑成 70% 和 34.5%）")
groups = ["清楚的破损", "疑似破损", "材料不够"]
share_a, share_b = [0.60, 0.25, 0.15], [0.30, 0.35, 0.35]
rec_a, rec_b = [0.95, 0.40, 0.20], [0.80, 0.20, 0.10]
ra = sum(s * r for s, r in zip(share_a, rec_a))
rb = sum(s * r for s, r in zip(share_b, rec_b))
print("  " + pad("情形", 14) + pad("旧批占比", 10) + pad("旧批召回", 10) + pad("新批占比", 10) + pad("新批召回", 10)
      + pad("构成的影响", 14) + "处理的影响")
c_sum = h_sum = 0.0
for g, sa, sb, a, b in zip(groups, share_a, share_b, rec_a, rec_b):
    comp = (sb - sa) * (a + b) / 2
    hand = (b - a) * (sa + sb) / 2
    c_sum += comp
    h_sum += hand
    print("  " + pad(g, 14) + pad(pct(sa, 0), 10) + pad(pct(a, 0), 10) + pad(pct(sb, 0), 10) + pad(pct(b, 0), 10)
          + pad(f"{100*comp:+.1f} 点", 14) + f"{100*hand:+.1f} 点")
print(f"  合计：旧批召回 {pct(ra)}，新批召回 {pct(rb)}，差 {100*(rb-ra):.1f} 点 = 构成 {100*c_sum:.1f} 点 + 处理 {100*h_sum:.1f} 点")
print(f"  构成占 {pct(c_sum/(rb-ra), 0)}，处理占 {pct(h_sum/(rb-ra), 0)}")

print()
print("二、同样的事实，两批里人判“支持”的比例一样吗（Cochran–Mantel–Haenszel 检验，数据虚构）")
tables = [  # 事实组合, 旧批支持, 旧批件数, 新批支持, 新批件数
    ("破损明显、未使用", 90, 100, 47, 50),
    ("破损轻微、未使用", 30, 100, 38, 60),
    ("只有线头", 6, 120, 12, 40),
    ("看不出异常", 2, 200, 1, 80),
]
num = den = 0.0
top = bot = 0.0
std_a = std_b = 0.0
total_b = sum(t[4] for t in tables)
for name, a1, n1, b1, n2 in tables:
    n = n1 + n2
    m1 = a1 + b1
    expect = n2 * m1 / n
    v = n1 * n2 * m1 * (n - m1) / (n * n * (n - 1))
    num += b1 - expect
    den += v
    top += b1 * (n1 - a1) / n
    bot += (n2 - b1) * a1 / n
    std_a += a1 / n1 * n2 / total_b
    std_b += b1 / n2 * n2 / total_b
    print("  " + pad(name, 20) + pad(f"旧批 {a1}/{n1} = {pct(a1/n1, 0)}", 24) + f"新批 {b1}/{n2} = {pct(b1/n2, 0)}")
raw_a = sum(t[1] for t in tables) / sum(t[2] for t in tables)
raw_b = sum(t[3] for t in tables) / total_b
chi = (abs(num) - 0.5) ** 2 / den
p = math.erfc(math.sqrt(chi / 2))
print(f"  不分组直接比：{pct(raw_a)} 对 {pct(raw_b)}，差 {100*(raw_b-raw_a):.1f} 点")
print(f"  按新批的构成对齐以后：{pct(std_a)} 对 {pct(std_b)}，差 {100*(std_b-std_a):.1f} 点 —— 这部分不能用“个案不同”解释")
print(f"  合并比值比 {top/bot:.1f}，检验统计量 {chi:.1f}，两批做法其实相同时出现这么大差别的概率 {"小于 0.0001" if p < 1e-4 else f"{p:.4f}"}")

print()
print("三、漏判归到五种原因以后，召回最多能到多少（项目 308 件复核组里 89 件人判有责的记录）")
parts = [("已经找到", 31), ("图里没看出异常", 16), ("材料不够", 8), ("看出异常，但现有规则只能判存疑", 34)]
total = sum(v for _, v in parts)
for name, v in parts:
    print(f"  {pad(name, 34)} {v:>3} 件  {pct(v/total, 0)}")
print(f"  召回 70% 需要找到 {math.ceil(0.7*total)} 件；前三类全部解决也只有 {31+16+8} 件 = {pct((31+16+8)/total, 0)}")
print(f"  34 件全部裁定为有责：最多 {31+34} 件 = {pct((31+34)/total, 0)}（不补材料、不改进观察）")
print(f"  34 件全部裁定为存疑：分母变成 {total-34}，现在是 31/{total-34} = {pct(31/(total-34), 0)}，"
      f"到 70% 还差 {math.ceil(0.7*(total-34))-31} 件")

print()
print("四、同一件个案常常有几个障碍：逐项替换看召回（100 件应支持的个案，数字虚构）")
# 每件应支持的个案，列出挡住它的全部障碍；只有把障碍全部去掉，这一件才会被找到
blocks = {(): 35, ("看错",): 14, ("规则缺",): 22, ("材料少",): 7, ("看错", "规则缺"): 12,
          ("看错", "材料少"): 4, ("规则缺", "材料少"): 4, ("看错", "规则缺", "材料少"): 2}
names = ["看错", "规则缺", "材料少"]


def recall(fixed):
    return sum(n for need, n in blocks.items() if set(need) <= set(fixed))


for fixed in ([], ["看错"], ["规则缺"], ["材料少"], ["看错", "规则缺"], ["看错", "材料少"], ["规则缺", "材料少"], names):
    print("  " + pad("解决：" + ("、".join(fixed) or "什么都不做"), 30) + f"召回 {recall(fixed)}%")
share = {k: sum(n / len(need) for need, n in blocks.items() if k in need) for k in names}
print("  把每件漏判平分给它的几个障碍（Shapley 值）：" + "，".join(f"{k} {v:.1f} 点" for k, v in share.items())
      + f"，合计 {sum(share.values()):.0f} 点")
order = ["材料少", "看错", "规则缺"]          # 流程的先后：先有材料，再看，再判
first = {k: sum(n for need, n in blocks.items() if need and min(need, key=order.index) == k) for k in order}
print("  如果每件只记最先出错的一处：" + "，".join(f"{k} {v} 件" for k, v in first.items()))
print(f"  先改观察再补规则：35 → {recall(['看错'])} → {recall(['看错', '规则缺'])}；"
      f"先补规则再改观察：35 → {recall(['规则缺'])} → {recall(['看错', '规则缺'])}")

print()
print("五、总体变差，每一类却都变好（辛普森悖论，数字虚构）")
old, new = [(800, 0.90), (200, 0.30)], [(300, 0.95), (700, 0.40)]
for label, rows in (("旧批", old), ("新批", new)):
    n = sum(a for a, _ in rows)
    print("  " + label + "：" + "，".join(f"{g} {a} 件判对 {pct(r, 0)}" for g, (a, r) in zip(("材料清楚", "材料不清"), rows))
          + f"；合计 {pct(sum(a*r for a, r in rows)/n)}")
c = sum((nb / 1000 - na / 1000) * (ra + rb) / 2 for (na, ra), (nb, rb) in zip(old, new))
h = sum((rb - ra) * (na + nb) / 2000 for (na, ra), (nb, rb) in zip(old, new))
print(f"  拆开：构成的影响 {100*c:+.1f} 点，处理的影响 {100*h:+.1f} 点，合计 {100*(c+h):+.1f} 点")

print()
print("六、分得越细，越容易找到“碰巧很差”的一类（每类 20 件，实际错误率全是 10%）")
from common import binom_sf
for k, need in ((4, "20%"), (6, "30%"), (7, "35%")):
    q = binom_sf(k, 20, 0.10)
    print(f"  一类里错到 {k} 件（{need}）以上的机会 {pct(q)}；分成 200 类，平均会有 {200*q:.1f} 类，"
          f"至少有一类的机会 {pct(1-(1-q)**200)}")
