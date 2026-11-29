"""必要性/充分性概率的界：用线性规划在 (X, Y_0, Y_1) 的联合分布上验证 Tian–Pearl 界。"""
import numpy as np
from itertools import product
from scipy.optimize import linprog

cells = list(product([0, 1], repeat=3))  # (x, y0, y1)


def lp_range(obj, A_eq, b_eq, extra_zero=()):
    n = len(cells)
    bounds = [(0, 0) if c in extra_zero else (0, 1) for c in cells]
    lo = linprog(obj, A_eq=A_eq, b_eq=b_eq, bounds=bounds)
    hi = linprog(-np.array(obj), A_eq=A_eq, b_eq=b_eq, bounds=bounds)
    return (lo.fun if lo.success else None, -hi.fun if hi.success else None)


def constraints(px1, py_x1, py_x0, py1_given_x1=None, py1_given_x0=None, exogenous=False):
    """px1=P(X=1); py_x1=P(Y_1=1); py_x0=P(Y_0=1)。
    观察数据 P(Y=1|X=1), P(Y=1|X=0) 可选；exogenous 时用 P(Y_x) 代替。"""
    if exogenous:
        py1_given_x1, py1_given_x0 = py_x1, py_x0
    A, b = [], []
    A.append([1] * 8); b.append(1)
    A.append([1 if c[0] == 1 else 0 for c in cells]); b.append(px1)
    A.append([1 if c[2] == 1 else 0 for c in cells]); b.append(py_x1)
    A.append([1 if c[1] == 1 else 0 for c in cells]); b.append(py_x0)
    # 观察：P(X=1,Y=1) = P(X=1, Y_1=1)；P(X=0,Y=1)=P(X=0,Y_0=1)
    A.append([1 if (c[0] == 1 and c[2] == 1) else 0 for c in cells]); b.append(px1 * py1_given_x1)
    A.append([1 if (c[0] == 0 and c[1] == 1) else 0 for c in cells]); b.append((1 - px1) * py1_given_x0)
    return np.array(A, float), np.array(b, float)


def pn_ps_pns(px1, py_x1, py_x0, o1=None, o0=None, exogenous=False, monotone=False):
    A, b = constraints(px1, py_x1, py_x0, o1, o0, exogenous)
    if exogenous:
        o1, o0 = py_x1, py_x0
    pxy = px1 * o1           # P(x,y)
    pxpy_ = (1 - px1) * (1 - o0)  # P(x',y')
    zero = [c for c in cells if c[1] == 1 and c[2] == 0] if monotone else []
    # PN = P(Y_0=0 | X=1, Y=1) = P(X=1,Y_1=1,Y_0=0)/P(x,y)
    pn = [1 / pxy if (c[0] == 1 and c[2] == 1 and c[1] == 0) else 0 for c in cells]
    ps = [1 / pxpy_ if (c[0] == 0 and c[1] == 0 and c[2] == 1) else 0 for c in cells]
    pns = [1 if (c[1] == 0 and c[2] == 1) else 0 for c in cells]
    return {k: lp_range(o, A, b, zero) for k, o in [('PN', pn), ('PS', ps), ('PNS', pns)]}


def tp_exog(p1, p0):
    return {'PN': (max(0, (p1 - p0) / p1), min(1, (1 - p0) / p1)),
            'PS': (max(0, (p1 - p0) / (1 - p0)), min(1, p1 / (1 - p0))),
            'PNS': (max(0, p1 - p0), min(p1, 1 - p0))}


def tp_general(px1, py_x1, py_x0, o1, o0):
    pxy = px1 * o1; pxy_ = px1 * (1 - o1); px_y = (1 - px1) * o0; px_y_ = (1 - px1) * (1 - o0)
    py = pxy + px_y
    return {'PN': (max(0, (py - py_x0) / pxy), min(1, ((1 - py_x0) - px_y_) / pxy)),
            'PS': (max(0, (py_x1 - py) / px_y_), min(1, (py_x1 - pxy) / px_y_)),
            'PNS': (max(0, py_x1 - py_x0, py - py_x0, py_x1 - py),
                    min(py_x1, 1 - py_x0, pxy + px_y_, py_x1 - py_x0 + pxy_ + px_y))}


def fmt(d):
    return {k: tuple(round(x, 4) if x is not None else None for x in v) for k, v in d.items()}


print('外生, p1=0.56, p0=0.12')
print(' LP      :', fmt(pn_ps_pns(0.1, 0.56, 0.12, exogenous=True)))
print(' formula :', fmt(tp_exog(0.56, 0.12)))
print(' monotone:', fmt(pn_ps_pns(0.1, 0.56, 0.12, exogenous=True, monotone=True)))

print('练习：外生, p1=0.4, p0=0.3')
print(' LP      :', fmt(pn_ps_pns(0.5, 0.4, 0.3, exogenous=True)))
print(' formula :', fmt(tp_exog(0.4, 0.3)))

print('混杂：P(x)=0.1, 实验 P(y_1)=0.56, P(y_0)=0.12；观察 P(y|x)=0.70, P(y|x\')=0.11')
print(' LP      :', fmt(pn_ps_pns(0.1, 0.56, 0.12, 0.70, 0.11)))
print(' formula :', fmt(tp_general(0.1, 0.56, 0.12, 0.70, 0.11)))
print(' monotone:', fmt(pn_ps_pns(0.1, 0.56, 0.12, 0.70, 0.11, monotone=True)))
py = 0.1 * 0.7 + 0.9 * 0.11
print(' PN mono formula (P(y)-P(y_0))/P(x,y) =', (py - 0.12) / 0.07)
print(' ERR obs =', (0.70 - 0.11) / 0.70, ' ERR exp =', (0.56 - 0.12) / 0.56)
print(' PS mono formula (P(y_1)-P(y))/P(x\',y\') =', (0.56 - py) / (0.9 * 0.89))
print(' P(y)=', py)

# 随机检验公式与 LP 一致
rng = np.random.default_rng(0)
bad = 0
for _ in range(2000):
    q = rng.dirichlet(np.ones(8))
    pj = dict(zip(cells, q))
    px1 = sum(v for c, v in pj.items() if c[0] == 1)
    py1 = sum(v for c, v in pj.items() if c[2] == 1)
    py0 = sum(v for c, v in pj.items() if c[1] == 1)
    o1 = sum(v for c, v in pj.items() if c[0] == 1 and c[2] == 1) / px1
    o0 = sum(v for c, v in pj.items() if c[0] == 0 and c[1] == 1) / (1 - px1)
    lp = pn_ps_pns(px1, py1, py0, o1, o0)
    fm = tp_general(px1, py1, py0, o1, o0)
    for k in lp:
        if any(abs(a - b) > 1e-6 for a, b in zip(lp[k], fm[k])):
            bad += 1
print('random checks mismatches:', bad)
