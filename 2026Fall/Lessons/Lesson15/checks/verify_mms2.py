#!/usr/bin/env python3
"""第十五课 MMS2：逐题独立验算（数值采样、暴力搜索与符号计算，均从题设出发）。

    python3 Lessons/Lesson15/checks/verify_mms2.py
"""
import math
import sys

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  ' + detail) if detail else ''))


def close(a, b, tol=1e-7):
    return abs(a - b) <= tol * max(1.0, abs(b))


def line_conic(A, C, D, E, F, p, d):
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


def dot(O, P, Q):
    return (P[0] - O[0]) * (Q[0] - O[0]) + (P[1] - O[1]) * (Q[1] - O[1])


def meet(P1, d1, P2, d2):
    M = np.array([[d1[0], -d2[0]], [d1[1], -d2[1]]])
    u, _ = np.linalg.solve(M, np.array([P2[0] - P1[0], P2[1] - P1[1]]))
    return (P1[0] + u * d1[0], P1[1] + u * d1[1])


# E01 2022长宁二模 T20(3)：四边形 MADB 面积的最大值为 5/2 时 a=2
def e01():
    def smax(a):
        best = 0
        for t in np.linspace(0.001, 2 * math.pi - 0.001, 20001):
            M = (a * math.cos(t), math.sin(t))
            if abs(M[0]) < 1e-9:
                continue
            A, B = (0.0, 1.0), (0.0, -1.0)
            dA = (-(M[1] - 1), M[0])          # 垂直于 MA
            dB = (-(M[1] + 1), M[0])
            D = meet(A, dA, B, dB)
            best = max(best, area(M, A, B) + area(D, A, B))
            if abs(D[0] + M[0] / a ** 2) > 1e-7 or abs(D[1] + M[1]) > 1e-7:
                return None
        return best
    v = smax(2.0)
    check('E01 a=2 时 D(-x0/a^2,-y0)，面积最大值 5/2', v is not None and abs(v - 2.5) < 1e-6, f'{v}')
    a = sp.symbols('a', positive=True)
    sol = sp.solve(sp.Eq(a + 1 / a, sp.Rational(5, 2)), a)
    check('E01 a>1 的解唯一为 2', [s for s in sol if s > 1] == [2])


# E02 2022虹口二模 T11：最大值 5+√2
def e02():
    best = 0
    for a in np.linspace(-60, 60, 120001):
        M = np.linalg.solve(np.array([[a, -1.0], [1.0, a]]), np.array([2 * a - 5, 3 * a + 4]))
        best = max(best, np.linalg.norm(M))      # 取 l3 ⊥ OM 时距离为 |OM|
    check('E02 距离的最大值 5+√2', abs(best - (5 + math.sqrt(2))) < 1e-6, f'{best:.8f}')


# E03 2022宝山二模 T10：a=√2
def e03():
    u = sp.symbols('u', positive=True)        # u=b^2，a^2=u+1
    expr = (1 - u) ** 2 + 4 * (1 + u) - (1 + u) ** 3
    sols = [s for s in sp.solve(expr, u) if s.is_real and s > 0]
    check('E03 b^2 的正解唯一为 1，a=√2', sols == [1])
    b = 1.0
    P = ((1 - b * b) / (1 + b * b), 2 * b / (1 + b * b))
    check('E03 对称点 (0,1) 在椭圆 x^2/2+y^2=1 上', close(P[0] ** 2 / 2 + P[1] ** 2, 1.0))


# E04 2021静安二模 T14(2)：x_G 的取值范围 (-1/2,0)
def e04():
    F = (-1.0, 0.0)
    vals = []
    for th in np.linspace(0.0005, math.pi - 0.0005, 20001):
        if abs(th - math.pi / 2) < 1e-3:
            continue
        A, B = line_conic(1 / 2, 1, 0, 0, -1, F, (math.cos(th), math.sin(th)))
        H = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        k = math.tan(th)
        xG = H[0] + k * H[1]
        vals.append(xG)
        if not close(xG, H[0] / 2):
            check('E04 x_G=x_H/2', False)
            return
    check('E04 x_G=x_H/2，范围 (-1/2,0)', -0.5 < min(vals) and max(vals) < 0 and min(vals) < -0.499 and max(vals) > -1e-3,
          f'{min(vals):.5f},{max(vals):.5f}')


# E05 2024黄浦二模 T20(2)：P(2,√3)
def e05():
    F1, F2 = (-1.0, 0.0), (1.0, 0.0)
    found = []
    for t in np.linspace(-4, 4, 800001):
        if abs(t) < 1e-9:
            continue
        P = (math.cosh(t), math.sinh(t))
        a1 = math.atan2(P[1] - F1[1], P[0] - F1[0]) % math.pi
        a2 = math.atan2(P[1] - F2[1], P[0] - F2[0]) % math.pi
        if abs(a2 - 2 * a1) < 2e-5:
            found.append(P)
    ok = len(found) > 0 and all(dist(P, (2, math.sqrt(3))) < 1e-3 for P in found)
    check('E05 唯一的点 P(2,√3)', ok, str(found[:1]))


