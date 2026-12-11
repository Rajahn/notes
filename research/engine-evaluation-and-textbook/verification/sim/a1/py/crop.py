"""Port of ImageCropper.interval (engine/service/.../ImageCropper.java:65-78); relative coverage per size."""
import math
def interval(low, high, size, padding):
    a = max(0, min(1000, low)) * size / 1000; b = max(0, min(1000, high)) * size / 1000
    if a >= b: raise ValueError('empty crop')
    pad = (b - a) * padding
    start = math.floor(max(0, a - pad)); end = math.ceil(min(size, b + pad))
    minimum = min(size, max(16, math.floor(size * .05 + 0.5)))   # Java Math.round = floor(x+0.5)
    if end - start < minimum:
        start = max(0, min(size - minimum, math.floor((a + b - minimum) / 2))); end = start + minimum
    return start, end, a, b
print('logical box x in [400,410]/1000, pad .25; columns: size -> pixel interval, relative interval, enlargement factor')
for size in (100, 320, 640, 1280, 4000):
    s, e, a, b = interval(400, 410, size, .25)
    print(f'  {size:5d}px -> [{s},{e}) = [{s/size:.4f},{e/size:.4f}]  width {(e-s)/size*1000:.1f}/1000 vs logical 10/1000 (x{(e-s)/(b-a):.1f})')
print('logical box [400,600] (no min-size), pad 0:')
for size in (333, 1000, 1001, 4031):
    s, e, a, b = interval(400, 600, size, 0)
    print(f'  {size:5d}px -> [{s},{e}) rel [{s/size:.5f},{e/size:.5f}] logical [{a:.2f},{b:.2f}]')
print('recentre case can drop up to 0.5px of the logical box:')
worst = 0
for size in range(16, 400):
    for lo in range(0, 1000, 7):
        for w in (1, 2, 3, 5, 8, 13):
            try: s, e, a, b = interval(lo, lo + w, size, 0)
            except ValueError: continue
            worst = max(worst, b - e, s - a)
print(f'  max uncovered logical extent over scan = {worst:.3f} px')
print('clamping: box (-100, 1200) on 1000px ->', interval(-100, 1200, 1000, 0)[:2], '; box (1200,1300) ->', end='')
try: interval(1200, 1300, 1000, 0)
except ValueError as e: print(' ValueError', e)
