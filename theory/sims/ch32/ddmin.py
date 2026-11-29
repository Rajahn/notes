"""ddmin (Zeller & Hildebrandt 2002), counting distinct tests (with cache)."""
import math, itertools, random

def split(c, n):
    k, r = divmod(len(c), n)
    parts = []
    i = 0
    for j in range(n):
        size = k + (1 if j < r else 0)
        parts.append(c[i:i+size]); i += size
    return parts

def ddmin(c, fails, trace=False):
    cache = {}
    calls = [0]
    log = []
    def test(s):
        key = tuple(s)
        if key not in cache:
            calls[0] += 1
            cache[key] = fails(s)
            log.append((key, cache[key]))
        return cache[key]
    assert test(c)
    n = 2
    while len(c) >= 2:
        parts = split(c, n)
        done = False
        for d in parts:
            if test(d):
                c = d; n = 2; done = True; break
        if not done and n > 2:
            for d in parts:
                comp = [x for x in c if x not in d]
                if test(comp):
                    c = comp; n = max(n-1, 2); done = True; break
        if not done:
            if n < len(c):
                n = min(len(c), 2*n)
            else:
                break
    return c, calls[0], log

# Example 1: 8 sentences; reader says rotten iff sentences 3 and 6 both present
c = list(range(1, 9))
res, k, log = ddmin(c, lambda s: 3 in s and 6 in s)
print('two culprits {3,6}:', res, 'tests', k)
for key, v in log:
    print('  ', key, 'FAIL' if v else 'pass')

# single culprit
for N in [8, 16, 64, 1000]:
    worst = 0
    for x in range(1, N+1):
        _, k, _ = ddmin(list(range(1, N+1)), lambda s, x=x: x in s)
        worst = max(worst, k)
    print('single culprit N', N, 'worst tests', worst, '2ceil(log2N)=', 2*math.ceil(math.log2(N)))

# worst case search for small N over all monotone? try failure iff all of a set present
def worst_pairs(N):
    w = 0
    for A in itertools.combinations(range(1, N+1), 2):
        _, k, _ = ddmin(list(range(1, N+1)), lambda s, A=A: all(a in s for a in A))
        w = max(w, k)
    return w
for N in [8, 16, 32]:
    print('pairs N', N, 'worst', worst_pairs(N))
# failure iff whole set present (full set needed) -> many tests
for N in [8, 16, 32, 64]:
    _, k, _ = ddmin(list(range(1, N+1)), lambda s, N=N: len(s) == N)
    print('all needed N', N, 'tests', k, '6N^2', 6*N*N)

# 1-minimal but not minimum: fails iff {1,2} subset or 8 in s
res, k, _ = ddmin(list(range(1, 9)), lambda s: (1 in s and 2 in s) or (8 in s))
print('1-minimal example', res, k)
res, k, _ = ddmin(list(range(1, 9)), lambda s: (1 in s and 5 in s) or (8 in s and 4 in s and 3 in s))
print('1-minimal example2', res, k)
