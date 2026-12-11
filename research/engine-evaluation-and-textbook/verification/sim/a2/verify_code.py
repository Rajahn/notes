"""A2: read-only calls into the repository's pure functions to confirm extracted behaviour.
No service, no provider, no network. Run: python3 verify_code.py"""
import sys, itertools
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
REPO = __import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'
sys.path.insert(0, str(REPO))
import choose, judge, triage
from objective import Objective, classify, paired, frontier_verdict, scorecard

OBJ = Objective({'output': 'verdict', 'positive': ['POS'],
                 'costs': {'false_positive': 2, 'false_negative': 1}})
OBJ_DEFAULT = Objective({'output': 'verdict', 'positive': ['POS']})
ANS = {'P': {'status': 'resolved', 'value': 'POS'}, 'N': {'status': 'resolved', 'value': 'NEG'},
       'U': {'status': 'resolved', 'value': 'REVIEW'}, 'X': {'status': 'error', 'value': None},
       'Q': {'status': 'unknown', 'value': None}}

def rows(ref, ans, obj=OBJ):
    return [classify({'case': 'c%04d' % i, 'expected': {'verdict': 'POS' if r == 'P' else 'NEG'}}, ANS[a], obj)
            for i, (r, a) in enumerate(zip(ref, ans))]

def program_rows(tp, fn, fp, tn, extra_tp=0, extra_fp=0, obj=OBJ):
    """Parent cells; the OR-candidate turns extra_tp of the FN into TP and extra_fp of the TN into FP."""
    ref = 'P' * (tp + fn) + 'N' * (fp + tn)
    par = 'P' * tp + 'N' * fn + 'P' * fp + 'N' * tn
    cand = 'P' * tp + 'P' * extra_tp + 'N' * (fn - extra_tp) + 'P' * fp + 'P' * extra_fp + 'N' * (tn - extra_fp)
    return rows(ref, par, obj), rows(ref, cand, obj)

print('== 1. cost of an unresolved / technical case under costs FP=2,FN=1 (objective.cost) ==')
for ref, a in [('N', 'Q'), ('N', 'X'), ('P', 'Q'), ('N', 'P'), ('P', 'N')]:
    r = rows(ref, a)[0]
    print(ref, a, 'cost=', r['cost'], 'predicted_positive=', r['predicted_positive'], 'unresolved=', r['unresolved'], 'technical=', r['technical'])
print('default costs (no objective.costs): FP cost =', rows('N', 'P', OBJ_DEFAULT)[0]['cost'], ' FN cost =', rows('P', 'N', OBJ_DEFAULT)[0]['cost'])

print('\n== 2. judge.cost_check: tie and +1 ==')
for ea, eb in [(0, 0), (1, 0), (2, 1), (1, 1), (0, 1), (3, 2)]:
    p, c = program_rows(18, 26, 4, 176, ea, eb)
    res = paired(p, c, OBJ, resamples=1000, seed=0, case_ids=False)
    print('check +TP=%d +FP=%d  cost_delta=%s not_worse=%s verdict=%s sign_p=%.3f' % (
        ea, eb, res['cost_delta'], judge.cost_check(res)['not_worse'], res['verdict'], res['sign_test_one_sided_p']))

print('\n== 3. CONTRACTS needs recall delta <= tolerance; for an OR-candidate that means no rescue ==')
for ea, eb in [(0, 3), (0, 6), (0, 10), (1, 10), (0, 20)]:
    p, c = program_rows(18, 26, 4, 176, ea, eb)
    res = paired(p, c, OBJ, resamples=1000, seed=0, case_ids=False)
    print('+TP=%d +FP=%d verdict=%s not_worse=%s delta=%s interval=%s' % (
        ea, eb, res['verdict'], judge.cost_check(res)['not_worse'], res['delta'], res['delta_interval']))

print('\n== 4. gap_check is signed (fit - judged), one-sided, per metric ==')
def gap_entry(vis, chk):
    return {'fit': dict(zip(('tp', 'fp', 'fn'), vis)), 'judged': dict(zip(('tp', 'fp', 'fn'), chk))}
