"""第 1 章新增数字核算。python3 -B ch01.py > ch01.out"""
import sys, itertools, random
from fractions import Fraction as Fr
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import objective as obj
from scipy import stats

T, F, U = 'T', 'F', 'U'
V3 = (T, F, U)
def k_not(a): return {T: F, F: T, U: U}[a]
def k_and(a, b): return F if F in (a, b) else (T if (a, b) == (T, T) else U)
def k_or(a, b): return T if T in (a, b) else (F if (a, b) == (F, F) else U)
def compl(v): return (T, F) if v == U else (v,)

print('== 1 三值真值表，并核对"逐联结词=全部补全一致才取值" ==')
for name, op in (('and', k_and), ('or', k_or)):
    print(' ', name, [(a, b, op(a, b)) for a in V3 for b in V3])
    bad = 0
    for a in V3:
        for b in V3:
            outs = {op(x, y) for x in compl(a) for y in compl(b)}
            sup = outs.pop() if len(outs) == 1 else U
            bad += sup != op(a, b)
    print('   与补全一致性不符格数:', bad)
print('  not', [(a, k_not(a)) for a in V3])

print('== 2 八案例，用仓库 objective.classify 记账（w_FP=2, w_FN=1） ==')
O = obj.Objective({'output': 'liable', 'positive': [True], 'costs': {'false_positive': 2, 'false_negative': 1}})
def score(cases, outs, label):
    rows = []
    for (cid, d, b, y), o in zip(cases, outs):
        case = {'case': str(cid), 'expected': {'liable': bool(y)}}
        pred = {'status': 'unresolved', 'value': None} if o == U else {'status': 'resolved', 'value': o == T}
        rows.append(obj.classify(case, pred, O))
    tp = sum(r['expected_positive'] and r['predicted_positive'] for r in rows)
    fp = sum(r['predicted_positive'] and not r['expected_positive'] for r in rows)
    fn = sum(r['expected_positive'] and not r['predicted_positive'] for r in rows)
    un = sum(r['unresolved'] for r in rows)
    L = sum(Fr(r['cost']) for r in rows)
    npos = sum(c[3] for c in cases)
    prec = Fr(tp, tp + fp) if tp + fp else None
    print('  %-28s 输出=%s TP=%d FP=%d FN=%d 未决=%d 精确率=%s 召回=%s L=%s' % (label, ''.join(outs), tp, fp, fn, un, prec, Fr(tp, npos), L))
    return dict(tp=tp, fp=fp, fn=fn, un=un, L=L)

cases8 = [(1, T, F, 1), (2, T, F, 1), (3, T, U, 1), (4, U, F, 1), (5, T, U, 0), (6, T, T, 0), (7, U, T, 0), (8, F, U, 0)]
def strategies(cases):
    kle = [k_and(d, k_not(b)) for (_, d, b, _) in cases]
    fill = [k_and(F if d == U else d, k_not(F if b == U else b)) for (_, d, b, _) in cases]
    innerB = [k_and(d, k_not(T if b == U else b)) for (_, d, b, _) in cases]
    exitT = [T if o == U else o for o in kle]
    exitF = [F if o == U else o for o in kle]
    return kle, fill, innerB, exitT, exitF
names = ('保留未决(Kleene)', '未知一律当否', '只B未知当是(D未知保留)', '出口 $default if_unknown:true', '出口 $default if_unknown:false')
for nm, o in zip(names, strategies(cases8)):
    score(cases8, o, nm)
print('  只看已解析案例的精确率(Kleene): TP=2 FP=0 →', Fr(2, 2))
print('  吸收元定值的案例(另一事实无需知道):', [c for (c, d, b, _) in cases8 if d == F or b == T])

print('== 3 (D=T,B=U) 格与出口未决池 ==')
def cell_costs(pos, neg, wfp=2, wfn=1):
    return dict(liable=wfp * neg, not_liable=wfn * pos, unresolved=wfp * neg + wfn * pos)
print('  8例格: 案3(+),案5(-):', cell_costs(1, 1))
print('  8例出口未决池 案3,4(+),案5(-): q=', Fr(2, 3), cell_costs(2, 1))
for q in (Fr(1, 2), Fr(2, 3), Fr(3, 4)):
    print('  q=%s 每例: 判责 %s 不判责 %s 未决 %s' % (q, 2 * (1 - q), q, 2 * (1 - q) + q))

