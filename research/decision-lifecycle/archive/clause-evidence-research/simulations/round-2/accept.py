"""What does 'zero FP-N on the holdout' select for, and what would a bound-based rule allow?"""
from math import comb, log
def cp_upper(k, n, a=.05):
    lo, hi = 0., 1.
    for _ in range(80):
        m = (lo+hi)/2
        if sum(comb(n,i)*m**i*(1-m)**(n-i) for i in range(k+1)) > a: lo = m
        else: hi = m
    return hi
print('P(zero FP-N) by per-fire N share q and number of fires')
now, target = 78, round(78*0.60/0.3483)
for q in (.0025, .005, .01, .02, .0476):
    print(f'  q={q:.2%}', {n: round((1-q)**n, 3) for n in (32, 56, now, target)})
print('fires on all holdouts now', now, '-> at 60% recall about', target)
print('q needed for 90% pass at', target, 'fires:', f'{1-.9**(1/target):.3%}', '| break-even', f'{1/21:.2%}', '| ratio', round((1/21)/(1-.9**(1/target))))
print('fires needed so that the 95% upper bound of N share is below 1/21:', {k: next(n for n in range(k+1, 600) if cp_upper(k, n) <= 1/21) for k in range(5)})
print('label noise: expected FP-N of a PERFECT system if x of true M are labelled N:', {f'{x:.0%}': round(target*x, 1) for x in (.01,.02,.03)})