for name, vis, chk in [('P0', (38, 7, 58), (18, 4, 26)), ('V8', (41, 8, 55), (22, 5, 22)), ('V6', (49, 7, 47), (26, 5, 18)),
                       ('P0+11 visible-only TP', (49, 7, 47), (18, 4, 26)), ('P0+10 visible-only TP', (48, 7, 48), (18, 4, 26)),
                       ('P0 with 4 visible FP removed', (38, 3, 58), (18, 4, 26)),
                       ('check much better (negative gap)', (38, 7, 58), (40, 0, 4))]:
    e = gap_entry(vis, chk)
    g = judge.exact_gaps(e)
    res = {'gap': {'candidate': e}}
    print('%-34s precision_gap=%+.4f recall_gap=%+.4f within(0.10)=%s' % (
        name, float(g['precision']), float(g['recall']), judge.gap_check(res, Fraction(1, 10))['candidate_within']))

print('\n== 5. --verdict-only view fields ==')
print(judge._VERDICT_VIEW)

print('\n== 6. choose.select: window and K ==')
def pt(i, order, L, K, tp=10, fp=1, fn=5):
    return {'id': i, 'order': order, 'eligible': True, 'tp': tp, 'fp': fp, 'fn': fn, '_cost': Decimal(L), 'complexity_bytes': K}
goal = choose.parse_goal('precision>=0.8,recall>=0.8')
for eps in (0, 1, 2):
    for Lc in (72, 71, 70, 69):
        s = choose.select([pt('parent', 0, 72, 100, 38, 7, 58), pt('cand', 1, Lc, 140, 38 + (72 - Lc), 7, 58 - (72 - Lc))], goal, Decimal(eps))
        print('eps=%d parent L=72 K=100, cand L=%d K=140 -> status=%s chosen=%s window=%s' % (
            eps, Lc, s['status'], s['chosen']['id'], [x['id'] for x in s['window']]))

print('\n== 7. price for P0 and V8, goal precision>=0.8,recall>=0.8 ==')
for name, (tp, fp, fn) in {'P0 visible': (38, 7, 58), 'P0 check': (18, 4, 26), 'V8 visible': (41, 8, 55),
                            'V8 check': (22, 5, 22), 'V6 visible': (49, 7, 47)}.items():
    pr = choose.price({'cost': '-', 'tp': tp, 'fp': fp, 'fn': fn}, goal)
    print(name, {k: pr[k] for k in ('true_positives_required', 'true_positives_missing', 'false_positives_allowed',
                                     'true_positives_per_false_positive')}, pr['corrections_to_goal'])

print('\n== 8. exclusions: min_support and claims_no_gain ==')
par = {'technical': 0, 'unresolved': 0, 'fp': 7, '_rows': []}
for fg, cfg, fp in [(2, 2, 8), (3, 3, 9), (3, 1, 9), (0, 0, 7), (0, 0, 6)]:
    cand = {'technical': 0, 'unresolved': 0, 'fp': fp, 'fixed_groups': fg, 'clean_fixed_groups': cfg}
    print('fixed_groups=%d clean=%d fp=%d -> %s' % (fg, cfg, fp, choose.exclusions(cand, par, min_support=3)[0]))

print('\n== 9. triage.verdict buckets for an FN case (reference POS, program NEG) ==')
for ops in [('NEG', 'NEG'), ('POS', 'POS'), ('POS', 'NEG'), ('NEG',), ()]:
    said = [{'status': 'resolved', 'value': v} for v in ops]
    print(ops, triage.verdict('POS', {'status': 'resolved', 'value': 'NEG'}, said, min_opinions=2)['bucket'])

print('\n== 10. reader_sources: a model given as an expression yields no source -> never same-source ==')
def prog(model):
    return {'effects': {'e': {'$read': 'choice-reader@1', 'binding': {'request': {'model': model, 'endpoint': 'http://127.0.0.1/r'}}}}}
print('string model:', triage.reader_sources(prog('example-reader')))
print('expression model:', triage.reader_sources(prog({'$expr': 'inputs.m'})))
print('alias A vs alias B of one reader share?', bool(triage.reader_sources(prog('example-reader')) & triage.reader_sources(prog('example-reader-alias'))))
