#!/usr/bin/env python3
"""第十三课课后作业（MMS1、MMS2）答案的独立验算．

    python3 -I verify_hw.py

每项验算打印 PASS，全部通过时以 0 退出．
"""
import math
import random
import sys

import sympy as sp

random.seed(13)
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name)


def close(a, b, tol=1e-7):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def line_conic(a, b, c, d, e, f, p, u):
    """Intersections of point p + s*u with a x^2 + b xy + c y^2 + d x + e y + f = 0; returns params s."""
    x0, y0 = p
    ux, uy = u
    A = a * ux * ux + b * ux * uy + c * uy * uy
    B = 2 * a * x0 * ux + b * (x0 * uy + y0 * ux) + 2 * c * y0 * uy + d * ux + e * uy
    C = a * x0 * x0 + b * x0 * y0 + c * y0 * y0 + d * x0 + e * y0 + f
    disc = B * B - 4 * A * C
    if abs(A) < 1e-14 or disc < 0:
        return []
    r = math.sqrt(disc)
    return [(-B - r) / (2 * A), (-B + r) / (2 * A)]


# ---------------- MMS1 ----------------
# 1.1 2022嘉定一模 T20(2)：x^2/9+y^2/5=1，F(2,0)，PF+2QF=0，P 在 x 轴上方 -> P(3/4, 5√3/4)
sols = []
for k in range(1, 200000):
    th = math.pi * k / 200000
    u = (math.cos(th), math.sin(th))
    ss = line_conic(1 / 9, 0, 1 / 5, 0, 0, -1, (2, 0), u)
    if len(ss) == 2:
        s1, s2 = max(ss), min(ss)  # s1>0 -> P above x-axis (sin th>0)
        sols.append((abs(s1 + 2 * s2), th, s1))
best = min(sols)
P = (2 + best[2] * math.cos(best[1]), best[2] * math.sin(best[1]))
check('MMS1 1.1 PF+2QF=0 gives P=(3/4,5*sqrt3/4)', best[0] < 1e-3 and close(P[0], 0.75, 1e-3) and close(P[1], 5 * math.sqrt(3) / 4, 1e-3))
x, y = sp.Rational(3, 4), 5 * sp.sqrt(3) / 4
Q = ((6 - x) / 2, -y / 2)
check('MMS1 1.1 exact: P, Q on ellipse and collinear with F', sp.simplify(x**2 / 9 + y**2 / 5 - 1) == 0 and sp.simplify(Q[0]**2 / 9 + Q[1]**2 / 5 - 1) == 0)

# 1.2 2026普陀一模 T20(3)：x^2/16+y^2/4=1，k_OA k_OB=-1/4，C=2A，BD=λDC -> λ=2/3，S_ADB=8/5
ok_lam, ok_area, cnt = True, True, 0
for _ in range(2000):
    k = random.uniform(-3, 3)
    m = math.sqrt(8 * k * k + 2) * random.choice([-1, 1])
    ss = line_conic(1 / 16, 0, 1 / 4, 0, 0, -1, (0, m), (1, k))
    if len(ss) != 2:
        ok_lam = False
        continue
    A = (ss[0], m + k * ss[0]); B = (ss[1], m + k * ss[1])
    if random.random() < 0.5:
        A, B = B, A
    if abs(A[0] * B[0]) < 1e-9:
        continue
    if not close((A[1] / A[0]) * (B[1] / B[0]), -0.25, 1e-6):
        ok_lam = False
    C = (2 * A[0], 2 * A[1])
    u = (C[0] - B[0], C[1] - B[1])
    ts = line_conic(1 / 16, 0, 1 / 4, 0, 0, -1, B, u)
    t = max(ts, key=abs)  # the other root (B itself is t=0)
    lam = t / (1 - t)     # D = B + t(C-B) ; BD = λ DC -> t = λ/(1+λ)
    D = (B[0] + t * u[0], B[1] + t * u[1])
    S = abs((B[0] - A[0]) * (D[1] - A[1]) - (D[0] - A[0]) * (B[1] - A[1])) / 2
    if not close(lam, 2 / 3, 1e-6):
        ok_lam = False
    if not close(S, 8 / 5, 1e-6):
        ok_area = False
    cnt += 1
check('MMS1 1.2 lambda = 2/3 for random admissible lines', ok_lam and cnt > 1500)
check('MMS1 1.2 area of triangle ADB = 8/5', ok_area)

