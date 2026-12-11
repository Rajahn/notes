"""第 5 章 factor_capsule@1 算例。decode() 逐行对应
engine/service/src/main/java/dsl/provider/ChoiceDecoder.java:262-294（Capsule.decode），
默认值对应 :241-247。概率线性式，全程 Decimal 精确运算。运行：python3 -B ch05_capsule.py"""
from decimal import Decimal as D
import math

DEFAULTS = dict(prerequisite_floor=D('0.50'), monotonic_slack=D('0.10'), penalty=D('1'),
                unknown_penalty=D('0.25'), no_threshold=D('0.65'))

def decode(target, matrix, cutoff, spec, trace=False):
    p = dict(DEFAULTS); p.update({k: D(str(v)) for k, v in spec.items() if k in DEFAULTS})
    prerequisites = spec.get('prerequisites', []); ladder = spec.get('ladder', []); confounders = spec.get('confounders', [])
    floor, slack, penalty, unknown_penalty, no_threshold = (p['prerequisite_floor'], p['monotonic_slack'],
                                                             p['penalty'], p['unknown_penalty'], p['no_threshold'])
    scores = matrix[target]                                   # :264
    yes = scores['yes']                                       # :265
    negative = scores['no'] >= no_threshold                   # :266
    blocked = False                                           # :269
    for name in prerequisites:                                # :270
        premise = matrix[name]                                # :271
        if premise['yes'] < floor:                            # :272
            blocked = True                                    # :273
            if negative or premise['no'] >= no_threshold:     # :274
                return 'false', None
    if blocked: return 'unknown', None                        # :277
    upper, violation, nxt = yes, D(0), yes                    # :278
    for i in range(len(ladder) - 1, -1, -1):                  # :279
        premise = matrix[ladder[i]]['yes']                    # :280
        upper = min(upper, premise + slack)                   # :281
        violation = violation + max(nxt - premise - slack, D(0))  # :282
        nxt = premise                                         # :283
    max_conf = D(0)                                           # :285
    for name in confounders: max_conf = max(max_conf, matrix[name]['yes'])  # :286
    net = upper - violation - penalty * max_conf - unknown_penalty * scores['unknown']  # :287-291
    parts = dict(upper=upper, violation=violation, max_conf=max_conf, net=net)
    if yes > 0 and net >= cutoff: return 'true', parts        # :292
    return ('false' if negative or max_conf >= no_threshold else 'unknown'), parts  # :293

def ans(y, n, u):
    y, n, u = D(str(y)), D(str(n)), D(str(u))
    assert abs(y + n + u - 1) <= D('0.025')                   # :307 质量容差
    return dict(yes=y, no=n, unknown=u)

def show(label, out):
    v, parts = out
    print('  %-44s -> %-7s %s' % (label, v, '' if parts is None else
          'upper=%s violation=%s maxConf=%s net=%s' % tuple(parts[k] for k in ('upper', 'violation', 'max_conf', 'net'))))

print('== 0. 仓库单测向量（ChoiceDecoderTest.java 数据 214-233，五条解码断言 235-243）')
m = dict(flag=ans('.80', '.10', '.10'), visible=ans('.50', '0', '.50'), broad=ans('.60', '.40', '0'),
         strict=ans('.85', '.15', '0'), other=ans('.066666', '.933334', '0'))
spec = dict(prerequisites=['visible'], ladder=['broad', 'strict'], confounders=['other'], penalty='1.5')
show('other=.066666', decode('flag', m, D('.425'), spec))
m['other'] = ans('.10', '.90', '0'); show('other=.10 (期望 unknown)', decode('flag', m, D('.425'), spec))
m['other'] = ans('.65', '.35', '0'); show('other=.65 (期望 false)', decode('flag', m, D('.425'), spec))
m['visible'] = ans('.20', '.30', '.50'); show('visible yes .20 no .30 (期望 unknown)', decode('flag', m, D('.425'), spec))
m['visible'] = ans('.20', '.65', '.15'); show('visible yes .20 no .65 (期望 false)', decode('flag', m, D('.425'), spec))

