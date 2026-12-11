"""E2 follow-up: what blind TP surplus and what visible hit count buy an 80% chance of the dual goal."""
import numpy as np
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):  # e2_union_precision 导入时会打印它自己的结果（记在 e2.out），这里不重复
    from e2_union_precision import scenario_fixed, scenario_selected
print('--- sweep: P(dual) vs expected blind TP gain (lam) for pi in {0.85,0.9,0.95}')
for pi in (0.85, 0.9, 0.95):
    for lam in (4.5, 5.0, 5.5, 6.0, 7.0):
        pr, both, tpm, fpm = scenario_fixed(pi, lam=lam, n=100000)
        print('  pi=%.2f lam=%.1f E[TP]=%.1f E[FP]=%.1f P(prec)=%.3f P(dual)=%.3f' % (pi, lam, tpm, fpm, pr, both))
print('--- selection with more visible hits per module (prior mean 0.7, t_v=0.8)')
for lam_v in (9, 20, 40):
    p, both, mpi, tried = scenario_selected(0.7, 0.8, lam_v=lam_v, n=10000)
    print('  visible hits/module ~ Poisson(%d): mean true pi of selected=%.3f P(blind prec)=%.3f P(dual)=%.3f' % (lam_v, mpi, p, both))
