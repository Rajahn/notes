from math import comb
def cp_lower(k, n, a=.05):
    lo, hi = 0., 1.
    for _ in range(80):
        m = (lo+hi)/2
        if sum(comb(n,i)*m**i*(1-m)**(n-i) for i in range(k, n+1)) > a: hi = m
        else: lo = m
    return lo
cp_upper = lambda k, n: 1 - cp_lower(n-k, n)
PREV, ENR = .121, .289/.121
print('clean hits needed', 62, '| tickets needed when the improvement adds')
for name, share in (('+15pp recall (one fact read better, shared by several mechanisms)', .15*PREV), ('+5pp recall', .05*PREV), ('rule with 4 dev hits of 661 (seam)', 4/661/ENR), ('rule with 2 dev hits of 661 (stain or hardware)', 2/661/ENR), ('the three together', 8/661/ENR)):
    print(f'  {name:68s} {share:.3%} of tickets -> {62/share:,.0f}')
print('target on the main holdout: 89 true, 31 hit now; 50% needs', -(-89*50//100), '65% needs', -(-89*65//100), '-> extra', 45-31, 58-31, 'of', 89-31, 'missed')
print('ceiling test on 100 true cases: 75 right -> 95% lower bound', round(cp_lower(75,100),3), '| 64 right -> upper bound', round(cp_upper(64,100),3), '| 0 wrong of 100 look-alikes -> upper bound', round(cp_upper(0,100),3))
print('40 clean checks: chance to pass with false share 6%, 10%, 20%, and .5%:', [round((1-q)**40, 3) for q in (.06,.1,.2,.005)])
