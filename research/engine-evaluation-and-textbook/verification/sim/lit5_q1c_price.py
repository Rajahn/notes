"""报告 01 第 5 节用到的“到目标的距离”：对第 9 章规模例的候选与 V6、V8，调用仓库 choose.corrections_to_goal。

每行依次是：名字、TP、FP、FN（可见集 96 个正例）、L2 = 2FP + FN、到双 80% 最少要改正的案例数，
以及误报额度 floor(s/p0)，其中余量 s = 0.2 TP − 0.8 FP。检查集（44 个正例）只列到目标的距离。
只读导入仓库函数。运行：python3 -B lit5_q1c_price.py > lit5_q1c_price.out
"""
import math
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import choose  # noqa: E402

GOAL = {'precision': Fr(4, 5), 'recall': Fr(4, 5)}
NPOS = 96
for name, tp, fp in (('P0', 38, 7), ('A', 60, 0), ('E', 74, 12), ('X', 78, 19), ('B', 96, 25), ('D', 88, 50),
                     ('V6', 49, 7), ('V8', 41, 8)):
    fn = NPOS - tp
    allowance = math.floor((Fr(1, 5) * tp - Fr(4, 5) * fp) / Fr(4, 5))
    print(name, tp, fp, fn, 'L2=', 2 * fp + fn, choose.corrections_to_goal(tp, fp, fn, GOAL), allowance)
for name, tp, fp in (('P0check', 18, 4), ('V6check', 26, 5), ('V8check', 22, 5)):
    print(name, choose.corrections_to_goal(tp, fp, 44 - tp, GOAL))