print('== 4 单调性：Kleene 已定值在所有补全下不变；内层 $default 会翻转 ==')
def refinements(d, b):
    return [(x, y) for x in compl(d) for y in compl(b)]
for (c, d, b, y) in cases8:
    k = k_and(d, k_not(b))
    vals = {k_and(x, k_not(z)) for x, z in refinements(d, b)}
    inner = k_and(d, k_not(T if b == U else b))
    inner_ref = {k_and(x, k_not(z)) for x, z in refinements(d, b)}
    print('  案%d D=%s B=%s Kleene=%s 补全结果集=%s | 内层B默认真=%s 补全结果集=%s' % (c, d, b, k, sorted(vals), inner, sorted(inner_ref)))

print('== 5 定理2: (c and X) or (not c and X)；read-once 穷举检验 ==')
c, X = U, T
print('  Kleene:', k_or(k_and(c, X), k_and(k_not(c), X)), ' 补全:', [k_or(k_and(cc, X), k_and(k_not(cc), X)) for cc in (T, F)])
print('  b or not b, b=U:', k_or(U, k_not(U)))
def gen(n_leaves, vars_):
    # 所有以 n_leaves 个叶子组成的二叉 and/or 树，叶子可带 not
    if n_leaves == 1:
        for v in vars_:
            yield ('v', v); yield ('not', ('v', v))
        return
    for k in range(1, n_leaves):
        for l in gen(k, vars_):
            for r in gen(n_leaves - k, vars_):
                for op in ('and', 'or'):
                    yield (op, l, r)
def ev(f, s):
    if f[0] == 'v': return s[f[1]]
    if f[0] == 'not': return k_not(ev(f[1], s))
    a, b = ev(f[1], s), ev(f[2], s)
    return k_and(a, b) if f[0] == 'and' else k_or(a, b)
def leaves(f):
    if f[0] == 'v': return [f[1]]
    if f[0] == 'not': return leaves(f[1])
    return leaves(f[1]) + leaves(f[2])
stats_ = {True: [0, 0, 0], False: [0, 0, 0]}  # 公式数, 赋值数, 不完备次数
vars_ = 'pqr'
for n in (1, 2, 3):
    for f in gen(n, vars_):
        ls = leaves(f); ro = len(ls) == len(set(ls)); vs = sorted(set(ls))
        stats_[ro][0] += 1
        for assign in itertools.product(V3, repeat=len(vs)):
            s = dict(zip(vs, assign)); stats_[ro][1] += 1
            k = ev(f, s)
            outs = {ev(f, dict(zip(vs, full))) for full in itertools.product(*[compl(a) for a in assign])}
            assert k == U or outs == {k}, '可靠性失败'
            if k == U and len(outs) == 1: stats_[ro][2] += 1
print('  三变量、至多3个叶子: read-once 公式数=%d 赋值数=%d 不完备次数=%d' % tuple(stats_[True]))
print('                         非read-once 公式数=%d 赋值数=%d 不完备次数=%d' % tuple(stats_[False]))
print('  补全枚举次数 2^k: k=10 →', 2 ** 10, ' k=20 →', 2 ** 20)

print('== 6 引擎四态（按 semantics.md 规则）==')
SEV = {'a': 1, 'u': 2, 'e': 3}
def known(x): return x in ('T', 'F')
def merge(*xs):
    nk = [x for x in xs if not known(x)]
    return max(nk, key=lambda s: SEV[s])
def e_and(*xs):
    if 'F' in xs: return 'F'
    return 'T' if all(x == 'T' for x in xs) else merge(*xs)
def e_or(*xs):
    if 'T' in xs: return 'T'
    return 'F' if all(x == 'F' for x in xs) else merge(*xs)
def e_not(x): return {'T': 'F', 'F': 'T'}.get(x, x)
def e_if(c, y, n):
    if c == 'T': return y
    if c == 'F': return n
    return y if y == n else c
