#!/usr/bin/env python3
"""第十四课 MMS2 例题答案的独立验算（数值与符号）。

每道题由题干出发重新计算：求交点用 numpy 解方程，最值用网格搜索，
不依赖讲义中的推导公式。运行：python3 Lessons/Lesson14/checks/verify_mms2.py
"""
import math
import numpy as np
import sympy as sp

rng = np.random.default_rng(1402)
results = []


def check(name, cond, info=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + info if info else ''))


def line_conic(px, py, dx, dy, A, B, C, D, E, F):
    """(px+s dx, py+s dy) 代入 Ax^2+Bxy+Cy^2+Dx+Ey+F=0 的实根 s。"""
    a = A * dx * dx + B * dx * dy + C * dy * dy
    b = 2 * A * px * dx + B * (px * dy + py * dx) + 2 * C * py * dy + D * dx + E * dy
    c = A * px * px + B * px * py + C * py * py + D * px + E * py + F
    if abs(a) < 1e-14:
        return [] if abs(b) < 1e-14 else [-c / b]
    disc = b * b - 4 * a * c
    if disc < -1e-12:
        return []
    disc = max(disc, 0.0)
    return [(-b - math.sqrt(disc)) / (2 * a), (-b + math.sqrt(disc)) / (2 * a)]


def tri(a_, b_, c_):
    return abs((b_[0] - a_[0]) * (c_[1] - a_[1]) - (c_[0] - a_[0]) * (b_[1] - a_[1])) / 2


# ---------------- 例1：PE·PF 的范围 [-3,5]
vals = []
for th in np.linspace(0, 2 * math.pi, 4001):
    P_ = np.array([2 * math.cos(th), math.sqrt(3) * math.sin(th)])
    for ph in np.linspace(0, math.pi, 7):
        E_ = np.array([1 + 2 * math.cos(ph), 2 * math.sin(ph)])
        F_ = np.array([1 - 2 * math.cos(ph), -2 * math.sin(ph)])
        vals.append(np.dot(E_ - P_, F_ - P_))
check('例1 范围 [-3,5]', abs(min(vals) + 3) < 1e-9 and abs(max(vals) - 5) < 1e-9, f'{min(vals):.6f},{max(vals):.6f}')

# ---------------- 例2：k_OP k_OQ=-1/4 ⇒ |OP|^2+|OQ|^2=20
ok = True
for kv in rng.uniform(-6, 6, 300):
    if abs(kv) < 1e-3:
        continue
    for kk in (kv, -1 / (4 * kv)):
        pass
    xp2 = 16 / (1 + 4 * kv * kv)
    k2 = -1 / (4 * kv)
    xq2 = 16 / (1 + 4 * k2 * k2)
    tot = xp2 * (1 + kv * kv) + xq2 * (1 + k2 * k2)
    ok &= abs(tot - 20) < 1e-9
check('例2 定值 20', ok)

# ---------------- 例3：友善点，答案 A
ok = True
for t in np.linspace(-50, 50, 2001):
    # 寻找抛物线上的 A(a,a^2)，使 B=2A-P 在抛物线上
    roots = np.roots([2, -4 * t, t * t + t - 1])
    real = [r.real for r in roots if abs(r.imag) < 1e-9]
    if not real:
        ok = False
        continue
    av = real[0]
    P_ = np.array([t, t - 1]); A_ = np.array([av, av * av]); B_ = 2 * A_ - P_
    ok &= abs(B_[1] - B_[0] ** 2) < 1e-6 * max(1, abs(B_[1])) and np.linalg.norm(B_ - A_) > 1e-9
check('例3 直线上每点都是友善点（答案 A）', ok)

# ---------------- 例4：y^2=4x，过 M(8,-4) 的弦，以 AB 为直径的圆恒过 N(4,4)
ok = True
N_ = np.array([4.0, 4.0])
for ang in rng.uniform(0, math.pi, 400):
    d = (math.cos(ang), math.sin(ang))
    ss = line_conic(8, -4, d[0], d[1], 0, 0, 1, -4, 0, 0)
    if len(ss) != 2 or abs(ss[0] - ss[1]) < 1e-9:
        continue
    A_ = np.array([8 + ss[0] * d[0], -4 + ss[0] * d[1]]); B_ = np.array([8 + ss[1] * d[0], -4 + ss[1] * d[1]])
    ok &= abs(np.dot(A_ - N_, B_ - N_)) < 1e-6
