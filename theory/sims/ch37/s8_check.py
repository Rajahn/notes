import numpy as np
from scipy.stats import fisher_exact, binom, norm
# power of two-sided Fisher exact 20 vs 20 at p1=.15 p0=.45
pw=0
for a in range(21):
    for b in range(21):
        pr=binom.pmf(a,20,.15)*binom.pmf(b,20,.45)
        if pr<1e-12: continue
        p=fisher_exact([[a,20-a],[b,20-b]])[1]
        if p<=0.05: pw+=pr
print('fisher power',pw)
print('other tail',norm.cdf(-2.8016-1.96))
