"""Exact port of ChoiceDecoder.Capsule.decode (engine/service/.../ChoiceDecoder.java:262-294).

All arithmetic in Fraction so comparisons are exact like BigDecimal.
q maps question -> (yes, no, unknown)."""
from fractions import Fraction as F

def capsule(q, target, prerequisites=(), ladder=(), confounders=(), *, floor=F(1, 2), slack=F(1, 10),
            penalty=F(1), unknown_penalty=F(1, 4), no_threshold=F(13, 20), cutoff):
    y, n, u = q[target]
    negative = n >= no_threshold                              # :266
    blocked = False
    for p in prerequisites:                                   # :270-276
        if q[p][0] < floor:
            blocked = True
            if negative or q[p][1] >= no_threshold:
                return False
    if blocked:
        return 'unknown'                                      # :277
    upper, violation, nxt = y, F(0), y                        # :278
    for name in reversed(ladder):                             # :279-284
        premise = q[name][0]
        upper = min(upper, premise + slack)
        violation += max(F(0), nxt - premise - slack)
        nxt = premise
    max_conf = max([q[c][0] for c in confounders], default=F(0))   # :285-286
    net = upper - violation - penalty * max_conf - unknown_penalty * u   # :287-291
    if y > 0 and net >= cutoff:                               # :292
        return True
    return False if (negative or max_conf >= no_threshold) else 'unknown'   # :293

def net_score(q, target, ladder=(), confounders=(), *, slack=F(1, 10), penalty=F(1), unknown_penalty=F(1, 4)):
    y, n, u = q[target]
    upper, violation, nxt = y, F(0), y
    for name in reversed(ladder):
        premise = q[name][0]
        upper = min(upper, premise + slack)
        violation += max(F(0), nxt - premise - slack)
        nxt = premise
    max_conf = max([q[c][0] for c in confounders], default=F(0))
    return upper - violation - penalty * max_conf - unknown_penalty * u
