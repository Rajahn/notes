#!/usr/bin/env python3
"""报告 04 第 2 节：第一批修复里“输出没有变化的候选不算通过”这条规则值多少。

在 sim/a2/s3_sequential.py 的同一个生成模型上（见 sim/a2/model.py 的说明），比较三种检查集规则：
  current : 现行规则，代价未增即通过（2*b_c - a_c <= 0），平局也算；
  changed : 现行规则，另要求检查集上至少有一例输出发生变化（a_c + b_c >= 1），否则答复 NO_EVIDENCE、不采用；
  strict  : 代价必须严格下降（2*b_c - a_c <= -1）。
候选类型与 s3_sequential 相同：good（q=0.85，召回 +5pp）、patch（只为可见集 4 个漏判写的补丁，检查集误报率 1%）、
noise（可见集上 20 选 1 的无效分支，q=0.5）。蒙特卡洛 200,000 次，固定种子。需要 numpy 与 scipy。

运行：python3 -B parta04_gate_variants.py > parta04_gate_variants.out
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'a2'))
from model import VIS, CHK, mech, mech_fire, POP_TN, pmf  # noqa: E402

R = 200_000
EPS, MS, G = 1, 3, 0.10
rho_g, phi_g = mech(0.85, 0.05)
rho_n, phi_n = mech_fire(0.5, 10)
PHI_PATCH, K_PATCH = 0.01, 4


def run(kinds, rule, rng):
    tpv = np.full(R, VIS['tp']); fpv = np.full(R, VIS['fp']); fnv = np.full(R, VIS['fn']); tnv = np.full(R, VIS['tn'])
    tpc = np.full(R, CHK['tp']); fpc = np.full(R, CHK['fp']); fnc = np.full(R, CHK['fn']); tnc = np.full(R, CHK['tn'])
    adopted = np.zeros((R, 3), int)
    noev = np.zeros(R, int)
    true_tp = np.zeros(R); true_fp = np.zeros(R)
    for t in range(kinds.shape[1]):
        kind = kinds[:, t]
        av = np.zeros(R, int); bv = np.zeros(R, int); ac = np.zeros(R, int); bc = np.zeros(R, int)
        g = kind == 0
        av[g] = rng.binomial(fnv[g], rho_g); bv[g] = rng.binomial(tnv[g], phi_g)
        ac[g] = rng.binomial(fnc[g], rho_g); bc[g] = rng.binomial(tnc[g], phi_g)
        p = kind == 1
        av[p] = np.minimum(K_PATCH, fnv[p]); bv[p] = 0
        ac[p] = 0; bc[p] = rng.binomial(tnc[p], PHI_PATCH)
        n = np.nonzero(kind == 2)[0]
        if len(n):
            A = rng.binomial(np.repeat(fnv[n][:, None], 20, 1), rho_n)
            B = rng.binomial(np.repeat(tnv[n][:, None], 20, 1), phi_n)
            D = np.where((A >= MS) & (A - 2 * B > EPS), A - 2 * B, -10**6)
            j = D.argmax(1)
            av[n] = A[np.arange(len(n)), j]; bv[n] = B[np.arange(len(n)), j]
            ac[n] = rng.binomial(fnc[n], rho_n); bc[n] = rng.binomial(tnc[n], phi_n)
        chosen = (av >= MS) & (av - 2 * bv > EPS)
        ntpv, nfpv, ntpc, nfpc = tpv + av, fpv + bv, tpc + ac, fpc + bc
        gp = ntpv / (ntpv + nfpv) - ntpc / (ntpc + nfpc)
        gr = ntpv / VIS['pos'] - ntpc / CHK['pos']
        gaps = (gp <= G + 1e-12) & (gr <= G + 1e-12)
        if rule == 'current':
            cost_ok = (2 * bc - ac) <= 0
        elif rule == 'changed':
            cost_ok = ((2 * bc - ac) <= 0) & ((ac + bc) >= 1)
        elif rule == 'strict':
            cost_ok = (2 * bc - ac) <= -1
        else:
            raise ValueError(rule)
        noev += (chosen & ((ac + bc) == 0)).astype(int)
        adopt = chosen & cost_ok & gaps
        for k in range(3):
            adopted[:, k] += adopt & (kind == k)
        tpv = np.where(adopt, ntpv, tpv); fpv = np.where(adopt, nfpv, fpv)
        fnv = np.where(adopt, fnv - av, fnv); tnv = np.where(adopt, tnv - bv, tnv)
        tpc = np.where(adopt, ntpc, tpc); fpc = np.where(adopt, nfpc, fpc)
        fnc = np.where(adopt, fnc - ac, fnc); tnc = np.where(adopt, tnc - bc, tnc)
        add_tp = np.select([kind == 0, kind == 1, kind == 2], [84 * rho_g, 0.0, 84 * rho_n])
        add_fp = np.select([kind == 0, kind == 1, kind == 2], [POP_TN * phi_g, POP_TN * PHI_PATCH, POP_TN * phi_n])
        true_tp += adopt * add_tp; true_fp += adopt * add_fp
    pop_tp, pop_fp = 56 + true_tp, 11 + true_fp
    return dict(adopted=adopted, noev=noev, check_L=2 * fpc + fnc,
                pop_L224=(2 * pop_fp + (140 - pop_tp)) * 224 / 674,
                pop_P=pop_tp / (pop_tp + pop_fp), pop_R=pop_tp / 140)


def report(name, kinds_fn):
    print('--', name)
    for rule in ('current', 'changed', 'strict'):
        rng = np.random.default_rng(20261209)
        s = run(kinds_fn(rng), rule, rng)
        a = s['adopted']
        print('   %-8s 采用好机制 %.3f 个，采用垃圾 %.3f 个，至少采用一个垃圾 %.4f；检查集显示代价 %.2f，真实代价(每 224 例) %.2f；'
              '真实精确率 %.4f 召回 %.4f；无变化的送审 %.3f 次' % (
                  rule, a[:, 0].mean(), a[:, 1:].sum(1).mean(), (a[:, 1:].sum(1) >= 1).mean(),
                  s['check_L'].mean(), s['pop_L224'].mean(), s['pop_P'].mean(), s['pop_R'].mean(), s['noev'].mean()))


print('P0 的真实代价（每 224 例）: %.2f；检查集显示 34' % ((2 * 11 + 84) * 224 / 674))
print('good: rho=%.4f phi=%.5f；noise: rho=%.4f phi=%.5f；patch: k=%d phi=%.3f' % (
    rho_g, phi_g, rho_n, phi_n, K_PATCH, PHI_PATCH))
order = np.array([0, 0, 0] + [1] * 5 + [2] * 4)
report('A1: 12 个窄补丁', lambda rng: np.ones((R, 12), int))
report('A2: 12 个“20 选 1”的噪声分支', lambda rng: np.full((R, 12), 2))
report('B: 3 个好机制 + 5 个补丁 + 4 个噪声分支（随机次序）',
       lambda rng: np.array([rng.permutation(order) for _ in range(R)]))
report('D: 只送 3 个好机制', lambda rng: np.zeros((R, 3), int))
report('C: 12 个好机制', lambda rng: np.zeros((R, 12), int))

print()
print('== 单个候选在检查集上的通过率（不含落差条件；精确计算，父版为 P0）==')


def single(rho, phi, label):
    ac, pac = pmf(CHK['fn'], rho)
    bc, pbc = pmf(CHK['tn'], phi)
    AC, BC = np.meshgrid(ac, bc, indexing='ij')
    P = pac[:, None] * pbc[None, :]
    cur = float((P * ((2 * BC - AC) <= 0)).sum())
    chg = float((P * (((2 * BC - AC) <= 0) & ((AC + BC) >= 1))).sum())
    stt = float((P * ((2 * BC - AC) <= -1)).sum())
    tie0 = float((P * ((AC + BC) == 0)).sum())
    print(' %-34s 现行 %.3f | 要求有变化 %.3f | 严格下降 %.3f | 完全无变化的概率 %.3f' % (label, cur, chg, stt, tie0))


single(*mech(0.85, 0.05), 'good  q=0.85 召回+5pp')
single(*mech(0.85, 0.02), 'good  q=0.85 召回+2pp')
single(*mech(1.00, 0.02), 'good  q=1.00 召回+2pp')
single(*mech(2 / 3, 0.05), '保本  q=2/3  召回+5pp')
single(*mech_fire(0.5, 10), '有害  q=0.5  可见集命中 10 例')
single(0.0, PHI_PATCH, '窄补丁（检查集无增益，误报率 1%）')
single(0.0, 0.005, '窄补丁（检查集无增益，误报率 0.5%）')

print()
print('== 可见集上“多选一”的假通过率与窗口（精确计算，父版为 P0；choose 的条件为 a_v>=3 且 a_v-2*b_v>eps）==')


def choose_pass(rho, phi, eps, min_support=3):
    av, pav = pmf(VIS['fn'], rho)
    bv, pbv = pmf(VIS['tn'], phi)
    AV, BV = np.meshgrid(av, bv, indexing='ij')
    P = pav[:, None] * pbv[None, :]
    return float((P * ((AV >= min_support) & ((AV - 2 * BV) > eps))).sum())


rn, pn = mech_fire(0.5, 10)
rg, pg = mech(0.85, 0.05)
rs, ps = mech(0.85, 0.02)
base = choose_pass(rn, pn, 1)
print(' 单个无效分支（q=0.5，可见集期望命中 10 例）在 eps=1 时通过 choose 的概率 %.4f' % base)
for eps in (1, 2, 3, 4, 5, 6):
    p1 = choose_pass(rn, pn, eps)
    row = '  '.join('%d 选 1: %.3f' % (m, 1 - (1 - p1) ** m) for m in (5, 20, 100))
    print(' eps=%d: 无效分支单个 %.4f；%s；好机制(+5pp) %.3f；小机制(+2pp) %.3f' % (
        eps, p1, row, choose_pass(rg, pg, eps), choose_pass(rs, ps, eps)))
for m in (5, 20, 100):
    for eps in range(1, 40):
        p1 = choose_pass(rn, pn, eps)
        if 1 - (1 - p1) ** m <= base + 1e-12:
            print(' 试过 %d 个变体：把“至少一个无效分支过关”压回单个候选的水平（%.4f）需要 eps>=%d；'
                  '此时好机制(+5pp)通过 %.3f，小机制(+2pp)通过 %.3f' % (
                      m, base, eps, choose_pass(rg, pg, eps), choose_pass(rs, ps, eps)))
            break