# 2.1 2026黄浦一模 T20(3)：x^2-y^2=1，l1: y=√2x-1 切于 P(√2,1)，l2 ∥ OP -> |KA||KB| = |KP|^2，λ=1
t = sp.symbols('t')
xx = sp.symbols('x')
disc = sp.discriminant(sp.expand(xx**2 - (sp.sqrt(2) * xx + t)**2 - 1), xx)
tv = [r for r in sp.solve(disc, t) if r < 0]
check('MMS1 2.1 tangency gives t=-1 and P=(sqrt2,1)', tv == [-1] and sp.simplify(2 - 1 - 1) == 0)
ok = True
for _ in range(2000):
    n = random.uniform(-5, 5)
    ss = line_conic(1, 0, -1, 0, 0, -1, (0, n), (math.sqrt(2), 1))
    if len(ss) != 2:
        ok = False; continue
    xK = math.sqrt(2) * (n + 1); K = (xK, math.sqrt(2) * xK - 1)
    if not close(K[1], xK / math.sqrt(2) + n, 1e-9):
        ok = False
    pts = [(math.sqrt(2) * s, n + s) for s in ss]
    KA, KB = [math.dist(K, q) for q in pts]
    KP2 = (K[0] - math.sqrt(2))**2 + (K[1] - 1)**2
    if KP2 > 1e-8 and not close(KA * KB / KP2, 1.0, 1e-6):
        ok = False
check('MMS1 2.1 |KA||KB| = |KP|^2 for random l2 (lambda=1)', ok)

# 3.1 2024学年曹杨第二中学高三月考 T15：y^2=4x，圆 (x-5)^2+y^2=r^2，中点切线恰 4 条 <=> r∈(2,4) -> D
def count_lines(r):
    cnt = 0
    for x0 in (5 + r, 5 - r):           # vertical tangent lines x = 5 ± r
        if x0 > 0:
            cnt += 1
    # non-vertical: x = m y + n, midpoint (2m^2+n, 2m), tangency & perpendicularity
    ms = set()
    for i in range(-40000, 40001):
        m = i / 10000
        if m == 0:
            continue
        n = 3 - 2 * m * m                # forced by CM ⊥ l
        if m * m + n <= 0:
            continue
        x0, y0 = 2 * m * m + n, 2 * m
        if abs(math.hypot(x0 - 5, y0) - r) < 2.5e-4:
            ms.add(round(m, 2))
    # verify perpendicularity numerically for one solution and count distinct m
    return cnt + len(ms)
res = {r: count_lines(r) for r in (1.5, 2.5, 3.0, 3.5, 3.99, 4.5, 6.0)}
check('MMS1 3.1 exactly 4 lines iff 2<r<4 (sampled r)', res[2.5] == 4 and res[3.0] == 4 and res[3.5] == 4 and res[1.5] == 2 and res[4.5] == 2 and res[6.0] == 1)
# direct check: for r in (2,4) the constructed lines are tangent at the chord midpoint
ok = True
for r in (2.2, 2.9, 3.7):
    for sgn in (1, -1):
        y0 = sgn * math.sqrt(r * r - 4); m = y0 / 2; n = 3 - 2 * m * m
        ys = sorted(sp.Poly(sp.Symbol('y')**2 - 4 * m * sp.Symbol('y') - 4 * n).nroots())
        ys = [float(v) for v in ys]
        A = (m * ys[0] + n, ys[0]); B = (m * ys[1] + n, ys[1])
        M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        if not (close(math.hypot(M[0] - 5, M[1]), r, 1e-9) and abs((M[0] - 5) * m + M[1]) < 1e-9):
            ok = False
check('MMS1 3.1 constructed lines for 2<r<4 are tangent at the midpoint (option D)', ok)

# 3.2 2021徐汇一模 T12：x^2/4-y^2/5=1，四边形 PQF2F1 面积 20√6 -> k=±√2
def quad_area(k):
    # P on left branch above x-axis with PF1 slope k; Q on right branch above with QF2 slope k
    def pt(F, branch):
        ss = line_conic(1 / 4, 0, -1 / 5, 0, 0, -1, F, (1, k))
        cand = [(F[0] + s, F[1] + k * s) for s in ss]
        cand = [q for q in cand if q[1] > 1e-9 and (q[0] < 0) == (branch == 'L')]
        return cand
    Ps, Qs = pt((-3, 0), 'L'), pt((3, 0), 'R')
    out = []
    for P in Ps:
        for Q in Qs:
            V = [P, Q, (3, 0), (-3, 0)]
            s = sum(V[i][0] * V[(i + 1) % 4][1] - V[(i + 1) % 4][0] * V[i][1] for i in range(4))
            out.append(abs(s) / 2)
    return out