print('== 1. 正文 3.6 完整算例：authoring.md 示例参数（penalty 1.5，open_seam 阈值 0.45）')
spec = dict(prerequisites=['seam_visible'], ladder=['edge_anomaly'], confounders=['normal_binding'], penalty='1.5')
base = dict(open_seam=ans('.72', '.18', '.10'), seam_visible=ans('.90', '.05', '.05'),
            edge_anomaly=ans('.80', '.15', '.05'), normal_binding=ans('.10', '.85', '.05'))
show('t=.72/.18/.10 前提.90 阶梯.80 干扰.10', decode('open_seam', base, D('.45'), spec))
for c in ('.20', '.30', '.40', '.66'):
    mm = dict(base); mm['normal_binding'] = ans(c, str(1 - D(c) - D('.05')), '.05')
    show('同上，干扰 yes=%s' % c, decode('open_seam', mm, D('.45'), spec))
mm = dict(base); mm['seam_visible'] = ans('.45', '.40', '.15')
show('同上(干扰.10)，前提 yes=.45 no=.40', decode('open_seam', mm, D('.45'), spec))
mm['seam_visible'] = ans('.45', '.50', '.05'); mm['open_seam'] = ans('.72', '.18', '.10')
show('前提 yes=.45 no=.50', decode('open_seam', mm, D('.45'), spec))
mm['seam_visible'] = ans('.30', '.65', '.05')
show('前提 yes=.30 no=.65', decode('open_seam', mm, D('.45'), spec))
mm = dict(base); mm['seam_visible'] = ans('.49', '.46', '.05'); show('前提 yes=.49（地板 .50）', decode('open_seam', mm, D('.45'), spec))
mm['seam_visible'] = ans('.50', '.45', '.05'); show('前提 yes=.50（地板 .50）', decode('open_seam', mm, D('.45'), spec))

print('== 2. 帐篷（命题 B）：单级阶梯 P_e=.50, s=.10, 无干扰, 目标 unknown=0, 阈值 .45')
spec = dict(ladder=['e'])
for yt in ('.55', '.60', '.70', '.80', '.90', '.99'):
    mm = dict(t=ans(yt, str(1 - D(yt)), '0'), e=ans('.50', '.50', '0'))
    show('P_t=%s' % yt, decode('t', mm, D('.45'), spec))
print('  闭式 net = 2(P_e+s) - P_t（P_t > P_e+s 时）：', [str(2 * (D('.5') + D('.1')) - D(x)) for x in ('.70', '.90')])

print('== 3. 命题 A：线索 K=H∨C，H 与 C 互斥，空阶梯、mu=0、lambda=1、单干扰')
spec = dict(confounders=['c'], unknown_penalty='0')
for yk, yc in (('.85', '.15'), ('.85', '.30'), ('.70', '.20')):
    mm = dict(k=ans(yk, str(1 - D(yk)), '0'), c=ans(yc, str(1 - D(yc)), '0'))
    v, parts = decode('k', mm, D('0.6667'), spec)
    print('  P_K=%s P_C=%s -> net=%s = P(H|x)；阈值 2/3 下 -> %s' % (yk, yc, parts['net'] if parts else None, v))
print('  两个互斥干扰各 .25，P_K=.90：P(H|x)=.90-.50=.40；实现 net=', end='')
mm = dict(k=ans('.90', '.10', '0'), c1=ans('.25', '.75', '0'), c2=ans('.25', '.75', '0'))
print(decode('k', mm, D('0.6667'), dict(confounders=['c1', 'c2'], unknown_penalty='0'))[1]['net'])

print('== 4. Fréchet 界读法：P_t=.80, P_c=.30')
pt, pc = 0.80, 0.30
print('  下界 max(0,P_t-P_c)=%.2f ; 独立时 P_t(1-P_c)=%.2f ; 互斥时 P_t=%.2f' % (max(0, pt - pc), pt * (1 - pc), pt))
pe = 0.60
print('  P(T∧E) 上界 min(P_t,P_e)=%.2f ; 独立时 P_t·P_e=%.2f' % (min(pt, pe), pt * pe))

print('== 5. 解释消除（命题 A 的反面）：H 与 C 独立、目标读数器对 H 校准时后验恒为 P_t')
spec = dict(confounders=['c'])
for yc in ('.30', '.50', '.66'):
    mm = dict(t=ans('.95', '.05', '0'), c=ans(yc, str(1 - D(yc)), '0'))
    show('P_t=.95 干扰=%s (penalty 1.5, 阈值 .45)' % yc, decode('t', mm, D('.45'), dict(confounders=['c'], penalty='1.5')))

