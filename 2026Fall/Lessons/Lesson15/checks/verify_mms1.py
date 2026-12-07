#!/usr/bin/env python3
"""第十五课 MMS1：逐题独立验算（数值采样、暴力搜索与符号计算，均从题设出发）。

    python3 Lessons/Lesson15/checks/verify_mms1.py
"""
import math
import random
import sys

import numpy as np
import sympy as sp

RESULTS = []
random.seed(15)


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  ' + detail) if detail else ''))


def close(a, b, tol=1e-7):
    return abs(a - b) <= tol * max(1.0, abs(b))


def line_conic(A, C, D, E, F, p, d):
    """Points of A x^2 + C y^2 + D x + E y + F = 0 on the line p + s d."""
    px, py = p
    dx, dy = d
    a = A * dx * dx + C * dy * dy
    b = 2 * A * px * dx + 2 * C * py * dy + D * dx + E * dy
    c = A * px * px + C * py * py + D * px + E * py + F
    if abs(a) < 1e-14:
        return [] if abs(b) < 1e-14 else [(px - c / b * dx, py - c / b * dy)]
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    r = math.sqrt(disc)
    return [(px + s * dx, py + s * dy) for s in ((-b - r) / (2 * a), (-b + r) / (2 * a))]


def dist(P, Q):
    return math.hypot(P[0] - Q[0], P[1] - Q[1])


def area(P, Q, R):
    return abs((Q[0] - P[0]) * (R[1] - P[1]) - (R[0] - P[0]) * (Q[1] - P[1])) / 2


def poly_area(pts):
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


# E01 2025浦东二模 T20(3)：以 A 为直角顶点的等腰直角三角形 APQ，C2 的长轴长范围
def e01():
    s3 = math.sqrt(3)
    A = (s3, 0.0)
    vals = []
    for th in np.linspace(0, 2 * math.pi, 200001)[1:-1]:
        P = (s3 * math.cos(th), math.sin(th))
        v = (P[0] - A[0], P[1] - A[1])
        for Q in ((A[0] - v[1], A[1] + v[0]), (A[0] + v[1], A[1] - v[0])):
            vals.append(3 * Q[0] ** 2 + Q[1] ** 2)   # C2: 3x^2+y^2=a2^2
    lo, hi = math.sqrt(min(vals)), math.sqrt(max(vals))
    check('E01 a2 的范围 [√3,3√3]，长轴长 [2√3,6√3]',
          close(lo, s3, 1e-6) and close(hi, 3 * s3, 1e-6), f'{2*lo:.6f},{2*hi:.6f}')
    # 解法二：伸缩 x'=√3x 后 Q' 在以 (3,√3) 为圆心、√3 为半径的圆上
    ok = True
    for th in np.linspace(0.1, 6.2, 50):
        P = (s3 * math.cos(th), math.sin(th))
        v = (P[0] - A[0], P[1] - A[1])
        Q = (A[0] + v[1], A[1] - v[0])
        ok &= close(dist((s3 * Q[0], Q[1]), (3, s3)), s3)
    check('E01 伸缩后 Q 的轨迹为圆 (x-3)^2+(y-√3)^2=3', ok)


# E02 2021嘉定一模 T20(3)：四边形 ABDC 面积为定值 6
def e02():
    A, B = (-3.0, 0.0), (0.0, -2.0)
    ok = True
    for th in np.linspace(0.01, math.pi / 2 - 0.01, 200):
        P = (3 * math.cos(th), 2 * math.sin(th))
        C = (0.0, 3 * P[1] / (P[0] + 3))           # PA 与 y 轴
        D = (2 * P[0] / (P[1] + 2), 0.0)           # PB 与 x 轴
        S = poly_area([A, B, D, C])
        ok &= close(S, 6.0)
        k = P[1] / (P[0] + 3)                      # 设斜率的表达式
        ok &= close(C[1], 3 * k) and close(D[0], 3 * (2 - 3 * k) / (3 * k + 2))
    check('E02 四边形 ABDC 面积恒为 6（三种参数表达一致）', ok)