check('例4 圆恒过 N(4,4)', ok)
# 唯一性：抛物线上其他点不满足（取两条直线检验）
n = sp.symbols('n', real=True)
cand = []
for nv in np.linspace(-20, 20, 4001):
    Nv = np.array([nv * nv / 4, nv])
    good = True
    for ang in (0.3, 1.2, 2.5):
        d = (math.cos(ang), math.sin(ang))
        ss = line_conic(8, -4, d[0], d[1], 0, 0, 1, -4, 0, 0)
        A_ = np.array([8 + ss[0] * d[0], -4 + ss[0] * d[1]]); B_ = np.array([8 + ss[1] * d[0], -4 + ss[1] * d[1]])
        if abs(np.dot(A_ - Nv, B_ - Nv)) > 1e-6:
            good = False
    if good:
        cand.append(nv)
check('例4 定点唯一', cand == [4.0], str(cand))

# ---------------- 例5：x^2/4+y^2=1，P(0,1)，k_PA k_PB=1，直角三角形时 l 的斜率 ±√2/2
def pts(kv):
    A_ = None
    for kk in (kv, 1 / kv):
        ss = [s for s in line_conic(0, 1, 1, kk, 1, 0, 4, 0, 0, -4) if abs(s) > 1e-12]
        X = np.array([ss[0], 1 + kk * ss[0]])
        if A_ is None:
            A_ = X
        else:
            B_ = X
    return np.array([0, 1.0]), A_, B_

slopes = set()
grid = np.concatenate([np.linspace(-20, -1e-3, 40000), np.linspace(1e-3, 20, 40000)])
def g(kv, j):
    P_, A_, B_ = pts(kv)
    if j == 0:
        return np.dot(A_ - P_, B_ - P_)
    if j == 1:
        return np.dot(P_ - A_, B_ - A_)
    return np.dot(P_ - B_, A_ - B_)
for j in range(3):
    vals = np.array([g(kv, j) for kv in grid])
    sg = np.sign(vals)
    for i in np.where(sg[:-1] * sg[1:] < 0)[0]:
        lo, hi = grid[i], grid[i + 1]
        if lo < 0 < hi:
            continue
        for _ in range(80):
            mid = (lo + hi) / 2
            if np.sign(g(mid, j)) == np.sign(g(lo, j)):
                lo = mid
            else:
                hi = mid
        kv = (lo + hi) / 2
        if abs(abs(kv) - 1) < 1e-6:
            continue
        P_, A_, B_ = pts(kv)
        slopes.add(round((B_[1] - A_[1]) / (B_[0] - A_[0]), 9))
check('例5 斜率 ±√2/2', slopes == {round(math.sqrt(2) / 2, 9), round(-math.sqrt(2) / 2, 9)}, str(slopes))

# ---------------- 例6：x^2/3+y^2=1，P(-2,0)，C、D、Q 共线 ⇔ k=1
def second(A_):
    d = A_ - np.array([-2.0, 0])
    ss = line_conic(-2, 0, d[0], d[1], 1, 0, 3, 0, 0, -3)
    s = [v for v in ss if abs(v - 1) > 1e-9][0]
    return np.array([-2 + s * d[0], s * d[1]])

Q_ = np.array([-1.75, 0.25])
ok1, ok2 = True, True
for kv in [1.0] + list(rng.uniform(-3, 3, 200)):
    for m in rng.uniform(-1.9, 1.9, 5):
        ss = line_conic(0, m, 1, kv, 1, 0, 3, 0, 0, -3)
        if len(ss) != 2 or abs(ss[0] - ss[1]) < 1e-6:
            continue
        A_ = np.array([ss[0], m + kv * ss[0]]); B_ = np.array([ss[1], m + kv * ss[1]])
        if min(np.linalg.norm(A_ - np.array([-1.5, s * 0.5])) for s in (1, -1)) < 1e-6 or min(np.linalg.norm(B_ - np.array([-1.5, s * 0.5])) for s in (1, -1)) < 1e-6:
            continue
        C_, D_ = second(A_), second(B_)
        cr = (C_[0] - Q_[0]) * (D_[1] - Q_[1]) - (C_[1] - Q_[1]) * (D_[0] - Q_[0])
        if kv == 1.0:
            ok1 &= abs(cr) < 1e-9
        elif abs(kv - 1) > 1e-3:
            ok2 &= abs(cr) > 1e-9