print('== 6. 练习 L2')
spec = dict(prerequisites=['pre'], ladder=['lad'], confounders=['c1', 'c2'])
m = dict(t=ans('.78', '.12', '.10'), pre=ans('.62', '.30', '.08'), lad=ans('.60', '.30', '.10'),
         c1=ans('.30', '.60', '.10'), c2=ans('.22', '.70', '.08'))
show('(a) 目标 .78/.12/.10', decode('t', m, D('.45'), spec))
m2 = dict(m); m2['t'] = ans('.92', '.03', '.05')
show('(b) 目标 .92/.03/.05', decode('t', m2, D('.45'), spec))
for name, mm in (('a', m), ('b', m2)):
    _, parts = decode('t', mm, D('.45'), spec)
    s = mm['c1']['yes'] + mm['c2']['yes']
    print('  (%s) 互斥时应扣 lambda·ΣP_c=%s，实现扣 lambda·max=%s，少扣 %s；按和计 net=%s' % (
        name, s, parts['max_conf'], s - parts['max_conf'], parts['net'] - (s - parts['max_conf'])))
show('(c) 去掉阶梯，目标 .78/.12/.10', decode('t', m, D('.45'), dict(prerequisites=['pre'], confounders=['c1', 'c2'])))
show('(c) 去掉阶梯，目标 .92/.03/.05', decode('t', m2, D('.45'), dict(prerequisites=['pre'], confounders=['c1', 'c2'])))
# 阶梯题要多大才不扣
for lad in ('.68', '.70', '.82'):
    mm = dict(m2); mm['lad'] = ans(lad, str(1 - D(lad) - D('.05')), '.05')
    show('(d) 目标 .92，阶梯 yes=%s' % lad, decode('t', mm, D('.45'), spec))
mm = dict(m); mm['pre'] = ans('.48', '.45', '.07'); show('(e) 前提降到 .48/.45', decode('t', mm, D('.45'), spec))
mm['pre'] = ans('.48', '.30', '.22'); show('(e) 前提降到 .48/.30', decode('t', mm, D('.45'), spec))

print('== 7. 审稿补充：命题 A 反例一（只把“恰有一个干扰”换成多个互斥干扰；空阶梯、u_t=0、lambda=1、阈值 2/3）')
TWO_THIRDS = D(2) / D(3)
for yt in ('.90', '.95'):
    for n in (2, 3):
        mm = dict(k=ans(yt, str(1 - D(yt)), '0'))
        for i in range(n): mm['c%d' % i] = ans('.25', '.75', '0')
        v, parts = decode('k', mm, TWO_THIRDS, dict(confounders=['c%d' % i for i in range(n)]))
        print('  P_t=%s，%d 个互斥干扰各 .25：互斥后验=%s 实现 net=%s -> %s' % (yt, n, D(yt) - n * D('.25'), parts['net'], v))

print('== 8. 审稿补充：命题 A 反例二（只把“互斥”换成“独立、可并存”；lambda=1、阈值 2/3、u_t=0；后验恒为 P_t=.95）')
for yc in ('.20', '.28', '.30', '.50', '.66'):
    mm = dict(t=ans('.95', '.05', '0'), c=ans(yc, str(1 - D(yc)), '0'))
    show('P_t=.95 干扰=%s' % yc, decode('t', mm, TWO_THIRDS, dict(confounders=['c'])))

print('== 9. 审稿补充：命题 B 反例（只去掉 u_t=0：n_t 固定 .05，u_t=.95-P_t；P_e=.50, s=.10，阈值 .45）')
for mu in ('1', '0.25'):
    row = []
    for yt in ('.70', '.80', '.90'):
        u = D('.95') - D(yt)
        mm = dict(t=ans(yt, '.05', str(u)), e=ans('.50', '.50', '0'))
        v, parts = decode('t', mm, D('.45'), dict(ladder=['e'], unknown_penalty=mu))
        row.append('P_t=%s net=%s %s' % (yt, parts['net'], v))
    print('  mu=%s: %s' % (mu, ' ; '.join(row)))
print('  逆序区内 net = 2(P_e+s) - P_t - mu(0.95 - P_t)，对 P_t 的斜率 = -1 + mu')