def e_default(x, if_unknown=None, if_absent=None):
    if x == 'a' and if_absent is not None: x = if_absent
    if x == 'u' and if_unknown is not None: return if_unknown
    return x
V5 = ('T', 'F', 'u', 'a', 'e')
proj = lambda x: x if known(x) else U
mism = sum(proj(e_and(a, b)) != k_and(proj(a), proj(b)) for a in V5 for b in V5) + \
       sum(proj(e_or(a, b)) != k_or(proj(a), proj(b)) for a in V5 for b in V5)
print('  投影到 Kleene 后 and/or 不一致格数 (共 50):', mism)
print('  文档例: e and F=%s, T and u=%s, u and a=%s, a or e=%s, not a=%s, e or T=%s, a or u=%s' % (
    e_and('e', 'F'), e_and('T', 'u'), e_and('u', 'a'), e_or('a', 'e'), e_not('a'), e_or('e', 'T'), e_or('a', 'u')))
x, y, z = 'u', 'T', 'e'
print('  分配律 x=u,y=T,z=e: 左', e_and(x, e_or(y, z)), ' 右', e_or(e_and(x, y), e_and(x, z)))
x, y = 'u', 'e'
print('  吸收律 x=u,y=e: x and (x or y)=', e_and(x, e_or(x, y)), ' x=', x)
print('  $if u then e else F =', e_if('u', 'e', 'F'), ' ; u and e =', e_and('u', 'e'))
# 命题 4 的穷举：投影后恒等；状态标签上的反例都含两种不同的非 known；出口层的反例都同时含 error 与未决状态
exit_of = lambda x: x if known(x) else ('error' if x == 'e' else 'unresolved')
for nm, k, fn in (('分配律', 3, lambda x, y, z: (e_and(x, e_or(y, z)), e_or(e_and(x, y), e_and(x, z)))),
                  ('吸收律', 2, lambda x, y: (e_and(x, e_or(x, y)), x)),
                  ('$if c then y else F 与 c and y', 2, lambda c, y: (e_if(c, y, 'F'), e_and(c, y)))):
    cnt = [0, 0, 0, 0]; bad = []  # 投影不等, 标签不等, 出口不等, 出口不等且不含 error
    for args in itertools.product(V5, repeat=k):
        l, r = fn(*args)
        cnt[0] += proj(l) != proj(r)
        if l != r:
            cnt[1] += 1
            assert len({s for s in args if not known(s)}) >= 2
        if exit_of(l) != exit_of(r):
            cnt[2] += 1; cnt[3] += 'e' not in args; bad.append(''.join(args))
            assert 'e' in args and ('u' in args or 'a' in args)
    print('  %s：赋值 %d 组，投影后不等 %d，状态标签不等 %d，出口层不等 %d（其中不含 error 的 %d）：%s' % ((nm, len(V5) ** k) + tuple(cnt) + (' '.join(bad),)))
# 严重度不是信息序
print('  $default(u and a, if_unknown:T)=', e_default(e_and('u', 'a'), if_unknown='T'),
      ' u→T:', e_default(e_and('T', 'a'), if_unknown='T'), ' u→F:', e_default(e_and('F', 'a'), if_unknown='T'))
print('  $default(x, if_unknown:T): x=u →', e_default('u', if_unknown='T'), '; x=F →', e_default('F', if_unknown='T'))

print('== 7 练习 L1 八个表达式 ==')
def refine_all(fn, slots):
    # slots: 原始非 known 值列表；每个非 known 可细化为 T/F（其余不变）
    res = set()
    for combo in itertools.product(*[(s, 'T', 'F') if not known(s) else (s,) for s in slots]):
        res.add(fn(*combo))
    return sorted(res)
items = [
    ('e and false', lambda e: e_and(e, 'F'), ['e']),
    ('true and u', lambda u: e_and('T', u), ['u']),
    ('a or e', lambda a, e: e_or(a, e), ['a', 'e']),
    ('not a', lambda a: e_not(a), ['a']),
    ('$if u then X else X (X=true)', lambda u: 'T', ['u']),
    ('$default(u and a, if_unknown:true)', lambda u, a: e_default(e_and(u, a), if_unknown='T'), ['u', 'a']),
    ('$if u then true else false', lambda u: e_if(u, 'T', 'F'), ['u']),
    ('$default(e or u, if_unknown:false)', lambda e, u: e_default(e_or(e, u), if_unknown='F'), ['e', 'u']),
]
for nm, fn, slots in items:
    print('  %-40s 现值=%s  细化后可能值=%s' % (nm, fn(*slots), refine_all(fn, slots)))