check('例6 k=1 时共线', ok1)
check('例6 k≠1 时不共线', ok2)

# ---------------- 例7：y^2=8x，T(t,0)，△TMN 面积最小值 16
ok = True
for t in (0.5, 1, 2, 5):
    best = 1e9
    for ang in np.linspace(0.01, math.pi / 2 - 0.01, 20000):
        mids = []
        for a_ in (ang, ang + math.pi / 2):
            d = (math.cos(a_), math.sin(a_))
            ss = line_conic(t, 0, d[0], d[1], 0, 0, 1, -8, 0, 0)
            mids.append(np.array([t + (ss[0] + ss[1]) / 2 * d[0], (ss[0] + ss[1]) / 2 * d[1]]))
        best = min(best, tri(np.array([t, 0.0]), mids[0], mids[1]))
    ok &= abs(best - 16) < 1e-6
check('例7 面积最小值 16（t=0.5,1,2,5）', ok)

# ---------------- 例8：x^2/3-y^2/39=1，A(-9,0)，M 为 AN 的中点 ⇒ N(4,±13)
x0, y0 = sp.symbols('x0 y0', real=True)
sol = sp.solve([x0 ** 2 / 3 - y0 ** 2 / 39 - 1, ((x0 - 9) / 2) ** 2 / 3 - (y0 / 2) ** 2 / 39 - 1], [x0, y0], dict=True)
sol = sorted([(s[x0], s[y0]) for s in sol])
check('例8 N(4,±13)', sol == [(4, -13), (4, 13)], str(sol))
# 直线 AN 与双曲线只交于 M、N
ss = line_conic(-9, 0, 1, 1, 13, 0, -1, 0, 0, -39)
check('例8 直线 y=x+9 的交点 x=-5/2、4', sorted(round(-9 + s, 9) for s in ss) == [-2.5, 4.0])

# ---------------- 例9：x^2/9+y^2=1，|DE| 的范围 [4,+∞)
vals = []
for kv in np.concatenate([np.linspace(-30, -1e-3, 30000), np.linspace(1e-3, 30, 30000)]):
    ss = [s for s in line_conic(3, 0, 1, kv, 1, 0, 9, 0, 0, -9) if abs(s) > 1e-12]
    Q_ = np.array([3 + ss[0], kv * ss[0]]); R_ = -Q_
    D_ = np.array([-3, kv * (-6)])
    kr = R_[1] / (R_[0] - 3)
    E_ = np.array([-3, kr * (-6)])
    vals.append(abs(D_[1] - E_[1]))
vals = np.array(vals)
kk = 1 / 3
ssk = [s for s in line_conic(3, 0, 1, kk, 1, 0, 9, 0, 0, -9) if abs(s) > 1e-12]
Qk = np.array([3 + ssk[0], kk * ssk[0]])
DEk = abs(kk * (-6) - (-Qk[1]) / (-Qk[0] - 3) * (-6))
check('例9 最小值 4（k=1/3 取到），可任意大', abs(DEk - 4) < 1e-12 and vals.min() > 4 - 1e-12 and vals.max() > 100, f'grid min={vals.min():.9f}')

# ---------------- 例10：F1M·F2N=1
ok = True
for kv in rng.uniform(-5, 5, 300):
    for sgn in (1, -1):
        t = sgn * math.sqrt(2 * kv * kv + 1)
        disc = (4 * kv * t) ** 2 - 4 * (1 + 2 * kv * kv) * (2 * t * t - 2)
        ok &= abs(disc) < 1e-7 * (1 + t * t)
        nvec = np.array([kv, -1.0])
        def foot(F):
            lam = -(kv * F[0] - F[1] + t) / (kv * kv + 1)
            return F + lam * nvec
        F1, F2 = np.array([-1.0, 0]), np.array([1.0, 0])
        ok &= abs(np.dot(foot(F1) - F1, foot(F2) - F2) - 1) < 1e-9
