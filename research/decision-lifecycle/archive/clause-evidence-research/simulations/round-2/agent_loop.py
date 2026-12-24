"""An autonomous agent keeps proposing rule blocks. Which gate stays safe as it tries more?
Truth of an idea: N share q. 20% good (q 0-1%), 80% bad (q 6-50%). U share 5%. Fire rate 0.1-1% of tickets.
Old gate: >=5 TP and zero FP-N on 661 development cases after a search over 200 spurious vetoes,
          then zero FP-N on a reused 308-case holdout, 5 submissions per idea, auto release at once.
New gate: best development variant enters trial; every trial fire on NEW tickets is judged by people;
          blocks share one betting ledger; a confirmed N removes that block and opens a new ledger that
          spends the next slice of the error budget; release needs W >= 1/alpha_j and >=3 clean fires per block.
Both development sets are M-enriched (28.9% vs 12.1%), as in the reported data. Synthetic numbers."""
import numpy as np, sys
seed, reps, ideas = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed); BE = 1/21; U = .05; UPM, DOWN = .289/.121, (1-.289)/(1-.121); LAM = .95/20; ALPHA = .05
PER_IDEA = 1500                                     # fresh tickets that arrive per idea
def idea():
    q = rng.uniform(0, .01) if rng.random() < .2 else rng.uniform(.06, .5)
    return q, np.exp(rng.uniform(np.log(.001), np.log(.01)))
def old_gate(q, r):
    tp = rng.poisson(661*r*(1-q-U)*UPM*.9); n = rng.poisson(661*r*q*DOWN)
    if tp < 5: return False
    if rng.random() > 1-(1-.2**n)**200: return False            # some spurious veto cleans the development set
    return any(rng.poisson(308*r*q*DOWN*.8) == 0 for _ in range(5))
res = {'old': [], 'new': []}
for _ in range(reps):
    zone, live, W, j, reviews, pooled_bad, ledgers = {}, {}, 1.0, 1, 0, 0, 0
    old = []
    for i in range(ideas):
        q, r = idea()
        if old_gate(q, r): old.append((q, r))
        zone[i] = [q, r, 0]
        ev = []
        for b, (qb, rb, _) in zone.items(): ev += [b]*rng.poisson(PER_IDEA*rb)
        rng.shuffle(ev)
        for b in ev:
            if b not in zone: continue
            reviews += 1; x = rng.random(); qb = zone[b][0]
            if x < qb: del zone[b]; W = 1.0; j += 1; [z.__setitem__(2, 0) for z in zone.values()]; continue
            W *= 1 + LAM*(-2 if x < qb+U else 1); zone[b][2] += 1
            if W >= j*(j+1)/ALPHA:                              # sum of alpha/(j(j+1)) = alpha
                ready = {k: z for k, z in zone.items() if z[2] >= 3}
                if ready:
                    tot = sum(z[1] for z in ready.values()); util = sum(z[1]*((1-z[0]-U)-2*U-20*z[0]) for z in ready.values())
                    pooled_bad += util < 0; ledgers += 1
                    for k in ready: live[k] = zone.pop(k)
                W = 1.0; j += 1; [z.__setitem__(2, 0) for z in zone.values()]
    def tally(blocks):
        if not blocks: return 0, 0, 0., 0.
        q = np.array([b[0] for b in blocks]); r = np.array([b[1] for b in blocks])
        return len(q), int((q > BE).sum()), float((r*((1-q-U)-2*U-20*q)).sum()*1e4), float((r*q).sum()*1e4)
    res['old'].append(tally(old)); res['new'].append(tally(list(live.values())) + (reviews, pooled_bad, ledgers))
o, n = np.array(res['old'], float), np.array(res['new'], float)
print(f"ideas {ideas:3d} | OLD released {o[:,0].mean():5.1f}, losing ones {o[:,1].sum()/max(o[:,0].sum(),1):4.0%}, net per 10k tickets {o[:,2].mean():8.1f}, FP-N {o[:,3].mean():6.1f}"
      f" || NEW released {n[:,0].mean():5.1f}, losing ones {n[:,1].sum()/max(n[:,0].sum(),1):5.1%}, net {n[:,2].mean():7.1f}, FP-N {n[:,3].mean():5.2f}, reviews {n[:,4].mean():6.0f}, runs with a losing pooled release {(n[:,5]>0).mean():.1%}")
