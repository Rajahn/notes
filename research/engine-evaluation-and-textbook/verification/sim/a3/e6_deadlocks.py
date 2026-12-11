"""E6: stall conditions. Uses the repository's dossier.convergence / incremental_modules directly."""
from math import comb
from a3_common import dossier, row

# (a) blind cost gate: a single-mechanism increment with n blind hits and true precision p is rejected
# by cost_check.not_worse iff 2*FP - TP > 0 (FP:FN = 2:1).
print('(a) P(reject by cost_check | n blind hits, true precision p)')
print('   n  ' + ' '.join('p=%.2f' % p for p in (0.6, 0.67, 0.75, 0.8, 0.9, 1.0)))
for n in range(1, 11):
    cells = []
    for p in (0.6, 0.67, 0.75, 0.8, 0.9, 1.0):
        rej = sum(comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1) if 2 * (n - k) - k > 0)
        cells.append('%6.3f' % rej)
    print('  %2d  ' % n + ' '.join(cells))
# Precision slack of the blind champion (judge does not test it, choose on visible does).
for name, tp, fp in (('blind P0', 18, 4), ('blind V8', 22, 5), ('blind V6', 26, 5)):
    print('   %s: false_positives_allowed at p=0.8 = floor(%d/4) - %d = %d' % (name, tp, fp, tp // 4 - fp))

# L-minimisation drift under FP:FN = 2:1: a branch with marginal precision in (2/3, 4/5) lowers L but erodes precision.
tp, fp = 38, 7
for k in range(13):   # add 13 branches of 3 TP / 1 FP each (75%)
    pass
tp2, fp2 = 38 + 39, 7 + 13
print('\n(a2) visible P0 38/7 + 39 TP at 75%% marginal precision (+13 FP): %d/%d precision %.4f, L2 %d -> %d' % (
    tp2, fp2, tp2 / (tp2 + fp2), 2 * 7 + 58, 2 * fp2 + (96 - tp2)))

# (b)/(silent drop): a complete, 100%-precision module supported by only 2 groups disappears from the archive.
base = {}
cases = {'t1': True, 't2': True, 'n1': False}
for c, e in cases.items():
    base[c] = row(c, e, predicted_pos=False, group=c)
point = {'id': 'ocr', 'name': 'ocr', 'complete': True, 'exclusions': [], 'complexity_bytes': 1, 'order': 1,
         '_rows': [row('t1', True, predicted_pos=True, group='t1'), row('t2', True, predicted_pos=True, group='t2'),
                   row('n1', False, predicted_pos=False, group='n1')]}
mods = dossier.incremental_modules([{'_rows': list(base.values())}, point], base, (2, 1), 0.8, 3)
print('\n(b) complete 2-group 100%%-precision module with --min-support 3 -> archive entries: %s' % mods)
point['complete'] = False
mods = dossier.incremental_modules([{'_rows': list(base.values())}, point], base, (2, 1), 0.8, 3)
print('    same module while incomplete -> %s' % [m['classification'] for m in mods])
# incomplete, precision 0.6, 2 groups -> dropped; incomplete precision 0.3 -> dropped
point['_rows'] = [row('t1', True, predicted_pos=True, group='t1'), row('t2', True, predicted_pos=True, group='t2'),
                  row('n1', False, predicted_pos=True, group='n1')]
print('    incomplete 2TP/1FP (66.7%%) 2 groups -> %s' % dossier.incremental_modules(
    [{'_rows': list(base.values())}, point], base, (2, 1), 0.8, 3))

# (c) formal satisfaction of may_claim_no_better_in_scope
features = [{'feature': 'stoneA', 'description': 'shared-dsl-id', 'classification': 'STEPPING_STONE', 'aliases': ['stoneA', 'shared-dsl-id']},
            {'feature': 'stoneB', 'description': 'shared-dsl-id', 'classification': 'STEPPING_STONE', 'aliases': ['stoneB', 'shared-dsl-id']}]
residual = list(range(40))
entries = [{'feature': 'shared-dsl-id', 'paradigm': 'PURIFY', 'outcome': 'not run', 'lesson': 'x'},
           {'feature': 'residual', 'paradigm': 'a', 'outcome': 'x', 'lesson': 'x'},
           {'feature': 'residual', 'paradigm': 'b', 'outcome': 'x', 'lesson': 'x'}]
print('\n(c) one PURIFY lesson on a shared program id + two free-text residual paradigms ->',
      dossier.convergence(False, features, residual, entries, 3))
print('    no lessons ->', dossier.convergence(False, features, residual, [], 3)['may_claim_no_better_in_scope'])
print('    residual=2 cases (< support 3), no lessons, no targets ->',
      dossier.convergence(False, [], [0, 1], [], 3)['may_claim_no_better_in_scope'])
