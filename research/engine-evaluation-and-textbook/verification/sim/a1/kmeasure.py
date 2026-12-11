"""K = zlib(level 9, wbits 15, builtin dictionary) of reachable-description/1, same as cli/iteration/fit_structure.py."""
import sys, zlib, pathlib, random
sys.dont_write_bytecode = True
sys.path.insert(0, str(__import__('pathlib').Path(__import__('os').environ.get('ENGINE_REPO') or sys.exit('ENGINE_REPO 未设置：请设为 engine-cli-minimal 的检出目录（提交 b831a5f）')) / 'cli' / 'iteration'))
import fit_structure as fs  # read-only import; bytecode writing disabled
lock = fs.lock_background()
D = fs._dictionary(lock)
def K(raw):
    c = zlib.compressobj(9, zlib.DEFLATED, 15, 9, zlib.Z_DEFAULT_STRATEGY, zdict=D)
    return len(c.compress(raw) + c.flush())
KDESC = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent / 'kdesc')  # KDemo.java 导出的可达描述
for p in sorted(pathlib.Path(KDESC).glob('*.txt')):
    raw = p.read_bytes()
    print(f'{p.stem:35s} raw={len(raw):6d}  K={K(raw):5d}')
# deletion non-monotonicity search on a real description: delete one byte-span, does K grow?
raw = pathlib.Path(KDESC, 'V2_two_reads.txt').read_bytes()
base = K(raw); rng = random.Random(0); worse = 0; trials = 3000; best = None
for _ in range(trials):
    i = rng.randrange(len(raw)); j = min(len(raw), i + rng.randrange(1, 12))
    k = K(raw[:i] + raw[j:])
    if k > base:
        worse += 1
        if best is None or k - base > best[0]: best = (k - base, i, j)
print('deletion trials', trials, 'K increased after deleting bytes in', worse, 'cases; max increase', best)
# KPerm.java 导出的 24 种随机排列：六个读取用 `or` 连接，只改操作数的次序
ks = [K(p.read_bytes()) for p in sorted((pathlib.Path(__file__).resolve().parent / 'kperm').glob('*.txt'))]
print('or-permutations', len(ks), 'K min', min(ks), 'max', max(ks))