# E03 2024宝山二模 T20(3)：S1^2-S2^2 的最小值 -1/2，P(√2,√2)
def e03():
    best = (1e9, None)
    for x0 in np.linspace(1.0001, 30, 300000):
        y0 = math.sqrt(2 * (x0 * x0 - 1))
        P = (x0, y0)
        k = y0 / (x0 + 1)
        pts = line_conic(1, 0.5, 0, 0, -1, (-1, 0), (1, k))     # 椭圆 x^2+y^2/2=1
        Q = max(pts, key=lambda q: abs(q[0] + 1))
        S1 = area(P, (0, 0), (-1, 0))
        S2 = area(Q, (-1, 0), (1, 0))
        f = S1 ** 2 - S2 ** 2
        if f < best[0]:
            best = (f, P)
    f, P = best
    check('E03 最小值 -1/2，P(√2,√2)', abs(f + 0.5) < 1e-6 and dist(P, (2 ** .5, 2 ** .5)) < 1e-3,
          f'{f:.8f} {P}')
    s = sp.symbols('s', positive=True)
    g = 4 / s - 16 / (s + 8)
    check('E03 g(s)+1/2=(s-8)^2/(2s(s+8))', sp.simplify(g + sp.Rational(1, 2) - (s - 8) ** 2 / (2 * s * (s + 8))) == 0)


# E04 2021宝山二模 T20(3)：|DH|/|MN|=(√2/4)|sinθ|<√2/4，|DF|=(e/2)|MN|
def e04():
    F = (2.0, 0.0)
    e = math.sqrt(2) / 2
    mx = 0
    ok = True
    for th in np.linspace(0.001, math.pi - 0.001, 4001):
        if abs(th - math.pi / 2) < 1e-3:
            continue
        M, N = line_conic(1 / 8, 1 / 4, 0, 0, -1, F, (math.cos(th), math.sin(th)))
        H = ((M[0] + N[0]) / 2, (M[1] + N[1]) / 2)
        k = math.tan(th)
        xD = H[0] + k * H[1]                     # 垂直平分线与 x 轴的交点
        D = (xD, 0.0)
        r = dist(D, H) / dist(M, N)
        mx = max(mx, r)
        ok &= close(dist(D, F), e / 2 * dist(M, N)) and close(r, math.sqrt(2) / 4 * abs(math.sin(th)))
        ok &= close(xD, e * e * H[0])
    check('E04 |DF|=(e/2)|MN|，x_D=e^2 x_H，|DH|/|MN|=(√2/4)|sinθ|', ok)
    check('E04 比值的上确界 √2/4 取不到，不存在 λ>√2/4', mx < math.sqrt(2) / 4, f'max={mx:.6f}')


# E05 2025黄浦一模 T20(3)：a 的取值范围 (1,3√5/5)
def e05():
    def feasible(a):
        b2 = 9 - a * a
        for th in np.linspace(1e-4, math.pi - 1e-4, 6000):
            d = (math.cos(th), math.sin(th))
            pts = line_conic(1 / a ** 2, -1 / b2, 0, 0, -1, (-3.0, 0.0), d)
            if len(pts) != 2:
                continue
            right = [p for p in pts if p[0] > 0]
            left = [p for p in pts if p[0] < 0]
            if len(right) != 1 or len(left) != 1:
                continue
            A, B = right[0], left[0]
            if A[1] <= 0:
                continue
            if abs(dist(A, B) - dist(A, (3.0, 0.0))) < 2e-3:
                return True
        return False
    lo, hi = 1.0, 3 / math.sqrt(5)
    tests = [(0.9, False), (1.05, True), (1.2, True), (1.3, True), (hi - 0.02, True), (hi + 0.03, False), (1.6, False)]
    ok = all(feasible(a) == t for a, t in tests)
    check('E05 存在直线当且仅当 1<a<3√5/5（抽样）', ok)


