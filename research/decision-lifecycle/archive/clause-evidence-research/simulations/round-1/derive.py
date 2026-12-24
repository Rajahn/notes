"""Arithmetic on the aggregate counts reported in BENCHMARK_REVIEW.md. No simulation."""
import math, sys
sys.path.insert(0, __import__('os').environ['CAPE_REPO'])  # checkout of the reviewed commit
from cli.iteration.ceiling_statistics import upper_bound, lower_bound, tail_at_least
def ucb(k, n, a=.05): return upper_bound(k, n, a)
print('== denominators'); 
for tp, r in ((19,.2088),(27,.2967),(31,.3407),(31,.3483),(26,.2857),(33,.7021)): print(tp, r, 'M total ~', round(tp/r, 2))
print('== third holdout by subtraction (assumes the three sets are disjoint)')
tot=(774,71,0,7); a=(308,31,0,1); b=(313,33,0,1); c=tuple(t-x-y for t,x,y in zip(tot,a,b)); print(c, 'precision', c[1]/(c[1]+c[2]+c[3]), 'net', c[1]-20*c[2]-2*c[3])
def fisher(a1,n1,a2,n2):
    K=a1+a2; N=n1+n2
    pm=lambda x: math.comb(n1,x)*math.comb(n2,K-x)/math.comb(N,K)
    p0=pm(a1); return sum(pm(x) for x in range(max(0,K-n2),min(K,n1)+1) if pm(x)<=p0*(1+1e-9))
print('FP share 5/12 vs 2/66, Fisher two-sided p =', fisher(5,12,2,66))
print('precision overall', 71/78, ' pooled net', 71-14)
print('== 45-case dialogue slice net: before', 7-20-2, 'after', 12-20-2, ' M total ~', 7/.389, 12/.667)
print('== FP-N upper bounds, per fire (95% one-sided)')
for k,n,name in ((0,32,'main 31+0+1'),(0,78,'all three holdouts'),(1,14,'dialogue slice'),(1,92,'three holdouts + slice if disjoint'),(0,8,'seam+stain+hw'),(0,4,'seam'),(0,2,'stain')): print(name, k, n, round(ucb(k,n),4))
be=1/21; print('break-even FP-N share per fire, no U', be, ' clean fires for 95%:', math.ceil(math.log(.05)/math.log(1-be)), ' 90%:', math.ceil(math.log(.1)/math.log(1-be)))
for u in (0,.03,.09): 
    t=(1-3*u)/21; print('  with U share', u, 'break-even N share', round(t,4), 'clean-of-N fires for 95%', math.ceil(math.log(.05)/math.log(1-t)))
print('== P(0 FP-N seen) when the true marginal N share is theta, over the new fires needed')
for new in (14,27):
    print(new, {th: round((1-th)**new,3) for th in (.02,.05,.10)})
print('== reread bounds'); 
for k,n,name in ((3,32,'dev flips'),(0,17,'holdout flips'),(10,38,'form'),(11,38,'clarity')): print(name, k/n, 'CI95 one-sided', round(lower_bound(k,n),3), round(ucb(k,n),3))
print('zoom explains 3 of 3 flipped cases: lower 95%', round(lower_bound(3,3),3))
print('== recall targets on 89 M:', {r: math.ceil(r*89) for r in (.5,.6,.65)}, 'extra over 31:', {r: math.ceil(r*89)-31 for r in (.5,.6,.65)})
print('main holdout blocked 34..39 =', 34/89, 39/89, ' perception 16..17', 16/89, 17/89, ' input', 8/89)
print('== external shield, kill-on-hit: P(kill | rule family that never fires on a true N), 100 packets')
for rho in (.07,.13,.20):
    print('hidden M share', rho, {s: round(1-(1-s)**(100*rho),3) for s in (.02,.05,.10,.35)}, ' at 1000 packets', {s: round(1-(1-s)**(1000*rho),3) for s in (.02,.05,.10,.35)})
print('== screened 100-packet pool with 0 hits: upper bound on fire rate', round(ucb(0,100),4))
