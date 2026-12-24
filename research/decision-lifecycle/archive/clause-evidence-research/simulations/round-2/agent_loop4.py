"""Same stream of agent ideas, three gates. Synthetic numbers; see agent_loop.py for the world.
A  development gate + reused holdout, released at once.
B  one shared trial ledger, a confirmed N removes the block and restarts the ledger (my earlier proposal).
C  1) knock-out on facts: people check single asserted facts (they occur 1/pA as often as full rule hits);
      one false assertion sends the block back, K clean checks qualify it;
   2) qualified blocks are frozen into a batch with its own ledger on NEW rule hits, levels by e-LOND;
      a confirmed N drops that block and reopens the rest as a new batch (a new test, new level);
   3) after release 20% of automatic hits are audited; a confirmed N demotes the block."""
import numpy as np, sys
seed, reps, ideas, pA = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
GOOD, QLO, QHI, REUSE, MINTP = float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9])
BE, U, LAM, ALPHA, PER, K = 1/21, .05, .95/20, .05, 1500, 40
UPM, DOWN = .289/.121, (1-.289)/(1-.121)
util = lambda q: (1-q-U) - 2*U - 20*q
def world(rng): return [((rng.uniform(0, .01) if rng.random() < GOOD else rng.uniform(QLO, QHI)), np.exp(rng.uniform(np.log(.001), np.log(.01)))) for _ in range(ideas)]
def gate_a(rng, W):
    out = []
    for q, r in W:
        if rng.poisson(661*r*(1-q-U)*UPM*.9) < MINTP: continue
        n = rng.poisson(661*r*q*DOWN)
        if rng.random() > 1-(1-.2**n)**200: continue
        if any(rng.poisson(308*r*q*DOWN*.8) == 0 for _ in range(REUSE)): out.append((q, r))
    return out, 0
def gate_b(rng, W):
    zone, live, w, j, rev = {}, [], 1., 1, 0
    for i, (q, r) in enumerate(W):
        zone[i] = [q, r, 0]; ev = [b for b, z in zone.items() for _ in range(rng.poisson(PER*z[1]))]; rng.shuffle(ev)
        for b in ev:
            if b not in zone: continue
            rev += 1; x = rng.random()
            if x < zone[b][0]:
                del zone[b]; w = 1.; j += 1
                for z in zone.values(): z[2] = 0
                continue
            w *= 1+LAM*(-2 if x < zone[b][0]+U else 1); zone[b][2] += 1
            if w >= j*(j+1)/ALPHA:
                for k in [k for k, z in zone.items() if z[2] >= 3]: live.append(tuple(zone.pop(k)[:2]))
                w = 1.; j += 1
                for z in zone.values(): z[2] = 0
    return live, rev
def gate_c(rng, W, steps=5):
    trial, queue, batch, live, facts, hits, demoted = {}, {}, None, {}, 0, 0, 0
    t = R = 0; w = 1.; bad_batch = 0; harm = 0; need = 0
    for i, (q, r) in enumerate(W):
        if rng.poisson(661*r*q*DOWN) <= 1: trial[i] = [q, r, 0]          # honest development filter, no veto search
        for _ in range(steps):
            n = PER/steps
            for b in list(trial):
                q_, r_, c = trial[b]; m = rng.poisson(n*r_/pA); m = min(m, K-c); f = rng.random(m) < q_
                if f.any(): facts += int(np.argmax(f))+1; del trial[b]; continue
                facts += m; trial[b][2] += m
                if trial[b][2] >= K: queue[b] = trial.pop(b)[:2]
            if batch is None and queue and sum(z[1] for z in queue.values()) >= .004:
                batch, queue, w = queue, {}, 1.; t += 1; need = t*(t+1)/(ALPHA*(R+1))
            if batch:
                ev = [b for b, z in batch.items() for _ in range(rng.poisson(n*z[1]))]; rng.shuffle(ev)
                for b in ev:
                    if batch is None or b not in batch: continue
                    hits += 1; x = rng.random(); q_ = batch[b][0]
                    if x < q_:
                        del batch[b]; w = 1.; t += 1; need = t*(t+1)/(ALPHA*(R+1))
                        if not batch: batch = None
                        continue
                    w *= 1+LAM*(-2 if x < q_+U else 1)
                    if w >= need:
                        bad_batch += sum(z[1]*util(z[0]) for z in batch.values()) < 0
                        live.update(batch); batch = None; R += 1
            for b in list(live):
                q_, r_ = live[b][:2]; m = rng.poisson(n*r_); bad = rng.random(m) < q_; harm += bad.sum()
                hits += int(.2*m)
                if (bad & (rng.random(m) < .2)).any(): del live[b]; demoted += 1
    return [tuple(z[:2]) for z in live.values()], (facts, hits, bad_batch, R, demoted, harm)
def tally(bl):
    if not bl: return np.zeros(5)
    q, r = np.array(bl).T; return np.array([len(q), (q > BE).sum(), (r*util(q)).sum()*1e4, (r*q).sum()*1e4, (r*(1-q-U)).sum()/.121])
rows = {k: [] for k in 'AC'}; bad = []
for t in range(reps):
    rng = np.random.default_rng([seed, t]); W = world(rng)
    a, _ = gate_a(rng, W); rows['A'].append(tally(a)); c, x = gate_c(rng, W); rows['C'].append(tally(c)); bad.append(x)
f = lambda m: (m[:,0].mean(), m[:,1].sum()/max(m[:,0].sum(), 1), m[:,1].mean(), (m[:,1] > 0).mean(), m[:,2].mean(), m[:,4].mean())
A, C = (f(np.array(rows[k], float)) for k in 'AC')
tag = f'good {GOOD:.0%}, bad N share {QLO:.0%}-{QHI:.0%}, holdout tries {REUSE}, min TP {MINTP}, ideas {ideas}'
print(f'{tag:78s} OLD: released {A[0]:5.1f}, losing {A[2]:5.1f} ({A[1]:4.0%}), net/10k {A[4]:8.0f} | NEW: released {C[0]:4.1f}, losing {C[2]:.3f} ({C[1]:5.1%}), runs with any losing {C[3]:.1%}, losing batches/run {np.mean([b[2] for b in bad]):.3f}, fact checks {np.mean([b[0] for b in bad]):.0f}, hits judged {np.mean([b[1] for b in bad]):.0f}, real FP-N in service {np.mean([b[5] for b in bad]):.1f}, net/10k {C[4]:6.1f}, extra M {C[5]:.1%}')