# E06 2025徐汇一模 T20(2)(3)：∠AQF=∠BQF；劣弧圆心角 π/3
def e06():
    F, Q = (2.0, 0.0), (1.5, 0.0)
    ok1 = ok2 = True
    for th in np.linspace(0.05, math.pi - 0.05, 300):
        if abs(math.tan(th)) <= 1 / math.sqrt(3) + 1e-3 or abs(th - math.pi / 2) < 1e-3:
            continue
        A, B = line_conic(1 / 3, -1, 0, 0, -1, F, (math.cos(th), math.sin(th)))
        if A[0] < 0 or B[0] < 0:
            ok1 = False
            continue
        ang = lambda P: math.atan2(abs(P[1]), P[0] - Q[0])
        ok1 &= close(ang(A), ang(B), 1e-9) and A[1] * B[1] < 0
        G = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        R = dist(A, B) / 2
        d = G[0] - 1.5
        ok2 &= close(2 * math.acos(d / R), math.pi / 3, 1e-9)
    check('E06 x 轴平分 ∠AQB', ok1)
    check('E06 劣弧所对圆心角恒为 π/3', ok2)


# E07 2023松江一模 T10：|ON|=a；|ON|=|F1F2|/6 时渐近线 y=±2√2x
def e07():
    ok = True
    for a, b in ((1.0, 2 * math.sqrt(2)), (2.0, 0.7), (1.3, 3.1)):
        c = math.hypot(a, b)
        F1, F2 = (-c, 0.0), (c, 0.0)
        for t in np.linspace(-2.5, 2.5, 41):
            if abs(t) < 1e-9:
                continue
            for sgn in (1, -1):
                M = (sgn * a * math.cosh(t), b * math.sinh(t))
                u1 = np.array(F1) - M
                u2 = np.array(F2) - M
                w = u1 / np.linalg.norm(u1) + u2 / np.linalg.norm(u2)   # 内角平分线方向
                w = w / np.linalg.norm(w)
                N = np.array(M) + np.dot(np.array(F1) - M, w) * w           # F1 到平分线的垂足
                ok &= close(np.linalg.norm(N), a)
    check('E07 |ON|=a 对任意 M 成立', ok)
    a = 1.0
    c = 6 * a / 2
    check('E07 c=3a，b/a=2√2', close(math.sqrt(c * c - a * a) / a, 2 * math.sqrt(2)))


# E08 2025长宁二模 T20(3)：斜率范围 (-∞,-√3)∪(-3√7/7,0)∪(√3,+∞)
def e08():
    F1, F2 = (-4.0, 0.0), (4.0, 0.0)

    def good(k):
        pts = line_conic(1 / 4, -1 / 12, 0, 0, -1, F2, (1.0, k))
        if len(pts) != 2:
            return False
        for P in pts:
            if P[0] > 0 and P[1] > 0:
                Q = pts[0] if P is pts[1] else pts[1]
                v1 = (P[0] - F1[0], P[1] - F1[1])
                v2 = (Q[0] - F1[0], Q[1] - F1[1])
                if v1[0] * v2[0] + v1[1] * v2[1] > 0:
                    return True
        return False

    def expect(k):
        r = 3 * math.sqrt(7) / 7
        return k < -math.sqrt(3) or (-r < k < 0) or k > math.sqrt(3)
    ks = [k for k in np.linspace(-6, 6, 12001) if min(abs(k), abs(abs(k) - math.sqrt(3)), abs(abs(k) - 3 * math.sqrt(7) / 7)) > 1e-3]
    ok = all(good(k) == expect(k) for k in ks)
    check('E08 斜率范围与抽样一致', ok)


