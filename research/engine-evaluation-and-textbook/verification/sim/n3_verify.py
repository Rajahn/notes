#!/usr/bin/env python3
"""N3 数值核对：旧笔记若干数字 + 复盘文档中的实验数字 + 诊断里用到的桥接计算。
用法：python3 -I n3_verify.py    （纯标准库，确定性，无随机）"""
from itertools import product
from math import comb, log, exp, ceil, sqrt
from fractions import Fraction as F

def h(t): print('\n## ' + t)

# ---------- 1. 第 34 章世界模型 W（34-*.md:108-117）----------
h('ch34 世界模型 W：2^7 单元枚举')
pr = dict(UP=F(1,10), U1=F(1,2), U2=F(12,100), U3=F(9,10), U4=F(6,10), U5=F(5,100), U6=F(1,2))
names = list(pr)
def solve(u, doP=None):
    P = u['UP'] if doP is None else doP
    B = (P and u['U1']) or u['U2']
    C = (B and u['U3']) or (P and u['U4']) or u['U5']
    A = B or P or u['U6']
    return dict(P=int(bool(P)), B=int(bool(B)), C=int(bool(C)), A=int(bool(A)))
cells = []
for bits in product([0,1], repeat=7):
    u = dict(zip(names, bits)); w = F(1)
    for k,b in u.items(): w *= pr[k] if b else 1-pr[k]
    cells.append((u, w))
def post(ev):
    z = sum(w for u,w in cells if ev(solve(u), u)); return z
e1 = lambda v,u: v['P']==1 and v['B']==1
z1 = post(e1)
cf1 = sum(w for u,w in cells if e1(solve(u),u) and solve(u,0)['B']==1)/z1
print('Pr(B_{P=0}=1 | P=1,B=1) =', float(cf1), '（笔记 34:182 写 0.214）')
print('Pr(B=1 | do(P=0)) =', float(sum(w for u,w in cells if solve(u,0)['B']==1)), '（笔记 0.12）')
e2 = lambda v,u: v['P']==1 and v['B']==1 and v['C']==1
z2 = post(e2)
g = lambda f: float(sum(w for u,w in cells if e2(solve(u),u) and f(u))/z2)
print('Pr(U2∧U3|e) =', round(g(lambda u:u['U2'] and u['U3']),4), '；Pr(U5|e) =', round(g(lambda u:u['U5']),4), '（笔记 34:243 写 0.200 / 0.052）')
print('Pr(C_{P=0}=1|e) =', round(g(lambda u: solve(u,0)['C']==1),4), '（笔记 34:244 写 0.242）')
print('Pr(C=1|do(P=0)) =', round(float(sum(w for u,w in cells if solve(u,0)['C']==1)),4), '（笔记 34:246 写 0.153）')
zc = post(lambda v,u: v['C']==1)
gc = lambda f: float(sum(w for u,w in cells if solve(u)['C']==1 and f(u))/zc)
pu2, pu5, pj = gc(lambda u:u['U2']), gc(lambda u:u['U5']), gc(lambda u:u['U2'] and u['U5'])
print(f'在 C=1 中：Pr(U2)={pu2:.3f} Pr(U5)={pu5:.3f} 联合={pj:.3f} 乘积={pu2*pu5:.3f}（笔记 34:248 写 0.500/0.229/0.027/0.114）')
print('Pr(C=1|B=0) =', round(float(sum(w for u,w in cells if solve(u)['B']==0 and solve(u)['C']==1)/sum(w for u,w in cells if solve(u)['B']==0)),3), '（笔记 34:124 写 0.080）')

# ---------- 2. 复盘文档中的实验数字 ----------
h('复盘文档数字复算')
print('盲标 0/5:', round(534/760*100,2), '1-4:', round(86/760*100,2), '5/5:', round(140/760*100,2))
print('单标注员精确率 49/(49+13) =', round(49/62*100,2))
print('visible+check =', 450+224, '；check 一个正例 =', round(100/44,2), 'pp')
for name,tp,fp,fn in [('P0 visible',38,7,58),('P0 check',18,4,26),('V8 visible',41,8,55),('V8 check',22,5,22),('V6 visible',49,7,47),('V6 check',26,5,18)]:
    print(f'{name}: P={tp/(tp+fp)*100:.2f}% R={tp/(tp+fn)*100:.2f}% L2={2*fp+fn}')

