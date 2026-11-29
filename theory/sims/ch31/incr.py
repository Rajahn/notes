order=[('LB','R6b'),('LB','R10b'),('LS','R3b'),('LB','R9b'),('R1b','R3b'),('R2b','R3b'),('R3b','R4b'),('R3b','R5b'),
       ('LB','R3b'),('LS','R9b'),('R1b','R9b'),('R2b','R9b'),('R4b','R9b'),('R5b','R9b')]
cands=[frozenset()]
for cf in order:
    cf=frozenset(cf); new=[]
    for D in cands:
        if D&cf: new.append(D)
        else:
            for c in cf: new.append(D|{c})
    new=list(set(new))
    cands=[D for D in new if not any(E<D for E in new)]
    print(sorted(cf), '->', sorted(['{'+','.join(sorted(D))+'}' for D in cands],key=lambda s:(len(s),s)))