# E06 原创：∠AQF=∠BQF；A' 、B、Q 共线
def e06():
    F, Q = (1.0, 0.0), (4.0, 0.0)
    ok = True
    for th in np.linspace(0.01, math.pi - 0.01, 500):
        A, B = line_conic(1 / 4, 1 / 3, 0, 0, -1, F, (math.cos(th), math.sin(th)))
        ang = lambda P: math.atan2(abs(P[1]), Q[0] - P[0])
        ok &= close(ang(A), ang(B), 1e-9)
        A2 = (A[0], -A[1])
        ok &= abs((B[0] - Q[0]) * (A2[1] - Q[1]) - (A2[0] - Q[0]) * (B[1] - Q[1])) < 1e-9
    check('E06 ∠AQF=∠BQF，A′、B、Q 三点共线', ok)
    # 唯一性：斜率和的分子为 6t(q-4)
    t, q = sp.symbols('t q', real=True)
    s, p = -6 * t / (3 * t ** 2 + 4), -9 / (3 * t ** 2 + 4)
    expr = sp.simplify((2 * t * p + (1 - q) * s) * (3 * t ** 2 + 4))
    check('E06 斜率和分子 = 6t(q-4)', sp.simplify(expr - 6 * t * (q - 4)) == 0, str(expr))


# E07 2022普陀二模 T8：6 个点
def e07():
    x, y = sp.symbols('x y', real=True)
    ell = x ** 2 / 8 + y ** 2 / 4 - 1
    pts = set()
    for xv in (2, -2):
        for s in sp.solve(ell.subs(x, xv), y):
            pts.add((xv, s))
    for s in sp.solve([ell, x ** 2 + y ** 2 - 4], [x, y], dict=True):
        pts.add((s[x], s[y]))
    check('E07 满足条件的点 P 有 6 个', len(pts) == 6, str(pts))


# E08 2021崇明二模 T12：过 P(-3,a) 作圆 x^2+y^2-2x=0 的两条切线，切点 M、N 满足所给条件，求 a（答案 4）
def e08():
    C, r = (1.0, 0.0), 1.0

    def tangents(P):
        # 切点：圆上点 T 满足 (T-C)·(T-P)=0；以角参数扫描求根
        d = dist(P, C)
        base = math.atan2(P[1] - C[1], P[0] - C[0])
        phi = math.acos(r / d)
        return [(C[0] + r * math.cos(base + s * phi), C[1] + r * math.sin(base + s * phi)) for s in (1, -1)]

    def g(a):
        (x1, y1), (x2, y2) = tangents((-3.0, a))
        return (x2 - x1) * (x2 + x1) + (y2 - y1) * (y2 + y1 - 2)

    ok = True
    for P in ((-3.0, 4.0), (-3.0, -1.0)):
        for T in tangents(P):
            ok &= close(dot(T, C, P), 0.0) and close(dist(T, C), r)
    roots = []
    grid = np.linspace(-30, 30, 60001)
    vals = [g(a) for a in grid]
    for i in range(len(grid) - 1):
        if vals[i] == 0 or (vals[i] < 0) != (vals[i + 1] < 0):
            roots.append(grid[i])
    ok &= len(roots) == 1 and abs(roots[0] - 4) < 2e-3 and close(g(4.0), 0.0, 1e-9)
    check('E08 a=4（唯一）', ok, str(roots))


# E09 2024宝山一模 T20(2)：轨迹 (x-2)^2+y^2=4，面积 4π
def e09():
    ok = True
    for t in np.linspace(0, 2 * math.pi, 200):
        M = (2 + 2 * math.cos(t), 2 * math.sin(t))
        ok &= close(dist(M, (-2, 0)), 2 * dist(M, (1, 0)))
    x, y = sp.symbols('x y', real=True)
    e = sp.expand((x + 2) ** 2 + y ** 2 - 4 * ((x - 1) ** 2 + y ** 2))
    ok &= sp.expand(e + 3 * ((x - 2) ** 2 + y ** 2 - 4)) == 0
    check('E09 轨迹为圆 (x-2)^2+y^2=4，面积 4π', ok)


# E10 2021闵行二模 T20(2)：AP: y=±(√3/6)(x+2)
def e10():
    A, B = (-2.0, 0.0), (2.0, 0.0)
    roots = []
    prev = None
    for k in np.linspace(-3, 3, 600001):
        if abs(k) < 1e-6:
            prev = None
            continue
        pts = line_conic(1 / 4, 1, 0, 0, -1, A, (1.0, k))
        P = max(pts, key=lambda p: p[0])
        C = (4.0, 6 * k)
        v = area(A, B, C) - 2 * area(A, B, P)
        if prev is not None and (prev[1] < 0) != (v < 0):
            roots.append((prev[0] + k) / 2)
        prev = (k, v)
    ok = len(roots) == 2 and all(abs(abs(r) - math.sqrt(3) / 6) < 1e-4 for r in roots)
    check('E10 k=±√3/6', ok, str(roots))