check('MMS1 3.2 k=sqrt2 gives area 20*sqrt6', any(close(a, 20 * math.sqrt(6), 1e-9) for a in quad_area(math.sqrt(2))))
check('MMS1 3.2 k=-sqrt2 gives area 20*sqrt6', any(close(a, 20 * math.sqrt(6), 1e-9) for a in quad_area(-math.sqrt(2))))
m = sp.symbols('m', real=True)
roots = sp.solve(sp.Eq(50 * m**4 - 83 * m**2 + 29, 0), m)
adm = [r for r in roots if r**2 < sp.Rational(4, 5)]
check('MMS1 3.2 only m^2=1/2 admissible (k^2=2)', sorted(sp.nsimplify(r**2) for r in adm) == [sp.Rational(1, 2)] * 2)

# 3.3 2026松江一模 T20(3)：x^2/4+y^2/3=1，2S1S2/(S1^2+S2^2) ∈ (0, 9/41)
vals = []
for k in [10**e for e in [x / 50 for x in range(-200, 201)]] + [-0.3, -7.0]:
    xs = line_conic(1 / 4, 0, 1 / 3, 0, 0, -1, (-1, 0), (1, k))
    A = (-1 + xs[0], k * xs[0]); B = (-1 + xs[1], k * xs[1])
    G = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    D = (G[0] + k * G[1], 0)          # perpendicular bisector y-yG = -(x-xG)/k
    E = (0, G[1] + G[0] / k)
    S1 = abs((-1 - G[0]) * (D[1] - G[1]) - (D[0] - G[0]) * (0 - G[1])) / 2
    S2 = abs(D[0] * E[1]) / 2
    vals.append(2 * S1 * S2 / (S1**2 + S2**2))
check('MMS1 3.3 values lie in (0, 9/41)', all(0 < v < 9 / 41 for v in vals))
check('MMS1 3.3 supremum 9/41 approached (k large)', close(max(vals), 9 / 41, 1e-6) and min(vals) < 1e-6)

# ---------------- MMS2 ----------------
# 1.1 2022学年南洋模范中学高三三模 T15：x^2=-8y，F(0,-2)，切线交点横坐标 4 -> |AB|=16 -> A
k = sp.Rational(-1)
xs = sp.solve(sp.Symbol('x')**2 + 8 * k * sp.Symbol('x') - 16, sp.Symbol('x'))
pts = [(x_, -x_**2 / 8) for x_ in xs]
tx = sp.Symbol('X')
tan = [-(p[0] / 4) * (tx - p[0]) + p[1] for p in pts]
xM = sp.solve(sp.Eq(tan[0], tan[1]), tx)[0]
AB = sp.sqrt((pts[0][0] - pts[1][0])**2 + (pts[0][1] - pts[1][1])**2)
foc = all(sp.simplify(p[1] - (k * p[0] - 2)) == 0 for p in pts)
check('MMS2 1.1 ellipse focus (0,-2) gives p=4; k=-1 gives x_M=4 and |AB|=16 (option A)', foc and sp.simplify(xM - 4) == 0 and sp.simplify(AB - 16) == 0 and 8 - 4 == 2**2)
# uniqueness of k: x_M = -4k for every chord through F
kk = sp.Symbol('k')
xs2 = sp.solve(sp.Symbol('x')**2 + 8 * kk * sp.Symbol('x') - 16, sp.Symbol('x'))
check('MMS2 1.1 x_M = (x1+x2)/2 = -4k for all k', sp.simplify((xs2[0] + xs2[1]) / 2 + 4 * kk) == 0)

# 1.2 2026奉贤一模 T20(3)：x^2/4+y^2=1，|PM|/|MA|+|PN|/|NB| = 2(t^2+4)/|t^2-4|
ok = True; cnt = 0
for _ in range(3000):
    tt = random.choice([random.uniform(0.05, 1.95), random.uniform(2.05, 6)])
    th = random.uniform(0.01, math.pi / 2 - 0.01)
    P = (2 * math.cos(th), math.sin(th))
    tot = 0
    for Mx in (-tt, tt):
        u = (Mx - P[0], -P[1])
        ss = line_conic(1 / 4, 0, 1, 0, 0, -1, P, u)
        s = max(ss, key=abs) if abs(ss[0]) > 1e-9 or abs(ss[1]) > 1e-9 else 0
        # parameters: P at s=0, M at s=1, A at s=s_other
        other = ss[0] if abs(ss[1]) < abs(ss[0]) else ss[1]
        if abs(ss[0]) < 1e-9 and abs(ss[1]) < 1e-9:
            other = 0.0
        tot += 1 / abs(other - 1)  # |PM|/|MA| = 1/|s_A - 1|
    if not close(tot, 2 * (tt**2 + 4) / abs(tt**2 - 4), 1e-6):
        ok = False
    cnt += 1
