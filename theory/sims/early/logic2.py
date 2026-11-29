import itertools
U=0.5
def kand(*xs): return min(xs)
def kor(*xs): return max(xs)
def knot(x): return 1-x
# ite consensus
for c,x,y in [(U,1,1),(U,0,0),(U,1,0)]:
    print(c,x,y,"kleene (c&x)|(~c&y)=",kor(kand(c,x),kand(knot(c),y)),"with consensus",kor(kand(c,x),kand(knot(c),y),kand(x,y)))
print("b|~b at U",kor(U,knot(U)))
# DPLL example unsat
cl=[[1,2],[-1,3],[-2,3],[-3,4],[-3,-4]]
sat=[v for v in itertools.product([0,1],repeat=4) if all(any((v[abs(l)-1]==1)==(l>0) for l in c) for c in cl)]
print("models",sat)
# Horn forward chaining
rules=[({'q','m'},'b'),({'a','b'},'s'),({'s'},'r')]
facts={'q','m','a'}
changed=True
while changed:
    changed=False
    for body,h in rules:
        if body<=facts and h not in facts: facts.add(h); changed=True; print("derive",h)
print(sorted(facts))
# resolution example: C1 ~a|~b|s, a, b, ~s
