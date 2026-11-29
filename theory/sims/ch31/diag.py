"""Consistency-based diagnosis engine for the after-sales example (chapter 31).

Components:
  ('R', i, j)  reading of fact j (0=a,1=b,2=p) in case i      OK -> z_ij = reading
  ('L', name)  rule leaf                                       OK -> g*(v) = label(leaf) for v in leaf
  ('F', v)     fact-set adequacy at cell v                     OK -> every case whose true facts are v has y = g*(v)
All weak fault models (AB = no constraint).
"""
import itertools

Y = ['S', 'B', 'O']
CELLS = list(itertools.product([0, 1], repeat=3))

# rule 甲 as a tree on (a,b,p)
def leaf_jia(v):
    a, b, p = v
    if a == 0: return 'LO'
    if b == 1: return 'LS'
    return 'LB'
LABEL_JIA = {'LO': 'O', 'LS': 'S', 'LB': 'B'}

# rule 戊
def leaf_wu(v):
    a, b, p = v
    if a == 0: return 'LO'
    if b == 1: return 'LS1'
    if p == 1: return 'LS2'
    return 'LB'
LABEL_WU = {'LO': 'O', 'LS1': 'S', 'LS2': 'S', 'LB': 'B'}


class System:
    def __init__(self, cases, leaf_of, label, use_cells=True, single_F=False, verified=None):
        self.cases = cases            # list of (reading tuple, y)
        self.leaf_of = leaf_of
        self.label = label
        self.single_F = single_F
        self.verified = verified or {}  # (i,j) -> true value (gold)
        comps = []
        for i in range(len(cases)):
            for j in range(3):
                comps.append(('R', i, j))
        for l in sorted(label):
            comps.append(('L', l))
        if single_F:
            comps.append(('F', 'all'))
        else:
            for v in CELLS:
                comps.append(('F', v))
        self.comps = comps

    def consistent(self, ab):
        ab = set(ab)
        # fixed cells
        fixed = {}
        free = []
        for v in CELLS:
            l = self.leaf_of(v)
            if ('L', l) in ab:
                free.append(v)
            else:
                fixed[v] = self.label[l]
        # allowed z per case
        allowed = []
        for i, (rd, y) in enumerate(self.cases):
            opts = []
            for j in range(3):
                if (i, j) in self.verified:
                    vals = [self.verified[(i, j)]]
                    if ('R', i, j) not in ab and self.verified[(i, j)] != rd[j]:
                        return False
                elif ('R', i, j) in ab:
                    vals = [0, 1]
                else:
                    vals = [rd[j]]
                opts.append(vals)
            allowed.append(list(itertools.product(*opts)))
        def Fab(v):
            return ('F', 'all') in ab if self.single_F else ('F', v) in ab
        for assign in itertools.product(Y, repeat=len(free)):
            g = dict(fixed)
            g.update(zip(free, assign))
            ok = True
            for i, (rd, y) in enumerate(self.cases):
                if not any(Fab(z) or g[z] == y for z in allowed[i]):
                    ok = False
                    break
            if ok:
                return True
        return False

    def minimal_diagnoses(self, maxsize=4, relevant=None):
        comps = relevant if relevant is not None else self.comps
        found = []
        for k in range(0, maxsize + 1):
            for D in itertools.combinations(comps, k):
                Ds = set(D)
                if any(f <= Ds for f in found):
                    continue
                if self.consistent(Ds):
                    found.append(frozenset(Ds))
        return found


def name(c):
    if c[0] == 'R':
        return 'R%d%s' % (c[1] + 1, 'abp'[c[2]])
    if c[0] == 'L':
        return c[1]
    if c[1] == 'all':
        return 'F'
    return 'F' + ''.join(map(str, c[1]))


def show(ds):
    out = []
    for d in sorted(ds, key=lambda s: (len(s), sorted(map(name, s)))):
        out.append('{' + ','.join(sorted(map(name, d))) + '}')
    return out


# minimal hitting sets (brute force) and transversal duality
def min_hitting_sets(family, universe):
    res = []
    universe = sorted(universe, key=str)
    for k in range(0, len(universe) + 1):
        for H in itertools.combinations(universe, k):
            Hs = set(H)
            if any(r <= Hs for r in res):
                continue
            if all(Hs & set(F) for F in family):
                res.append(frozenset(Hs))
    return res
