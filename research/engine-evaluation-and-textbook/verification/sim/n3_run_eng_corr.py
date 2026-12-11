#!/usr/bin/env python3
"""N3：第 29–48 章「业务情境词密度」与「工程词密度」的秩相关（读 n3_slope_profile.json）。"""
import json, os
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'n3_slope_profile.json')))
th = [r for r in d['rows'] if r['file'].startswith('theory')]
def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0]*len(x); i = 0
    while i < len(o):
        j = i
        while j+1 < len(o) and x[o[j+1]] == x[o[i]]: j += 1
        for k in range(i, j+1): r[o[k]] = (i+j)/2 + 1
        i = j+1
    return r
a = [r['run_per_k'] for r in th]; b = [r['eng_per_k'] for r in th]
ra, rb = ranks(a), ranks(b); n = len(a)
ma, mb = sum(ra)/n, sum(rb)/n
cov = sum((x-ma)*(y-mb) for x, y in zip(ra, rb)); va = sum((x-ma)**2 for x in ra); vb = sum((y-mb)**2 for y in rb)
print('Spearman ρ(run_per_k, eng_per_k) =', round(cov/(va*vb)**0.5, 3), ' n =', n)
both = [r['file'][11:13] for r in th if r['run_per_k'] >= 3 and r['eng_per_k'] >= 5]
print('两类密度同时较高（run≥3/千字 且 eng≥5/千字）的章：', both)
