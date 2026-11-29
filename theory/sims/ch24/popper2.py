import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import popper as P
gen=[];spec=[];tested=[];pg=0;ps=0;sols=[]
for h in P.hyps:
    if any(P.hsub(h,g) for g in gen): pg+=1; continue
    if any(P.hsub(s,h) for s in spec): ps+=1; continue
    C=set().union(*[P.cov[c] for c in h]); tp=C&set(P.pos); fp=C&set(P.neg)
    tested.append((P.size(h),len(h),len(tp),len(fp)))
    if len(tp)==4 and not fp: sols.append(h)
    if fp: gen.append(h)
    if len(tp)<4: spec.append(h)
print('total',len(P.hyps),'tested',len(tested),'pruned by gen',pg,'by spec',ps,'solutions',len(sols))
import collections
print(collections.Counter((s,n) for s,n,a,b in tested))
print('incomplete tested', sum(1 for t in tested if t[2]<4), 'inconsistent tested', sum(1 for t in tested if t[3]>0))
for h in sols: print([sorted(c[1]) for c in h])
print(collections.Counter(len(h) for h in P.hyps))
