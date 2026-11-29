from diag import *
# Example A: one case, rule 戊, readings (1,0,0), recorded S
for singleF in [True, False]:
    sysA = System([((1,0,0),'S')], leaf_wu, LABEL_WU, single_F=singleF)
    ds = sysA.minimal_diagnoses(maxsize=3)
    print('singleF', singleF, show(ds))
    comps = set().union(*ds)
    conf = min_hitting_sets(ds, comps)
    print(' minimal conflicts (as transversal of diagnoses):', show(conf))
    # verify each is a conflict: assuming all in conflict OK is inconsistent
    for C in conf:
        others = [c for c in sysA.comps if c not in C]
        print('  ', show([C]), 'inconsistent when all OK:', not sysA.consistent(others))
