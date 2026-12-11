"""Report 01, section 6 (LLM programs and self-evolving agents): independent recomputation.

Standard library only.
"""
import math
from itertools import product


def binom_pmf(n, k, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


print('== S6.1 a minibatch acceptance gate: accept iff the candidate fixes more cases than it breaks ==')
# per case: fixed with prob f, broken with prob h, unchanged otherwise (0/1 metric, same minibatch for parent and child)
def pass_prob(b, f, h):
    """P(#fixed - #broken >= 1) on b cases, exact trinomial."""
    total = 0.0
    for x in range(b + 1):
        for y in range(b + 1 - x):
            if x - y >= 1:
                total += math.factorial(b) / (math.factorial(x) * math.factorial(y) * math.factorial(b - x - y)) \
                    * f ** x * h ** y * (1 - f - h) ** (b - x - y)
    return total


kinds = (('good   (+5pp: fixes 8%, breaks 3%)', 0.08, 0.03),
         ('neutral( 0pp: fixes 5%, breaks 5%)', 0.05, 0.05),
         ('harmful(-5pp: fixes 3%, breaks 8%)', 0.03, 0.08))
for b in (3, 10, 24, 100, 300):
    row = [pass_prob(b, f, h) for _, f, h in kinds]
    post = row[0] / sum(row)
    print(f'  b={b:3d}: pass good {row[0]:.3f}, neutral {row[1]:.3f}, harmful {row[2]:.3f}; '
          f'P(good | passed, equal priors) = {post:.3f}')
f, h = 0.08, 0.03
print(f'  b=3, good candidate: P(no case changes at all) = {(1-f-h)**3:.3f}')
# hand check for b=3 neutral: P(sum=0) = 0.9^3 + 6*0.05*0.05*0.9
p0 = 0.9 ** 3 + 6 * 0.05 * 0.05 * 0.9
print(f'  hand check, b=3 neutral: P(tie) = {p0:.4f}, P(pass) = (1 - tie)/2 = {(1-p0)/2:.4f}')

print('\n== S6.2 instance-wise frontier weights under 0/1 scores ==')
import random
rng = random.Random(7)
mismatch = 0
for trial in range(3000):
    k, n = rng.randint(2, 6), rng.randint(1, 8)
    S = [[rng.randint(0, 1) for _ in range(n)] for _ in range(k)]
    best = [max(S[c][i] for c in range(k)) for i in range(n)]
    lead = [set(i for i in range(n) if S[c][i] == best[i]) for c in range(k)]
    # dominance: lead set strictly contained in another candidate's lead set
    keep = [c for c in range(k) if not any(lead[c] < lead[d] for d in range(k))]
    weight = {c: len(lead[c]) for c in keep}
    correct = [set(i for i in range(n) if S[c][i] == 1) for c in range(k)]
    nobody = sum(1 for i in range(n) if best[i] == 0)
    closed = {c: len(correct[c]) + nobody for c in range(k) if not any(correct[c] < correct[d] for d in range(k))}
    if weight != closed:
        mismatch += 1
print(f'  3000 random score matrices: weight != (#correct + #nobody-correct) in {mismatch} cases')
print('  example: 10 instances, nobody solves 6; candidates with 3 and 1 correct get weights', 3 + 6, 'and', 1 + 6,
      f'-> sampling ratio {(3+6)/(1+6):.2f} instead of 3.00')

print('\n== S6.3 an AND guard under four-state values ==')
T, F, A, U, E = 'T', 'F', 'A', 'U', 'E'
SEV = {A: 1, U: 2, E: 3}


def worst(xs):
    bad = [x for x in xs if x in SEV]
    return max(bad, key=SEV.get)


def AND(*xs):
    if F in xs:
        return F
    return T if all(x == T for x in xs) else worst(xs)


def OR(*xs):
    if T in xs:
        return T
    return F if all(x == F for x in xs) else worst(xs)


def default_unknown_true(x):
    return T if x == U else x


changes_plain, changes_default = [], []
for a, b, g in product((T, F, A, U, E), repeat=3):
    if a == T:
        continue            # inside the hit set of branch A: a change there is the intended purification
    before, after = OR(a, b), OR(AND(a, g), b)
    if before != after:
        changes_plain.append((a, b, g, before, after))
    d0, d1 = default_unknown_true(before), default_unknown_true(after)
    if d0 != d1:
        changes_default.append((a, b, g, d0, d1))
print(f'  outside the hit set (A not known-true): {len(changes_plain)} triples change `A or B` itself')
for c in changes_plain:
    print('    A=%s B=%s G=%s : %s -> %s' % c)
print(f'  after $default(if_unknown: true): {len(changes_default)} triples change the output')
flips = [c for c in changes_default if {c[3], c[4]} == {T, F}]
print('  of which true<->false flips:', ['A=%s B=%s G=%s: %s->%s' % c for c in flips])
known_only = [(a, b, g) for a, b, g in product((T, F), repeat=3) if a != T and OR(a, b) != OR(AND(a, g), b)]
print('  with known values only, changes outside the hit set:', known_only)

print('\n== S6.4 a conditional repetition bound (attempts per exposed condition) ==')
for n, eta, p in ((5, 0.1, 0.3), (5, 0.1, 0.1), (10, 0.05, 0.3)):
    m = math.ceil(math.log(n / eta) / (-math.log(1 - p)))
    print(f'  n={n} conditions, failure budget {eta}, success probability >= {p}: m >= {m} attempts each ({n*m} in total)')

print('\n== S6.5 what a frozen receipt store removes from the cost of one iteration ==')
for label, n_val, new_reads in (('text-evolution loop, full re-evaluation', 300, 300),
                                ('frozen replay, candidate needs no new reading', 300, 0),
                                ('frozen replay, guard read on 15 firing cases', 300, 15),
                                ('frozen replay, routed special read on 45 carrier cases', 300, 45)):
    print(f'  {label}: {new_reads} paid calls to score one candidate on {n_val} cases')
