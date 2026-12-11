"""Q3 failure boundary: continuous attribute (hue on a circle [0,1)), named into m equal bins.
Order end gives the canonical name of the true hue (exact). Item end: visual hue = h + s + N(0, sigma^2),
s ~ N(0, sigma_s^2) is a lighting shift shared by all photos of the case (nuisance).
Negatives: item hue == order hue. Positives: item hue = order hue + Delta (mod 1).
(A) bin-and-compare names; (B) metric test |hue_hat - h_order| > delta (needs an aligned metric);
(C) tag OCR: printed name read exactly when the tag is visible (coverage c), else unknown (abstain)."""
import random, math

def circ(d):
    d = (d + 0.5) % 1.0 - 0.5
    return abs(d)

def run(m, sigma, sigma_s, Delta, delta, n=100000, seed=11):
    rnd = random.Random(seed)
    fpA = fnA = fpB = fnB = 0
    for _ in range(n):
        h = rnd.random()
        s = rnd.gauss(0, sigma_s)
        # negative
        hb = (h + s + rnd.gauss(0, sigma)) % 1
        fpA += int(h * m) != int(hb * m)
        fpB += circ(hb - h) > delta
        # positive
        hp = (h + Delta) % 1
        hb2 = (hp + s + rnd.gauss(0, sigma)) % 1
        fnA += int(h * m) == int(hb2 * m)
        fnB += circ(hb2 - h) <= delta
    return fpA / n, fnA / n, fpB / n, fnB / n

print("(A) bins vs (B) metric threshold; Delta = true mismatch size, delta = metric threshold")
print("m   sigma  sigma_s  Delta | A: FPR   FNR  | B: FPR   FNR  (delta=Delta/2)")
for m in (4, 8, 16, 32):
    for sigma, sigma_s in ((0.01, 0.0), (0.01, 0.03)):
        for Delta in (0.05, 0.15):
            a, b, c, d = run(m, sigma, sigma_s, Delta, Delta / 2)
            print(f"{m:<3} {sigma:<6} {sigma_s:<7} {Delta:<5} |   {a:.3f}  {b:.3f} |   {c:.3f}  {d:.3f}")
print("\nclosed-form check for (A), sigma_s=0: P(cross a bin boundary) ~ m*E|N(0,sigma^2)| = m*sigma*sqrt(2/pi)")
for m in (8, 32):
    print(f"m={m}: approx {m*0.01*math.sqrt(2/math.pi):.4f}")
print("\n(C) tag OCR with coverage c and transcription error ~0: FPR=0, recall<=c, independent of sigma_s.")
