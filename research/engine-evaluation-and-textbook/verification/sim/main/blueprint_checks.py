"""教材蓝图（part-b-textbook/00-…）里新出现的数的核对。只用标准库。"""
import re, glob, os
from math import comb

def tail(n, p, k):
    """P(X >= k), X ~ Bin(n, p)"""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))

print("B1 交并检验在检查集上的门槛（单侧 5%）")
n = 44
for k in (38, 39, 40, 41):
    print(f"  P(TP >= {k} | n=44, 召回=0.8) = {tail(n, 0.8, k):.4f}   读数 {k/n:.3f}")
kmin = min(k for k in range(n + 1) if tail(n, 0.8, k) <= 0.05)
print(f"  拒绝“召回不超过 0.8”所需的最少真正例: {kmin}（读数 {kmin/n:.3f}）")
# 精确率：判正 m 例里至少多少真正例才拒绝“精确率不超过 0.8”
for m in (45, 50):
    kk = min(k for k in range(m + 1) if tail(m, 0.8, k) <= 0.05)
    print(f"  判正 {m} 例时，拒绝“精确率不超过 0.8”所需的最少真正例: {kk}（读数 {kk/m:.3f}）")

print("B2 误报额度 A 与余量 s 的关系 A = floor(s / p0)")
p0 = 0.8
for name, tp, fp in (("P0", 18, 4), ("V8", 22, 5), ("V6", 26, 5)):
    s = (1 - p0) * tp - p0 * fp
    a_direct = max(f for f in range(0, 200) if tp / (tp + fp + f) >= p0 - 1e-12)
    print(f"  {name}: s = {s:.2f}, floor(s/p0) = {int(s / p0 + 1e-9)}, 逐个试出的额度 = {a_direct}")

print("B3 十二章的结构数据")
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part-b-textbook")
tot = 0; totsec2 = 0
for f in sorted(glob.glob(os.path.join(D, "vol*.md"))):
    s = open(f, encoding="utf-8").read()
    cjk = len(re.findall(r"[一-鿿]", s)); tot += cjk
    i3 = s.find("\n## 3")
    pre = len(re.findall(r"[一-鿿]", s[:i3])) / cjk * 100
    sec2 = len(re.findall(r"^### 2\.\d", s, flags=re.M)); totsec2 += sec2
    print(f"  {os.path.basename(f)[5:9]}: 汉字 {cjk}, 第 3 节之前占 {pre:.1f}%, 第 2 节小节数 {sec2}")
print(f"  合计汉字 {tot}, 第 2 节小节合计 {totsec2}")

print("B4 依赖图")
decl = [(1,2),(1,3),(1,4),(4,5),(4,6),(5,6),(4,7),(4,8),(7,8),(4,9),(7,9),(7,10),(9,10),
        (4,11),(8,11),(9,11),(3,12),(8,12),(10,12),(11,12)]
succ = {i: set() for i in range(1, 13)}
for a, b in decl: succ[a].add(b)
def reach(a, b, skip):
    stack = [x for x in succ[a] if (a, x) != skip]; seen = set()
    while stack:
        x = stack.pop()
        if x == b: return True
        if x in seen: continue
        seen.add(x); stack.extend(succ[x])
    return False
direct = [(a, b) for a, b in decl if not reach(a, b, (a, b))]
print(f"  声明的依赖 {len(decl)} 条，传递约简后 {len(direct)} 条: {direct}")
pred = {i: set() for i in range(1, 13)}
for a, b in decl: pred[b].add(a)
def closure(t):
    out = set(); stack = list(pred[t])
    while stack:
        x = stack.pop()
        if x not in out: out.add(x); stack.extend(pred[x])
    return sorted(out)
for t in (3, 6, 8, 9, 11, 12):
    print(f"  读第 {t} 章之前最少要读: {closure(t)}")
depth = {}
def d(i):
    if i not in depth: depth[i] = 0 if not pred[i] else 1 + max(d(j) for j in pred[i])
    return depth[i]
print("  层:", {i: d(i) for i in range(1, 13)}, " 最长链的章数:", max(d(i) for i in range(1, 13)) + 1)

print("B5 形式命题计数（第 3 节内，按“类型 + 编号”去重：同一条陈述的小节标题与粗体重述只算一条）")
PAT = re.compile(r"^(?:#{3,4}\s+(?:[0-9.]+[\s　]+)?|(?:> )?(?:- )?\*\*)(定理|命题|引理|推论|事实)\s*([0-9]+(?:\.[0-9]+)?|[A-Z])?", re.M)
total = 0
for f in sorted(glob.glob(os.path.join(D, "vol*.md"))):
    s = open(f, encoding="utf-8").read()
    sec = s[s.find("\n## 3"):s.find("\n## 4")]
    keys = []
    for m in PAT.finditer(sec):
        k = m.group(1) + (m.group(2) or "")
        if k not in keys: keys.append(k)
    total += len(keys)
    print(f"  {os.path.basename(f)[5:9]}: {len(keys)} 条 {' '.join(keys)}")
print(f"  合计 {total} 条")