# E09 原创：四点共圆当且仅当 k1+k2=0；圆心轨迹 4x-3y-1=0（0<x<1/4）
def e09():
    T = (1.0, 1.0)

    def pts(k):
        return line_conic(1 / 4, 1 / 3, 0, 0, -1, T, (1.0, k))

    def concyclic(P):
        M = np.array([[x * x + y * y, x, y, 1] for x, y in P])
        return abs(np.linalg.det(M))
    ok = True
    for k in (0.3, 1.0, 2.5, -0.7):
        P = pts(k) + pts(-k)
        ok &= concyclic(P) < 1e-9
        # 圆心
        A = np.array([[2 * (P[i][0] - P[0][0]), 2 * (P[i][1] - P[0][1])] for i in (1, 2)])
        rhs = np.array([P[i][0] ** 2 + P[i][1] ** 2 - P[0][0] ** 2 - P[0][1] ** 2 for i in (1, 2)])
        cx, cy = np.linalg.solve(A, rhs)
        ok &= close(cx, k * k / (3 + 4 * k * k)) and close(cy, -1 / (3 + 4 * k * k))
        ok &= close(4 * cx - 3 * cy, 1.0) and 0 < cx < 0.25
        # 相交弦：|TA||TB| = 5/(3+sin^2α)
        s2 = k * k / (1 + k * k)
        ok &= close(dist(T, P[0]) * dist(T, P[1]), 5 / (3 + s2))
    for k1, k2 in ((0.3, 0.5), (1.0, -2.0), (2.0, 0.1)):
        ok &= concyclic(pts(k1) + pts(k2)) > 1e-4
    check('E09 k1+k2=0 时四点共圆、圆心在 4x-3y-1=0 上；否则不共圆', ok)


# E10 2013江苏 T17 改编：a∈[-12/5,0]；|PA|+2|PB| 的最小值 6√2
def e10():
    th = np.linspace(0, 2 * math.pi, 20001)

    def exists(a):
        M = np.array([a, 2 * a + 4.0])[:, None] + np.vstack([np.cos(th), np.sin(th)])
        f = M[0] ** 2 + (M[1] + 3) ** 2 - 4 * (M[0] ** 2 + M[1] ** 2)
        return f.min() <= 1e-9 <= f.max() + 2e-9
    aa = np.linspace(-4, 2, 6001)
    good = [a for a in aa if exists(a)]
    ok = abs(min(good) + 12 / 5) < 2e-3 and abs(max(good)) < 2e-3
    ok &= all(exists(a) for a in np.linspace(-2.39, -0.01, 50)) and not exists(-2.42) and not exists(0.02)
    check('E10 (1) a 的取值范围 [-12/5,0]', ok, f'{min(good):.4f},{max(good):.4f}')
    x, y = sp.symbols('x y', real=True)
    ok = sp.expand(x ** 2 + (y + 3) ** 2 - 4 * (x ** 2 + y ** 2) + 3 * (x ** 2 + (y - 1) ** 2 - 4)) == 0
    P = np.vstack([2 * np.cos(th), 1 + 2 * np.sin(th)])
    v = np.hypot(P[0], P[1] + 3) + 2 * np.hypot(P[0] - 3, P[1] - 3)
    i = v.argmin()
    s0 = (1 + math.sqrt(7)) / 2
    ok &= abs(v.min() - 6 * math.sqrt(2)) < 1e-6 and abs(P[0, i] - s0) < 1e-3 and abs(P[1, i] - s0) < 1e-3
    check('E10 (2) 轨迹 x^2+(y-1)^2=4，|PA|+2|PB| 的最小值 6√2', ok, f'{v.min():.8f}')


