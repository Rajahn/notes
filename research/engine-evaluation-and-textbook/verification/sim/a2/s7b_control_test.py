"""S7b: triage's own 'opinion_error_alone' check (triage.py:281-290) under correlated same-source errors.
For the FN direction the control is the reference-POS agreements (program TP); CONTESTED there = opinions say NEG
on a case the program detected. With error correlation kappa between program and reader on true positives
(binary, both recall R=0.4): P(reader miss | program hit) = (1-R)(1-kappa); P(reader miss | program miss) = (1-R)+kappa*R.
Uses the repository's exact upper_bound / tail_at_least. Visible: 58 FN (of which tau truly positive), 38 TP controls
(all asked; plan's default asks at least max(#disagreements,20) controls spread over strata - here an upper case)."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
from ceiling_statistics import upper_bound, tail_at_least

R, tau, s = 0.4, 0.70, 0.41
for kappa in (0.0, 0.5, 0.8, 1.0):
    miss_on_tp = (1 - R) * (1 - kappa)
    m = (1 - R) + kappa * R
    controls = 38
    contested = round(controls * miss_on_tp)
    rs = round(58 * (tau * m + (1 - tau) * s))
    ceiling = upper_bound(contested, controls, 0.05)
    p = tail_at_least(rs, 58, ceiling)
    print('kappa=%.1f: control CONTESTED %d/38 (rate %.2f, 95%% upper %.3f); RS %d/58 ; P(TP|RS)=%.3f ; p=%.3g -> suspects_beyond_it=%s'
          % (kappa, contested, miss_on_tp, ceiling, rs, tau * m / (tau * m + (1 - tau) * s), p, rs > 0 and p < 0.05))