# ---------- 3. 双 80% 可行域在 (FP,FN) 平面上 ----------
h('双 80% 可行域（check，正例 44）')
POS = 44
# 精确率 >= p  <=>  TP >= p/(1-p)·FP  <=>  (p/(1-p))FP + FN <= POS
print('精确率>=80% <=> 4·FP + FN <= 44；召回>=80% <=> FN <= 8.8 即 FN <= 8')
print('满足召回的最少 TP =', ceil(0.8*POS), '；此时允许的最多 FP =', (POS-8)//4)
print('V6 check：4·5+18 =', 4*5+18, '(<=44 精确率过)；FN=18 >8 (召回不过)；离可行域还差 TP +', ceil(0.8*POS)-26)
# 玩具三点：加权和永远选不到唯一可行点
pts = {'C':(1,14), 'E':(14,2), 'D':(9,8)}
for k,(fp,fn) in pts.items():
    tp = POS-fn
    print(f'{k}: FP={fp} FN={fn} TP={tp} P={tp/(tp+fp):.4f} R={tp/POS:.4f} L2={2*fp+fn} 双80%可行={tp/(tp+fp)>=0.8 and tp/POS>=0.8}')
picked = set()
for i in range(1,2000):
    a = i/2000  # 权重 a·FP + (1-a)·FN
    best = min(pts, key=lambda k: a*pts[k][0]+(1-a)*pts[k][1]); picked.add(best)
print('扫 1999 个正权重 a·FP+(1-a)·FN，被选中的点：', sorted(picked), '（D 从未被选中）')
print('0.45C+0.55E =', (0.45*1+0.55*14, 0.45*14+0.55*2), '严格支配 D=(9,8)')

# ---------- 4. 稀疏模块：零命中早停 ----------
h('稀疏模块：随机 48 例、基率约 1.5%')
p = 0.015
print('E[命中] =', 48*p, '；Pr(0 命中 | 模块完美、基率 1.5%) =', round((1-p)**48,4))
print('要以 95% 概率至少见到 1 个载体，随机抽样需 n =', ceil(log(0.05)/log(1-p)))
print('0/48 的单侧 95% Clopper–Pearson 上界 =', round(1-0.05**(1/48),4))
print('贝叶斯因子（"模块有效" vs "模块无效"，观测 0/48）=', round((1-p)**48,4), '→ 先验 1:1 时后验有效概率', round((1-p)**48/(1+(1-p)**48),3))
for n in (24,48,96,200):
    print(f'  n={n}: Pr(0 命中)={(1-p)**n:.3f}')

h('配对精确符号检验（McNemar）')
def mcnemar_two_sided(b,c):
    n=b+c; k=min(b,c)
    return min(1.0, 2*sum(comb(n,i) for i in range(k+1))/2**n)
print('2:0 双侧 p =', mcnemar_two_sided(2,0))
print('Tarone：n 个不一致对的最小可达双侧 p：', {n: mcnemar_two_sided(n,0) for n in range(1,8)})
print('最少需要多少个同向不一致对才可能 p<=0.05：', min(n for n in range(1,20) if mcnemar_two_sided(n,0)<=0.05))
print('第 38 章 638-644：21:9 p =', round(mcnemar_two_sided(21,9),4), '；24:6 p =', round(mcnemar_two_sided(24,6),4))

# ---------- 5. 第 40 章 SPRT（40-*.md:573-609）----------
h('ch40 SPRT 0.8 vs 0.9，A=19')
p0,p1=0.8,0.9
den = log(p1/p0)+log((1-p0)/(1-p1))
print('斜率 =', round(log((1-p0)/(1-p1))/den,4), '截距 =', round(log(19)/den,3), '（笔记写 0.8548 / 3.631）')

# ---------- 6. 第 44 章与第 48 章是同一个命题 ----------
h('ch44 模块替换值 ≡ ch48 命题 48.5')
v = {(): 0, ('b',): 27, ('p',): 19, ('b','p'): 41}
G = v[('b','p')]; I = G - v[('b',)] - v[('p',)]
a_b, a_p = v[('b',)], v[('p',)]
l_b, l_p = G - v[('p',)], G - v[('b',)]
print('I =', I, '；逐个加入 a =', (a_b,a_p), '和', a_b+a_p, '= G-I', G-I)
print('留一 ℓ =', (l_b,l_p), '和', l_b+l_p, '= G+I', G+I)
print('Shapley = (a+ℓ)/2 =', ((a_b+l_b)/2, (a_p+l_p)/2), '（笔记 44:451 写 24.5 / 16.5）')

# ---------- 7. 第 46 章比特汇率 ----------
h('ch46 比特汇率 ln2/(2ε²)')
for eps in (0.05,0.02):
    print(eps, round(log(2)/(2*eps**2),1), '；可实现情形 ln2/ε =', round(log(2)/eps,1))
# 本项目尺度：check 上 1 个正例 = 2.27pp
print('check 集 224 例时，霍夫丁余量（L=0, δ=0.05）=', round(sqrt(log(1/0.05)/(2*224)),4), '；每多 1 比特余量变为', round(sqrt((log(2)+log(20))/(2*224)),4))
