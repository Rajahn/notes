import math, sys
sys.path.insert(0, '.')
from common import *

def spectra(rule, cases, labels):
    nL = len(rule)
    ef = [0]*nL; ep = [0]*nL
    F = P = 0
    for x, y in zip(cases, labels):
        lab, reached, fired = run(rule, x)
        fail = lab != y
        if fail: F += 1
        else: P += 1
        for j in reached:
            if fail: ef[j] += 1
            else: ep[j] += 1
    return ef, ep, F, P

def tarantula(ef, ep, F, P):
    if ef == 0 and ep == 0: return 0.0
    return (ef/F)/((ef/F)+(ep/P))

def ochiai(ef, ep, F, P):
    if ef == 0: return 0.0
    return ef/math.sqrt(F*(ef+ep))

def dstar(ef, ep, F, P, star=2):
    d = ep + (F-ef)
    if d == 0: return float('inf')
    return ef**star/d

def naish1(ef, ep, F, P):
    return -1 if ef < F else P-ep

FORMS = [('Tarantula', tarantula), ('Ochiai', ochiai), ('DStar', dstar), ('Naish1', naish1)]

def ranks(scores, fault):
    sf = scores[fault]
    above = sum(1 for j, s in enumerate(scores) if s > sf)
    ties = sum(1 for j, s in enumerate(scores) if s == sf and j != fault)
    return above+1, above+ties+1, above + ties/2 + 1

def report(rule, cases, labels, fault, title):
    ef, ep, F, P = spectra(rule, cases, labels)
    print('==', title, 'F=', F, 'P=', P)
    for j in range(len(rule)):
        row = [f'L{j+1}', ef[j], ep[j]]
        for name, fn in FORMS:
            row.append(round(fn(ef[j], ep[j], F, P), 3))
        print(row)
    for name, fn in FORMS:
        sc = [fn(ef[j], ep[j], F, P) for j in range(len(rule))]
        b, w, a = ranks(sc, fault)
        print(name, 'rank best/worst/avg', b, w, a, 'EXAM avg', a/len(rule))

cases, labels = sample60()
report(H0, cases, labels, 1, 'clean')
# noise: one a=0 case (0,0,0,0) recorded S
labels2 = list(labels)
labels2[0] = 'S'
report(H0, cases, labels2, 1, 'one noisy label in a=0')

# omission fault: missing line 4 (p=1 -> S)
H0b = [SPEC[0], SPEC[1], SPEC[2], SPEC[4]]
report(H0b, cases, labels, 3, 'omission: missing p-line, fault reported at default L4 (insertion point)')

# Naish1 vs Wong1 incomparability: random-tie expected rank
