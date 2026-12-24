"""Same world as climb.py, two questions: (1) how low must the always-wrong share of a single kind be before it earns anything,
(2) what if the kinds are not independent: a share of the always-wrong pairs is common to all kinds. (synthetic)"""
import sys, re
import numpy as np
src = __import__("pathlib").Path(__file__).with_name("climb.py").read_text(); src = src[:src.index("for c, hard in")]
exec(src)
print("one kind, up to 15 rereads per fact, weakest fact first")
for c in (.01, .02, .03, .05):
    s, m, isn, cost = run(1, c, 0., True, 45, 15); r = best(s, m, isn)
    print(f"   always wrong on {c:.0%}: payoff per 1000 {r[2]:6.1f}, recall {r[0]:.2f}, N among hits {r[1]:.4f}, reads {cost.mean():.1f}")
print("three kinds, at most 3 reads each, each kind wrong on 10% in total, part of it common to all kinds")
for common in (0., .01, .02, .04, .07):
    s, m, isn, cost = run(3, .10 - common, common, True, 18, 3); r = best(s, m, isn)
    print(f"   common part {common:.0%}: payoff per 1000 {r[2]:6.1f}, recall {r[0]:.2f}, N among hits {r[1]:.4f}, reads {cost.mean():.1f}")
