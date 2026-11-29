import math
from scipy import stats
d = 0.05
k = 203
for n in [12, 60, 200]:
    print('stop-first pass/fail n', n, 'eps', math.log((k+1)/d)/n)
for n in [60, 200, 1000]:
    print('count feedback n', n, 'eps', (k*math.log(n+1)+math.log(1/d))/n)
# required n for count feedback eps<=0.05
n = 1
while (k*math.log(n+1)+math.log(1/d))/n > 0.05:
    n += 1
print('count feedback need n', n)
n = 1
while math.log((k+1)/d)/n > 0.05: n += 1
print('pass/fail need n', n)
# nonadaptive realizable union over k
print('nonadaptive k list n=60', math.log(k/d)/60)
# hoeffding style (non-realizable) for comparison
print('hoeffding-style stop-first n=60', math.sqrt((math.log(k+1)+math.log(1/d))/(2*60)))
# held-out
for m in [30, 100, 300]:
    print('rule of three m', m, 1-0.05**(1/m), 3/m)
r = 0.0169
print('P(zero err in 100 | r)', (1-r)**100)
print('m to catch r w.p. .95', math.log(0.05)/math.log(1-r))
r2 = 0.0444
print('P(zero err in 100 | r2)', (1-r2)**100)
# sign test b=9,c=2
b, c = 9, 2
print('sign p', sum(math.comb(b+c, j) for j in range(b, b+c+1))/2**(b+c))
# CP interval 14/40
x, N = 14, 40
lo = stats.beta.ppf(0.025, x, N-x+1); hi = stats.beta.ppf(0.975, x+1, N-x)
print('CP', x, N, lo, hi)
# expected fixes/breaks per 100
print('fix', 0.095625*100, 'break', 0.0169*100)
