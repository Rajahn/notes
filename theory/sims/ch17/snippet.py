import math
# (λ2, λ4, λ5) 的投票模式及其案例数；标签模型看不到金标签
D = {(1,1,1):50, (1,1,0):25, (1,1,-1):19, (1,-1,1):28, (1,-1,0):7,
     (1,-1,-1):25, (0,1,1):150, (0,1,0):65, (0,1,-1):91, (0,-1,1):60,
     (0,-1,0):79, (0,-1,-1):187, (-1,1,1):16, (-1,1,0):9, (-1,1,-1):41,
     (-1,-1,1):17, (-1,-1,0):33, (-1,-1,-1):98}
n, m = sum(D.values()), 3
beta = [sum(c for p, c in D.items() if p[j] != 0) / n for j in range(m)]

def posterior(p, pi, alpha):          # 命题 17.1：先验对数几率加上加权投票
    s = math.log(pi / (1 - pi))
    for v, a in zip(p, alpha):
        s += v * math.log(a / (1 - a))
    return 1 / (1 + math.exp(-s))

pi, alpha = 0.5, [0.7] * m
for _ in range(200):
    q = {p: posterior(p, pi, alpha) for p in D}                # E 步
    pi = sum(c * q[p] for p, c in D.items()) / n               # M 步
    alpha = [sum(c * (q[p] if p[j] == 1 else 1 - q[p])
                 for p, c in D.items() if p[j] != 0) / (beta[j] * n)
             for j in range(m)]
print(round(pi, 3), [round(a, 3) for a in alpha], [round(b, 3) for b in beta])