# E11 2025杨浦一模 T20(2)(3)：M、H、N 共线；2|HM|=|HN|=2 时面积为 9
def e11():
    ok = True
    for _ in range(200):
        s = random.uniform(-1.9, 1.9)
        if abs(s) < 0.05:
            continue
        a = random.uniform(max(s / 2, 0) + 0.05, s + 2.5)          # A 的纵坐标，b=s-a
        b = s - a
        d = random.uniform(max(s / 2, 0) + 0.05, s + 4)
        c = s - d
        if not (a > 0 and d > 0 and b < 0 and c < 0) or abs(a - d) < 1e-3:
            continue
        A, B, C, D = (a * a, a), (b * b, b), (c * c, c), (d * d, d)
        # H = AC ∩ BD
        M1 = np.array([[C[0] - A[0], -(D[0] - B[0])], [C[1] - A[1], -(D[1] - B[1])]])
        u, _ = np.linalg.solve(M1, np.array([B[0] - A[0], B[1] - A[1]]))
        H = (A[0] + u * (C[0] - A[0]), A[1] + u * (C[1] - A[1]))
        ok &= close(H[1], s / 2)
    check('E11 H 与 M、N 同在直线 y=s/2 上', ok)
    ok = True
    for s in (-1.5, -0.5, 0.7, 1.0, 1.9):
        a, b = (s + 2) / 2, (s - 2) / 2
        d, c = (s + 4) / 2, (s - 4) / 2
        A, B, C, D = (a * a, a), (b * b, b), (c * c, c), (d * d, d)
        M = ((A[0] + B[0]) / 2, s / 2)
        N = ((C[0] + D[0]) / 2, s / 2)
        M1 = np.array([[C[0] - A[0], -(D[0] - B[0])], [C[1] - A[1], -(D[1] - B[1])]])
        u, _ = np.linalg.solve(M1, np.array([B[0] - A[0], B[1] - A[1]]))
        H = (A[0] + u * (C[0] - A[0]), A[1] + u * (C[1] - A[1]))
        ok &= close(2 * dist(H, M), 2.0) and close(dist(H, N), 2.0)
        ok &= close(poly_area([A, B, C, D]), 9.0)
        ok &= a > 0 and d > 0 and b < 0 and c < 0
    check('E11 满足 2|HM|=|HN|=2 的构型面积均为 9', ok)


# E12 2024青浦二模 T20(2)(3)：PF2 的斜率 4/3；l: y=±√(5/13)(x-3)
def e12():
    F1, F2 = (-3.0, 0.0), (3.0, 0.0)
    P = (18.0, 20.0)
    ok = close(P[0] ** 2 / 4 - P[1] ** 2 / 5, 1.0)
    per = dist(P, F1) + dist(P, F2) + 6
    ok &= close(2 * area(P, F1, F2) / per, 2.0)
    ok &= close(P[1] / (P[0] - 3), 4 / 3)
    # 唯一性：第一象限右支上内切圆半径为 2 的点
    xs = np.linspace(2.0001, 200, 2000001)
    ys = np.sqrt(5 * (xs ** 2 / 4 - 1))
    r = 3 * ys / (3 * xs / 2 + 3)       # 2S/周长，周长=3x+6（焦半径）
    idx = np.where(np.diff(np.sign(r - 2)))[0]
    ok &= len(idx) == 1 and abs(xs[idx[0]] - 18) < 1e-3
    check('E12 (2) 内切圆半径为 2 时 P(18,20)，PF2 的斜率 4/3', ok)
    good = []
    for k in np.linspace(-1.2, 1.2, 240001):
        if abs(k) < 1e-6:
            continue
        pts = line_conic(1 / 4, -1 / 5, 0, 0, -1, F2, (1.0, k))
        if len(pts) != 2 or (pts[0][0] > 0) == (pts[1][0] > 0):
            continue
        A = [p for p in pts if p[0] < 0][0]
        B = [p for p in pts if p[0] > 0][0]
        good.append((k, dist(F1, A) - dist(F1, B)))
    roots = [round((k1 + k2) / 2, 4) for (k1, v1), (k2, v2) in zip(good, good[1:]) if (v1 < 0) != (v2 < 0) and k2 - k1 < 1e-3]
    check('E12 (3) |F1A|=|F1B| 当且仅当 k^2=5/13', len(roots) == 2 and all(abs(r * r - 5 / 13) < 1e-4 for r in roots), str(roots))


for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12):
    f()

bad = [n for n, ok in RESULTS if not ok]
print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} passed')
sys.exit(1 if bad else 0)
