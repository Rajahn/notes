"""各个脚本共用的小函数。只依赖 Python 3 标准库；需要数组运算的脚本另外用 numpy。"""
import math


def binom_pmf(k, n, p):
    """n 次独立试验恰好成功 k 次的概率。"""
    if p <= 0:
        return 1.0 if k == 0 else 0.0
    if p >= 1:
        return 1.0 if k == n else 0.0
    log = (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
           + k * math.log(p) + (n - k) * math.log1p(-p))
    return math.exp(log)


def binom_cdf(k, n, p):
    """成功次数不超过 k 的概率。"""
    return min(1.0, sum(binom_pmf(i, n, p) for i in range(0, k + 1)))


def binom_sf(k, n, p):
    """成功次数至少为 k 的概率。"""
    return min(1.0, sum(binom_pmf(i, n, p) for i in range(k, n + 1)))


def _bisect(func, lo, hi, steps=80):
    for _ in range(steps):
        mid = (lo + hi) / 2
        if func(mid):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def lower_bound(k, n, conf=0.95):
    """单侧精确下限（Clopper–Pearson）：真实比例低于它时，看到 k 次或更多成功的概率不超过 1-conf。"""
    if k == 0:
        return 0.0
    return _bisect(lambda p: binom_sf(k, n, p) > 1 - conf, 0.0, 1.0)


def upper_bound(k, n, conf=0.95):
    """单侧精确上限。"""
    if k == n:
        return 1.0
    return _bisect(lambda p: binom_cdf(k, n, p) < 1 - conf, 0.0, 1.0)


def interval(k, n, conf=0.95):
    """双侧精确区间（Clopper–Pearson）。"""
    side = 1 - (1 - conf) / 2
    return lower_bound(k, n, side), upper_bound(k, n, side)


def pct(x, digits=1):
    return f"{100 * x:.{digits}f}%"


def pad(text, width, right=False):
    """按显示宽度补空格：一个汉字占两格。"""
    text = str(text)
    size = sum(2 if ord(c) > 0x2E7F else 1 for c in text)
    fill = " " * max(0, width - size)
    return fill + text if right else text + fill