print('  #6 只细化 u→T:', e_default(e_and('T', 'a'), if_unknown='T'))

print('== 8 练习 L2：追加两例 (D=T,B=U,有责) ==')
cases10 = cases8 + [(9, T, U, 1), (10, T, U, 1)]
for nm, o in zip(names, strategies(cases10)):
    score(cases10, o, nm)
q = Fr(3, 4)
print('  格(案3,5,9,10): q=', q, cell_costs(3, 1))
for wfp, wfn in ((1, 1), (2, 1), (3, 1), (4, 1)):
    print('  w_FP:w_FN=%d:%d  每例 判责=%s 不判责=%s 保本点=%s 判责更优=%s' % (wfp, wfn, wfp * (1 - q), wfn * q, Fr(wfp, wfp + wfn), wfp * (1 - q) < wfn * q))
print('  2:1 下转人工保本价 c_M < min(2(1-q), q) =', min(2 * (1 - q), q))
# 出口未决池（10 例）
print('  10例出口未决池 案3,4,9,10(+),5(-): q=', Fr(4, 5), cell_costs(4, 1))

print('== 9 练习 L3：假设 $default 触发 9 例中 7 正 2 负 ==')
a, b = 7, 2
print('  ΔL = 2b - a =', 2 * b - a, ' 边际精确率 =', Fr(a, a + b), float(Fr(a, a + b)))
lo = stats.beta.ppf(0.05, a, b + 1)
print('  7/9 单侧95%% Clopper-Pearson 下界 = %.3f' % lo)
tp0, fp0, n_pos = 38, 7, 96
print('  P0 visible 38/7 → 加上后 精确率 %s=%.3f 召回 %s=%.3f' % (Fr(tp0 + a, tp0 + a + fp0 + b), (tp0 + a) / (tp0 + a + fp0 + b), Fr(tp0 + a, n_pos), (tp0 + a) / n_pos))
# 若真实 q = 2/3, 9 例里 >=7 正的概率
p = 2 / 3
print('  真实 q=2/3 时 9 例中正例 ≥7 的概率 = %.3f' % (1 - stats.binom.cdf(6, 9, p)))

print('== 10 陷阱3：B 的读取在全部 8 例上调用失败(error)；案 8 由 D=F 吸收 ==')
outs_engine = []
for (c, d, b, y) in cases8:
    v = e_and({'T':'T','F':'F','U':'u'}[d], e_not('e'))
    outs_engine.append(v)
print('  引擎值:', outs_engine)
def score_states(cases, vals, label):
    rows = []
    for (cid, d, b, y), v in zip(cases, vals):
        case = {'case': str(cid), 'expected': {'liable': bool(y)}}
        if v in ('T', 'F'): pred = {'status': 'resolved', 'value': v == 'T'}
        elif v == 'e': pred = {'status': 'error', 'value': None}
        else: pred = {'status': 'unresolved', 'value': None}
        rows.append(obj.classify(case, pred, O))
    tp = sum(r['expected_positive'] and r['predicted_positive'] for r in rows)
    fp = sum(r['predicted_positive'] and not r['expected_positive'] for r in rows)
    fn = sum(r['expected_positive'] and not r['predicted_positive'] for r in rows)
    tech = sum(r['technical'] for r in rows); un = sum(r['unresolved'] for r in rows)
    L = sum(Fr(r['cost']) for r in rows)
    print('  %-26s TP=%d FP=%d FN=%d 技术失败=%d 未决=%d L=%s' % (label, tp, fp, fn, tech, un, L))
score_states(cases8, outs_engine, '引擎(error 不回退)')
score_states(cases8, ['F' if v == 'e' else v for v in outs_engine], '若 error 也回退成 false')
score_states(cases8, ['T' if v == 'e' else v for v in outs_engine], '若 error 也回退成 true')
