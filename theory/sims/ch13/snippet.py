from itertools import product
cnt = {(1,0,0): (6,2), (1,1,0): (1,0), (1,0,1): (1,0), (1,1,1): (2,0),
       (0,0,0): (1,7), (0,1,1): (3,1)}           # (b,p,q): (S 个数, B 个数)
X = list(product([0, 1], repeat=3))             # 8 种事实组合
H = [dict(zip(X, lab)) for lab in product('SB', repeat=8)]   # 256 条规则

def err(h):                                     # 训练错误数
    return sum(cnt[x][1] if h[x] == 'S' else cnt[x][0] for x in cnt)

def trees(free):                                # 深度不超过 3、同一路径不重复问
    out = ['S', 'B']
    for j in free:
        sub = trees([k for k in free if k != j])
        out += [(j, l, r) for l in sub for r in sub]   # (问的事实, 否, 是)
    return out

def run(t, x):
    while not isinstance(t, str):
        t = t[2] if x[t[0]] else t[1]
    return t

T = [{x: run(t, x) for x in X} for t in trees([0, 1, 2])]
e_min = min(err(h) for h in H)
for k in range(3):
    R = [h for h in H if err(h) <= e_min + k]
    RT = [h for h in T if err(h) <= e_min + k]
    print(k, len(R), len(R) / len(H), len(RT), round(len(RT) / len(T), 4))
