import os, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from capsule import capsule
TSV = sys.argv[1] if len(sys.argv) > 1 else 'capsule_java.tsv'  # CapsuleCheck.java 的标准输出（两万行，未收录）
names = ['t', 'v', 'l1', 'l2', 'c1', 'c2']
bad = 0; n = 0
for line in open(TSV):
    params, expected = line.rstrip('\n').split('\t')
    xs = params.split()
    floor, slack, pen, up, noT, tau = (F(x) for x in xs[:6])
    nums = list(map(int, xs[6:]))
    q = {nm: (F(nums[3*i], 100), F(nums[3*i+1], 100), F(nums[3*i+2], 100)) for i, nm in enumerate(names)}
    got = capsule(q, 't', ['v'], ['l1', 'l2'], ['c1', 'c2'], floor=floor, slack=slack, penalty=pen,
                  unknown_penalty=up, no_threshold=noT, cutoff=tau)
    got = {True: 'true', False: 'false'}.get(got, got)
    n += 1; bad += got != expected
print('cases', n, 'mismatches', bad)
