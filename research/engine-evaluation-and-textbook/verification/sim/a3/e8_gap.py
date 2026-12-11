"""E8: what the blind dual-80% target asks of the remaining misses."""
import math
POS = 44
for name, tp, fp in (('P0', 18, 4), ('V8', 22, 5), ('V6', 26, 5)):
    fn = POS - tp
    need_tp = 36 - tp
    fp_cap_at36 = 36 // 4
    print('%s: blind %d TP / %d FP / %d FN; need +%d TP; FP cap at TP=36 is %d (+%d new FP allowed)' % (
        name, tp, fp, fn, need_tp, fp_cap_at36, fp_cap_at36 - fp))
    for new_fp in (fp_cap_at36 - fp, 5):
        # smallest TP' >= 36 with 5*TP' >= 4*(TP'+FP+new_fp) i.e. TP' >= 4*(FP+new_fp)
        tp_needed = max(36, 4 * (fp + new_fp))
        add = tp_needed - tp
        print('    with %d new FP: need TP>=%d (+%d), mean marginal precision of additions >= %d/%d = %.3f' % (
            new_fp, tp_needed, add, add, add + new_fp, add / (add + new_fp)))
    for R in (1.0, 0.85, 0.73, 0.6):
        share = need_tp / (fn * R)
        print('    if addressed mechanisms recover a fraction R=%.2f of the misses they cover, they must cover %.0f%% of the %d FN'
              % (R, 100 * share, fn))
# pure-image positives: 20%-26% of true positives (03 doc) -> blind count
print('pure-image positives on blind: 20%%-26%% of 44 = %.1f-%.1f cases' % (0.20 * 44, 0.26 * 44))
# sparse OCR carrier class at ~1.5% base rate
print('sparse carrier mechanism at 1.5%% of all cases: visible %.1f, blind %.1f positives; with routing recall 0.73 -> blind %.1f TP'
      % (0.015 * 450, 0.015 * 224, 0.015 * 224 * 0.73))