check('例10 t^2=2k^2+1 且数量积为 1', ok)

# ---------------- 例11：x^2/8+y^2/4=1，切点弦与坐标轴围成三角形面积最小值 √2/8
best = 1e9
for th in np.linspace(0.001, math.pi / 2 - 0.001, 40001):
    Q_ = np.array([2 * math.sqrt(2) * math.cos(th), 2 * math.sin(th)])
    # 切点：单位圆上满足 OT⊥QT 的点
    d = np.linalg.norm(Q_)
    base = math.atan2(Q_[1], Q_[0]); off = math.acos(1 / d)
    T1 = np.array([math.cos(base + off), math.sin(base + off)])
    T2 = np.array([math.cos(base - off), math.sin(base - off)])
    # 直线 T1T2 与坐标轴的交点
    dx, dy = T2 - T1
    xi = T1[0] - T1[1] * dx / dy
    yi = T1[1] - T1[0] * dy / dx
    best = min(best, abs(xi * yi) / 2)
check('例11 面积最小值 √2/8', abs(best - math.sqrt(2) / 8) < 1e-8, f'{best:.10f}')

# ---------------- 例12（1）重心轨迹；（2）中点轨迹
ok = True
for th in rng.uniform(0, 2 * math.pi, 300):
    P_ = np.array([2 * math.cos(th), math.sin(th)])
    if abs(P_[1]) < 1e-6:
        continue
    G_ = P_ / 3
    ok &= abs(9 * G_[0] ** 2 / 4 + 9 * G_[1] ** 2 - 1) < 1e-9 and abs(G_[1]) > 0
check('例12（1）重心在 9x^2/4+9y^2=1 上，y≠0', ok)
ok, ys = True, []
for ang in np.linspace(0.001, math.pi - 0.001, 20001):
    d = (math.cos(ang), math.sin(ang))
    ss = line_conic(0, 2, d[0], d[1], 1, 0, 4, 0, 0, -4)
    if len(ss) != 2 or abs(ss[0] - ss[1]) < 1e-9:
        continue
    s = (ss[0] + ss[1]) / 2
    N_ = np.array([s * d[0], 2 + s * d[1]])
    ok &= abs(N_[0] ** 2 / 4 + (N_[1] - 1) ** 2 - 1) < 1e-9
    ys.append(N_[1])
ys = np.array(ys)
check('例12（2）中点在 x^2/4+(y-1)^2=1 上', ok)
ys_nonvert = ys[np.abs(ys) > 1e-9]
check('例12（2）0≤y<1/2：斜率不存在时为 O，其余 0<y<1/2', abs(ys.min()) < 1e-6 and ys_nonvert.min() > 0 and ys.max() < 0.5 and ys.max() > 0.499, f'{ys.min():.2e},{ys.max():.6f}')

# ---------------- 例13：直线 OM 斜率最大值 1/2
ok = True
for p in (0.3, 1, 2.5):
    best = max(yv / 5 / ((yv * yv / (2 * p) + 4 * p / 2) / 5) for yv in np.linspace(0.001, 20 * p, 200001))
    ok &= abs(best - 0.5) < 1e-8
check('例13 最大值 1/2', ok)

# ---------------- 例14：x^2=2y，互相垂直的切线交点在 y=-1/2 上
ok = True
for x1 in rng.uniform(-5, 5, 300):
    if abs(x1) < 1e-3:
        continue
    x2 = -1 / x1
    M = np.array([[x1, -1], [x2, -1]])
    P_ = np.linalg.solve(M, np.array([x1 * x1 / 2, x2 * x2 / 2]))
    ok &= abs(P_[1] + 0.5) < 1e-9
check('例14 交点在准线 y=-1/2 上', ok)

n_fail = sum(1 for _, okk in results if not okk)
print(f'{len(results)} checks, {n_fail} failed')
raise SystemExit(1 if n_fail else 0)