# E11 2025徐汇二模 T10：e=√5
def e11():
    a = 1.0
    c = math.sqrt(5)
    b = 2.0
    T = (-a * a / c, a * b / c)
    P = (2 * T[0] + c, 2 * T[1])
    ok = close(P[0] ** 2 - P[1] ** 2 / 4, 1.0) and P[0] > 0
    ok &= close(T[0] ** 2 + T[1] ** 2, a * a) and abs(dot(T, (0, 0), (-c, 0))) < 1e-12
    # 其他离心率不成立：P 在双曲线上 ⇔ c^2=5a^2
    cc = sp.symbols('c', positive=True)
    aa = 1
    bb2 = cc ** 2 - 1
    Px = (cc ** 2 - 2) / cc
    Py2 = 4 * bb2 / cc ** 2
    sols = sp.solve(sp.Eq(Px ** 2 - Py2 / bb2, 1), cc)
    ok &= [s for s in sols if s > 1] == [sp.sqrt(5)]
    check('E11 e=√5', ok, str(sols))


# E12 2025普陀一模 T20(2)：P(6,2)
def e12():
    sols = []
    for m in np.linspace(0.001, 1.7, 170000):
        pts = line_conic(1 / 3, -1, 0, 0, -1, (2.0, 0.0), (m, 1.0))
        if len(pts) != 2 or min(p[0] for p in pts) <= 0:
            continue
        sols.append((m, pts[0][0] + pts[1][0] - 6))
    roots = [round((m1 + m2) / 2, 4) for (m1, v1), (m2, v2) in zip(sols, sols[1:]) if (v1 < 0) != (v2 < 0)]
    ok = roots == [1.0]
    m = 1.0
    A, B = line_conic(1 / 3, -1, 0, 0, -1, (2.0, 0.0), (m, 1.0))
    P = (A[0] + B[0], A[1] + B[1])
    ok &= close(P[0], 6) and close(P[1], 2)
    # OA ∥ BP，OB ∥ AP
    ok &= abs(A[0] * (P[1] - B[1]) - A[1] * (P[0] - B[0])) < 1e-9
    check('E12 m=1，P(6,2)', ok, str(roots))


# E13 2021青浦二模 T20(2)(3)
def e13():
    Bv, Pv, Av = (3.0, 0.0), (0.0, -3.0), (-3.0, 0.0)
    ok = True
    for k in np.linspace(-6, 6, 2401):
        pts = line_conic(1 / 9, 1 / 5, 0, 0, -1, Pv, (1.0, k))
        if len(pts) != 2 or dist(*pts) < 1e-9 or abs(abs(k) - 2 / 3) < 1e-3 or abs(k - 1) < 1e-3 or abs(k - 3.5) < 1e-3:
            continue
        outside = dot(Bv, pts[0], pts[1]) > 0
        exp = k < -2 / 3 or 2 / 3 < k < 1 or k > 3.5
        ok &= outside == exp
    check('E13 (2) B 在圆外 ⇔ k<-2/3 或 2/3<k<1 或 k>7/2（含竖直线）', ok and 9 - 5 > 0)
    vals = []
    for k in np.linspace(0.6667, 400, 200000):
        pts = line_conic(1 / 9, 1 / 5, 0, 0, -1, Pv, (1.0, k))
        if len(pts) != 2:
            continue
        lm = 0
        for M in pts:
            yS = 3 * M[1] / (M[0] + 3)
            lm += (yS + 3) / 3
        vals.append(lm)
        ok &= close(lm, 2 - 10 / (9 * (k + 1)))
    check('E13 (3) λ+μ=2-10/(9(k+1))，范围 (4/3,2)', ok and min(vals) > 4 / 3 and max(vals) < 2)


# E14 2023虹口二模 T20（1）（3）
def e14():
    F = (1.0, 0.0)
    ok = True
    for t in np.linspace(0, 2 * math.pi, 100):
        X = (math.sqrt(2) * math.cos(t), math.sin(t))
        ok &= close(dist(X, F) / abs(X[0] - 2), math.sqrt(2) / 2)
    check('E14 (1) 曲线 x^2/2+y^2=1', ok)
    ok = True
    A = (-math.sqrt(2), 0.0)
    for th in np.linspace(0.05, math.pi - 0.05, 200):
        P, Q = line_conic(1 / 2, 1, 0, 0, -1, F, (math.cos(th), math.sin(th)))
        yM = (2 - A[0]) * P[1] / (P[0] - A[0])
        yN = (2 - A[0]) * Q[1] / (Q[0] - A[0])
        ok &= close(1 + yM * yN, 0.0)
    check('E14 (2) FM·FN=0', ok)


for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14):
    f()

bad = [n for n, ok in RESULTS if not ok]
print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} passed')
sys.exit(1 if bad else 0)