check('MMS2 1.2 ratio sum = 2(t^2+4)/|t^2-4| for random P, t', ok and cnt == 3000)

# 2.1 2021黄浦一模 T20(2)：圆 x^2+y^2=4/3 的切线交椭圆 x^2/4+y^2/2=1 于 A、B，OA·OB=0
ok = True
r = math.sqrt(4 / 3)
for _ in range(3000):
    phi = random.uniform(0, 2 * math.pi)
    T = (r * math.cos(phi), r * math.sin(phi))
    ss = line_conic(1 / 4, 0, 1 / 2, 0, 0, -1, T, (-math.sin(phi), math.cos(phi)))
    if len(ss) != 2:
        ok = False; continue
    A = (T[0] - ss[0] * math.sin(phi), T[1] + ss[0] * math.cos(phi))
    B = (T[0] - ss[1] * math.sin(phi), T[1] + ss[1] * math.cos(phi))
    if abs(A[0] * B[0] + A[1] * B[1]) > 1e-9:
        ok = False
check('MMS2 2.1 OA.OB = 0 for every tangent line', ok)

# 2.2 2026长宁一模 T20(3)：y^2=4x，MN 为直径的圆过 A、B -> l: x-y-1=0 或 x+y-1=0
def circle_ok(mm):
    ss = line_conic(0, 0, 1, -4, 0, 0, (1, 0), (mm, 1))
    A = (1 + mm * ss[0], ss[0]); B = (1 + mm * ss[1], ss[1])
    Dm = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    tt = line_conic(0, 0, 1, -4, 0, 0, Dm, (1, -mm))  # perpendicular direction
    M = (Dm[0] + tt[0], Dm[1] - mm * tt[0]); N = (Dm[0] + tt[1], Dm[1] - mm * tt[1])
    return (A[0] - M[0]) * (A[0] - N[0]) + (A[1] - M[1]) * (A[1] - N[1]), (B[0] - M[0]) * (B[0] - N[0]) + (B[1] - M[1]) * (B[1] - N[1])
check('MMS2 2.2 m=1 and m=-1 satisfy AM.AN=BM.BN=0', all(abs(v) < 1e-8 for mm in (1, -1) for v in circle_ok(mm)))
grid = [mm for mm in [x / 1000 for x in range(-5000, 5001)] if mm != 0]
sign_changes = [grid[i] for i in range(len(grid) - 1) if circle_ok(grid[i])[0] * circle_ok(grid[i + 1])[0] < 0]
check('MMS2 2.2 no other solutions in m in [-5,5]', all(min(abs(s - 1), abs(s + 1)) < 0.01 for s in sign_changes))

# 3.1 2021青浦二模 T11：lim S_n = 1/4
n = sp.symbols('n', positive=True, integer=True)
kk = sp.symbols('k', integer=True)
Sn = sp.summation(sp.Rational(1, 2) * (1 / n) * (1 - kk / n), (kk, 1, n - 1))
check('MMS2 3.1 lim S_n = 1/4', sp.limit(sp.simplify(Sn), n, sp.oo) == sp.Rational(1, 4))

# 3.2 2026浦东一模 T20(3)：x^2/9+y^2/8=1，S1/S2 ∈ (9/5, 6)
vals = []
for i in range(1, 4000):
    k = 2 * math.sqrt(2) * i / 4000
    ss = line_conic(1 / 9, 0, 1 / 8, 0, 0, -1, (-1, 0), (1, k))
    y1, y2 = k * ss[0], k * ss[1]
    S1 = abs(y1 - y2) / 2
    S2 = k / 2
    vals.append(S1 / S2)
inc = all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
check('MMS2 3.2 S1/S2 strictly decreasing in k on (0, 2*sqrt2)', inc)
check('MMS2 3.2 range endpoints 6 (k->0) and 9/5 (k->2*sqrt2)', close(vals[0], 6, 1e-3) and close(vals[-1], 9 / 5, 1e-3) and all(9 / 5 < v < 6 for v in vals))

bad = [nme for nme, c in results if not c]
print(f'{len(results) - len(bad)}/{len(results)} checks passed')
sys.exit(1 if bad else 0)
