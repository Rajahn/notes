"""第 1、11、13 章：应支持的申请占比一变，同一套程序的精度就跟着变。

程序的两个性质固定不变：
  召回   = 应支持的里面，程序支持了多少
  误判率 = 不应支持的里面，程序错误支持了多少
精度 = 占比×召回 / (占比×召回 + (1-占比)×误判率)
"""
from common import pct


def precision(share, recall, fpr):
    hit = share * recall
    wrong = (1 - share) * fpr
    return hit / (hit + wrong)


def max_fpr(share, recall, target):
    """要让精度不低于 target，误判率最多是多少。"""
    return share * recall * (1 - target) / (target * (1 - share))


print("召回 70%、误判率 2% 固定不变，只改变占比")
print("占比      精度      每 1000 件：判对 / 误判")
for share in (0.05, 0.10, 0.163, 0.20, 0.315, 0.50):
    p = precision(share, 0.70, 0.02)
    print(f"{pct(share):>6}  {pct(p):>7}      {1000*share*0.7:6.1f} / {1000*(1-share)*0.02:5.1f}")

print()
print("要让精度达到 90%（召回 70%），误判率最多允许多少")
for share in (0.05, 0.10, 0.163, 0.20, 0.315, 0.50):
    print(f"占比 {pct(share):>6} → 误判率 ≤ {pct(max_fpr(share, 0.70, 0.90), 2)}")
