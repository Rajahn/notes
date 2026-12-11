"""P5(ii): concrete failure cases of factor_capsule@1, computed with the verified port."""
import sys, math
from fractions import Fraction as F
sys.path.insert(0, 'py'); from capsule import capsule, net_score

def Q(y, n=None, u=0):
    y = F(y); u = F(u); n = F(1) - y - u if n is None else F(n)
    return (y, n, u)

print('== sanity: repo test vector (ChoiceDecoderTest.capsuleUsesRawSiblingsAndExactInclusiveCutoffs)')
q = {'flag': Q('.80', u='.10'), 'visible': Q('.50', u='.50'), 'broad': Q('.60'), 'strict': Q('.85'), 'other': Q('.066666')}
print(' net =', float(net_score(q, 'flag', ['broad', 'strict'], ['other'], penalty=F('1.5'))),
      ' decode =', capsule(q, 'flag', ['visible'], ['broad', 'strict'], ['other'], penalty=F('1.5'), cutoff=F('.425')))

print('\n== (a) several disjoint confounders: max under-counts.  y_K=.90, c1=c2=c3=.25, lambda=1, tau=.60')
q = {'t': Q('.90'), 'c1': Q('.25'), 'c2': Q('.25'), 'c3': Q('.25')}
print(' implementation net =', float(net_score(q, 't', [], ['c1', 'c2', 'c3'], unknown_penalty=0)),
      '-> decode', capsule(q, 't', [], [], ['c1', 'c2', 'c3'], unknown_penalty=F(0), cutoff=F('.6')))
print(' exclusive-confounder posterior P(H)=P(K)-sum P(C) =', .90 - .75)
print(' noisy-OR P(any C)=1-prod(1-q) =', 1 - .75**3, ' vs max =', .25)

print('\n== (b) co-occurring (non-exclusive) confounder kills a true positive (authoring.md example params: penalty 1.5, cutoff .45)')
for yc in ('.30', '.50', '.66'):
    q = {'t': Q('.95'), 'c': Q(yc)}
    print(f'  y_t=.95 y_c={yc}: net={float(net_score(q, "t", [], ["c"], penalty=F("1.5"), unknown_penalty=0)):+.3f}',
          '-> decode', capsule(q, 't', [], [], ['c'], penalty=F('1.5'), unknown_penalty=F(0), cutoff=F('.45')))
print('  if C independent of H and the target reader is calibrated for H itself, Bayes P(H|x)=.95 regardless of y_c')

print('\n== (c) ladder tent: stronger target evidence flips true -> unknown (y_easy=.50, slack .10, tau .45)')
for yt in ('.55', '.60', '.70', '.80', '.90', '.99'):
    q = {'t': Q(yt), 'e': Q('.50')}
    print(f'  y_t={yt}: net={float(net_score(q, "t", ["e"], [], unknown_penalty=0)):+.3f} -> ',
          capsule(q, 't', [], ['e'], [], unknown_penalty=F(0), cutoff=F('.45')))
print('  closed form (single ladder step, y_t > y_e + s): net = 2(y_e+s) - y_t  (slope -1 in y_t)')

print('\n== (c2) ladder ignores low easy-evidence when hard <= easy: y_e=.30, y_t=.28, tau .25 -> no penalty at all')
q = {'t': Q('.28'), 'e': Q('.30')}
print('  net', float(net_score(q, 't', ['e'], [], unknown_penalty=0)), '->', capsule(q, 't', [], ['e'], [], unknown_penalty=F(0), cutoff=F('.25')))

print('\n== (d) saturation on the probability scale: y_t in {.95,.99,.999}, one confounder .40, lambda 1.5, tau .45')
for yt in ('.95', '.99', '.999'):
    q = {'t': Q(yt), 'c': Q('.40')}
    lo = math.log(float(F(yt)) / (1 - float(F(yt))))
    print(f'  y_t={yt}: logit={lo:5.2f}  net={float(net_score(q, "t", [], ["c"], penalty=F("1.5"), unknown_penalty=0)):+.3f} ->',
          capsule(q, 't', [], [], ['c'], penalty=F('1.5'), unknown_penalty=F(0), cutoff=F('.45')))

print('\n== (e) documented (not implemented) log-odds score with epsilon: compression of extremes')
for eps in (1e-3, 1e-2, 5e-2):
    vals = []
    for y, n in ((.95, .04), (.99, .009), (.999, .0009), (1.0, 0.0)):
        vals.append(math.log((y + eps) / (n + eps)))
    print(f'  eps={eps:<6}: score(.95/.04,.99/.009,.999/.0009,1/0) =', ' '.join(f'{v:5.2f}' for v in vals),
          f' cap=log((1+eps)/eps)={math.log((1+eps)/eps):.2f}')

print('\n== (f) mass tolerance: y+n+u may be 1.025; yes is not renormalised')
q = {'t': (F('.80'), F('.20'), F('.025')), 'c': Q('0')}
print('  y=.80 n=.20 u=.025 accepted; net =', float(net_score(q, 't', [], ['c'])), '(unknown_penalty .25 * .025)')

print('\n== (g) prerequisite gate is a hard threshold: v=.49 vs .50 (floor .50)')
for yv in ('.49', '.50'):
    q = {'t': Q('.95'), 'v': Q(yv, u='.30')}
    print(f'  y_v={yv}:', capsule(q, 't', ['v'], [], [], cutoff=F('.5')))
