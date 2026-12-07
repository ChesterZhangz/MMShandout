#!/usr/bin/env python3
"""第十三课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发（直线与曲线求交、稠密采样、精确计算），再与讲义答案比较；
不复用讲义解答中的韦达定理推导。运行：python3 Lessons/Lesson13/checks/verify_mms2.py
"""
import math
import random
import sys

import numpy as np
import sympy as sp

random.seed(1313)
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def quad_roots(a, b, c):
    d = b * b - 4 * a * c
    if d < 0:
        return []
    s = math.sqrt(d)
    return [(-b - s) / (2 * a), (-b + s) / (2 * a)]


def line_conic(P, d, A, B, C, D, E, F):
    """点 P+s*d 与二次曲线 Ax^2+Bxy+Cy^2+Dx+Ey+F=0 的交点参数 s。"""
    px, py = P
    dx, dy = d
    a = A * dx * dx + B * dx * dy + C * dy * dy
    b = 2 * A * px * dx + B * (px * dy + py * dx) + 2 * C * py * dy + D * dx + E * dy
    c = A * px * px + B * px * py + C * py * py + D * px + E * py + F
    if abs(a) < 1e-14:
        return [] if abs(b) < 1e-14 else [-c / b]
    return quad_roots(a, b, c)


def pt(P, d, s):
    return (P[0] + s * d[0], P[1] + s * d[1])


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def area(a, b, c):
    return abs(cross(a, b, c)) / 2


ELL43 = (1 / 4, 0, 1 / 3, 0, 0, -1)


# ---------------------------------------------------------------- E01
def e01():
    F = (1.0, 0.0)
    lams = []
    for th in np.linspace(0, math.pi, 200001):
        d = (math.cos(th), math.sin(th))
        ss = line_conic(F, d, *ELL43)
        for sa, sb in ((ss[0], ss[1]), (ss[1], ss[0])):
            # AF=λFB：F-A=λ(B-F)，即 -sa=λ sb
            lams.append(-sa / sb)
    lo, hi = min(lams), max(lams)
    check('E01 λ∈[1/3,3]', abs(lo - 1 / 3) < 1e-9 and abs(hi - 3) < 1e-9, f'lo={lo:.10f}, hi={hi:.10f}')


# ---------------------------------------------------------------- E02
def e02():
    ell = (1 / 12, 0, 1 / 4, 0, 0, -1)
    ok2 = True
    cnt = 0
    for _ in range(3000):
        s = random.uniform(0.2, 3.4)
        k = random.choice([-1, 1]) * random.uniform(0.05, 5)
        Q = (s, 0.0)
        P = (0.0, -k * s)
        ss = line_conic(Q, (1.0, k), *ell)
        if len(ss) != 2:
            continue
        lam = []
        for v in ss:
            M = pt(Q, (1.0, k), v)
            # PM=λ MQ，比较纵坐标：M_y-P_y=λ(0-M_y)
            lam.append((M[1] - P[1]) / (-M[1]))
        tot = sum(lam)
        cnt += 1
        if (abs(tot + 3) < 1e-9) != (abs(s - 2) < 1e-9):
            ok2 = False
    # s=2 时恒有 λ1+λ2=-3
    ok1 = True
    for _ in range(500):
        k = random.choice([-1, 1]) * random.uniform(0.05, 5)
        Q = (2.0, 0.0)
        P = (0.0, -2 * k)
        ss = line_conic(Q, (1.0, k), *ell)
        tot = sum((pt(Q, (1.0, k), v)[1] - P[1]) / (-pt(Q, (1.0, k), v)[1]) for v in ss)
        if abs(tot + 3) > 1e-9:
            ok1 = False
    check('E02 λ1+λ2=-3 ⇔ 直线过 (2,0)', ok1 and ok2, f'{cnt} random lines')


# ---------------------------------------------------------------- E03
def e03():
    P = (0.0, 1.0)
    ok = True
    for xq in list(np.linspace(-30, 30, 6001)):
        Q = (xq, 3.0)
        d = (Q[0] - P[0], Q[1] - P[1])
        ss = line_conic(P, d, *ELL43)
        # B 在 P、Q 之间：参数在 (0,1)
        sB = [v for v in ss if 0 < v < 1]
        sA = [v for v in ss if v < 0]
        if len(sB) != 1 or len(sA) != 1:
            ok = False
            continue
        A, B = pt(P, d, sA[0]), pt(P, d, sB[0])
        lam = (P[1] - A[1]) / (B[1] - P[1])
        mu = (B[1] - A[1]) / (Q[1] - B[1])
        if abs(lam - mu - 1) > 1e-9:
            ok = False
    check('E03 λ-μ=1', ok)


# ---------------------------------------------------------------- E04
def e04():
    hyp = (-1 / 3, 0, 1, 0, 0, -1)
    F = (0.0, 2.0)
    ok = True
    cnt = 0
    for _ in range(3000):
        k = random.uniform(-6, 6)
        if abs(k) < 0.05 or abs(3 * k * k - 1) < 1e-3:
            continue
        ss = line_conic(F, (1.0, k), *hyp)
        if len(ss) != 2:
            continue
        for a, b in ((ss[0], ss[1]), (ss[1], ss[0])):
            Mp, N = pt(F, (1.0, k), a), pt(F, (1.0, k), b)
            M = (-Mp[0], Mp[1])
            if abs(M[0] - N[0]) < 1e-9:
                continue
            q = M[1] + (N[1] - M[1]) * (0 - M[0]) / (N[0] - M[0])
            cnt += 1
            if abs(q - 0.5) > 1e-8:
                ok = False
    check('E04 q=1/2', ok, f'{cnt} cases')


# ---------------------------------------------------------------- E05
def e05():
    ok = True
    for _ in range(3000):
        k = random.choice([-1, 1]) * random.uniform(0.05, 5)
        t = random.choice([-1, 1]) * random.uniform(0.05, 6)
        ss = line_conic((0.0, t), (1.0, k), 1 / 8, 0, 1 / 4, 0, 0, -1)
        if len(ss) != 2:
            continue
        M, N = pt((0.0, t), (1.0, k), ss[0]), pt((0.0, t), (1.0, k), ss[1])
        Mp = (M[0], -M[1])
        xP = -t / k
        xQ = Mp[0] + (N[0] - Mp[0]) * (0 - Mp[1]) / (N[1] - Mp[1])
        if abs(abs(xP * xQ) - 8) > 1e-7:
            ok = False
    check('E05 |OP|·|OQ|=8', ok)


# ---------------------------------------------------------------- E06
def e06():
    k, m = sp.symbols('k m')
    x = sp.symbols('x')
    poly = sp.Poly(sp.expand(3 * x**2 + 4 * (k * x + m)**2 - 12), x)
    a, b, c = poly.all_coeffs()
    s, p = -b / a, c / a
    # AM·AN=(x1-2)(x2-2)+(kx1+m)(kx2+m)，用两根之和、积（对称多项式）独立展开
    expr = sp.together(p - 2 * s + 4 + k**2 * p + k * m * s + m**2)
    num = sp.factor(sp.numer(expr))
    ok_fac = sp.simplify(sp.numer(expr) / ((7 * m + 2 * k) * (m + 2 * k))).is_number
    # 数值检验：过 (2/7,0) 的直线满足条件
    ok = True
    for _ in range(2000):
        kv = random.choice([-1, 1]) * random.uniform(0.05, 8)
        K = (2 / 7, 0.0)
        ss = line_conic(K, (1.0, kv), *ELL43)
        M, N = pt(K, (1.0, kv), ss[0]), pt(K, (1.0, kv), ss[1])
        dot = (M[0] - 2) * (N[0] - 2) + M[1] * N[1]
        if abs(dot) > 1e-9:
            ok = False
    check('E06 垂直条件因式含 7m+2k；过 (2/7,0) 的直线都满足', ok and ok_fac, str(num))


# ---------------------------------------------------------------- E07
def e07():
    def dots(p):
        out = []
        for th in np.linspace(0.01, math.pi - 0.01, 2000):
            d = (math.cos(th), math.sin(th))
            ss = line_conic((1.0, 0.0), d, 1 / 2, 0, -1, 0, 0, -1)
            if len(ss) != 2:
                continue
            M, N = pt((1.0, 0.0), d, ss[0]), pt((1.0, 0.0), d, ss[1])
            out.append((M[0] - p) * (N[0] - p) + M[1] * N[1])
        return out
    v = dots(7 / 4)
    v.append((math.sqrt(2) - 7 / 4) * (-math.sqrt(2) - 7 / 4))
    ok = max(abs(x - 17 / 16) for x in v) < 1e-9
    w = dots(1.5)
    check('E07 P(7/4,0) 时数量积恒为 17/16，P(3/2,0) 时不是定值', ok and max(w) - min(w) > 0.1)


# ---------------------------------------------------------------- E08
def e08():
    A = (1.0, 1.5)
    F = (1.0, 0.0)

    def gap(x0):
        g = []
        for k in np.linspace(-10, 10, 4001):
            ss = line_conic(F, (1.0, k), *ELL43)
            M, N = pt(F, (1.0, k), ss[0]), pt(F, (1.0, k), ss[1])
            C = (x0, k * (x0 - 1))
            kAM = (M[1] - A[1]) / (M[0] - A[0])
            kAN = (N[1] - A[1]) / (N[0] - A[0])
            kAC = (C[1] - A[1]) / (C[0] - A[0])
            g.append(kAM + kAN - 2 * kAC)
        return max(abs(v) for v in g)
    check('E08 x0=4 时恒成等差数列，x0=3 时不成立', gap(4.0) < 1e-8 and gap(3.0) > 0.1)


# ---------------------------------------------------------------- E09
def e09():
    a = sp.symbols('a', positive=True)
    # 7x^2-32x+64-12a^2=0 的两根之差的平方（由求根公式）；S=(1/2)·√2|x1-x2|·2√2=2|x1-x2|
    disc = 32**2 - 4 * 7 * (64 - 12 * a**2)
    diff2 = disc / 49
    sol = [v for v in sp.solve(sp.Eq(4 * diff2, sp.Rational(48, 7)**2), a) if disc.subs(a, v) > 0]
    check('E09 a=2', sol == [2], str(sol))


# ---------------------------------------------------------------- E10
def e10():
    F = (1.0, 0.0)
    best = (0, None)
    for th in np.linspace(0.001, math.pi - 0.001, 200001):
        d = (math.cos(th), math.sin(th))
        ss = line_conic(F, d, *ELL43)
        A, B = pt(F, d, ss[0]), pt(F, d, ss[1])
        S = area((0, 0), A, B)
        if S > best[0]:
            best = (S, th)
    check('E10 面积最大值 3/2（l⊥x 轴）', abs(best[0] - 1.5) < 1e-9 and abs(best[1] - math.pi / 2) < 1e-3, f'max={best[0]:.10f}')


# ---------------------------------------------------------------- E11
def e11():
    P, Q = (-2.0, 1.0), (2.0, -1.0)
    vals = []
    for mv in np.linspace(-4.9999, 4.9999, 100001):
        r = quad_roots(9, 8 * mv, 2 * mv * mv - 6)
        A, B = (r[0], 2 * r[0] + mv), (r[1], 2 * r[1] + mv)
        vals.append(area(P, A, Q) + area(P, B, Q))
    lo, hi = min(vals), max(vals)
    check('E11 面积∈(20/9,10√6/3]', lo > 20 / 9 and lo - 20 / 9 < 1e-3 and abs(hi - 10 * math.sqrt(6) / 3) < 1e-9,
          f'lo={lo:.6f}, hi={hi:.8f}')


# ---------------------------------------------------------------- E12
def e12():
    A = [-0.25]
    for i in range(1, 30):
        A.append(A[-1] + 2 * i - 1)
    ok1 = all(abs(A[n - 1] - ((n - 1)**2 - 0.25)) < 1e-12 for n in range(1, 30))
    ok2 = True
    for n in range(1, 29):
        mx = (A[n - 1] + A[n]) / 2
        h = math.sqrt(3) / 2 * (A[n] - A[n - 1])
        for y in (h, -h):
            if abs(y * y - 3 * mx) > 1e-9 * max(1, mx):
                ok2 = False
    check('E12(1) x_n=(n-1)^2-1/4', ok1)
    check('E12(2) B_n 在 y^2=3x 上', ok2)
    F = (0.75, 0.0)
    best = float('inf')
    for th in np.linspace(0.001, math.pi / 2 - 0.001, 100001):
        d1 = (math.cos(th), math.sin(th))
        d2 = (-math.sin(th), math.cos(th))
        s1 = line_conic(F, d1, 0, 0, 1, -3, 0, 0)
        s2 = line_conic(F, d2, 0, 0, 1, -3, 0, 0)
        S = abs(s1[0] - s1[1]) * abs(s2[0] - s2[1]) / 2
        best = min(best, S)
    check('E12(3) 面积最小值 18', abs(best - 18) < 1e-6, f'min={best:.8f}')


# ---------------------------------------------------------------- E13
def e13():
    A, F = (2.0, 0.0), (1.0, 0.0)
    par = (0, 0, 1, -4, 0, 0)
    P = [(4.0, 4.0)]

    def other(X, Y):
        d = (Y[0] - X[0], Y[1] - X[1])
        ss = line_conic(X, d, *par)
        s = [v for v in ss if abs(v) > 1e-9][0]
        return pt(X, d, s)
    for _ in range(12):
        Q = other(P[-1], A)
        P.append(other(Q, F))
    ok1 = all(abs(P[n][1] - 2**(3 - (n + 1))) < 1e-9 for n in range(len(P)))
    S = [area((0, 0), P[n], P[n + 1]) for n in range(len(P) - 1)]
    tot = sum(S)
    check('E13(1) y_n=2^(3-n)', ok1)
    check('E13(2) S_1=2，各项和→16/7', abs(S[0] - 2) < 1e-12 and abs(tot - 16 / 7) < 1e-9, f'sum={tot:.12f}')



# ---------------------------------------------------------------- 第二方法的关键结论
def second_methods():
    # E05 解法二：椭圆上任意两点 M、N（纵坐标不相等、不互为相反数），x_P·x_Q=8
    ok = True
    for _ in range(3000):
        a1, a2 = random.uniform(0, 2 * math.pi), random.uniform(0, 2 * math.pi)
        M = (2 * math.sqrt(2) * math.cos(a1), 2 * math.sin(a1))
        N = (2 * math.sqrt(2) * math.cos(a2), 2 * math.sin(a2))
        if abs(M[1] - N[1]) < 1e-3 or abs(M[1] + N[1]) < 1e-3:
            continue
        xP = (M[0] * N[1] - N[0] * M[1]) / (N[1] - M[1])
        xQ = (M[0] * N[1] + N[0] * M[1]) / (N[1] + M[1])
        if abs(xP * xQ - 8) > 1e-6 * max(1, abs(xP * xQ)):
            ok = False
    check('E05 解法二 椭圆的任意弦 x_P·x_Q=8', ok)
    # E06 解法二：M、N 的坐标公式与 (2/7,0) 共线
    ok = True
    A = (2.0, 0.0)
    for _ in range(2000):
        s = random.choice([-1, 1]) * random.uniform(0.05, 8)
        if abs(s * s - 1) < 1e-3:
            continue
        pts = []
        for sl in (s, -1 / s):
            ss = line_conic(A, (1.0, sl), *ELL43)
            v = [w for w in ss if abs(w) > 1e-9][0]
            pts.append(pt(A, (1.0, sl), v))
        M, N = pts
        fM = ((8 * s * s - 6) / (3 + 4 * s * s), -12 * s / (3 + 4 * s * s))
        fN = ((8 - 6 * s * s) / (3 * s * s + 4), 12 * s / (3 * s * s + 4))
        if math.dist(M, fM) > 1e-9 or math.dist(N, fN) > 1e-9:
            ok = False
        if abs(cross((2 / 7, 0.0), M, N)) > 1e-9:
            ok = False
    check('E06 解法二 M、N 的坐标与三点共线', ok)
    # E12 解法二：|MF|=(3/2)/(1-cos α)，S=18/sin^2 2α
    ok = True
    F = (0.75, 0.0)
    for al in np.linspace(0.05, math.pi - 0.05, 1000):
        if abs(al - math.pi / 2) < 0.02:
            continue
        d = (math.cos(al), math.sin(al))
        ss = line_conic(F, d, 0, 0, 1, -3, 0, 0)
        sp_ = max(ss)
        if abs(sp_ - 1.5 / (1 - math.cos(al))) > 1e-8 * max(1, sp_):
            ok = False
        e = (-math.sin(al), math.cos(al))
        s2 = line_conic(F, e, 0, 0, 1, -3, 0, 0)
        S = abs(ss[0] - ss[1]) * abs(s2[0] - s2[1]) / 2
        if abs(S - 18 / math.sin(2 * al) ** 2) > 1e-7 * S:
            ok = False
    check('E12 解法二 焦半径的角度表示与面积 18/sin^2(2α)', ok)
    # E13 解法二：过 (c,0) 的弦两端纵坐标之积为 -4c
    ok = True
    for _ in range(3000):
        c = random.uniform(0.1, 5)
        a = random.choice([-1, 1]) * random.uniform(0.1, 6)
        P = (a * a / 4, a)
        d = (c - P[0], -P[1])
        ss = line_conic(P, d, 0, 0, 1, -4, 0, 0)
        if len(ss) != 2:
            continue
        b = [pt(P, d, s)[1] for s in ss if abs(s) > 1e-9]
        if not b or abs(a * b[0] + 4 * c) > 1e-7 * max(1, 4 * c):
            ok = False
    check('E13 解法二 ab=-4c', ok)


second_methods()

for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13):
    f()

n_fail = sum(1 for _, ok in RESULTS if not ok)
print(f'\n{len(RESULTS) - n_fail}/{len(RESULTS)} checks passed')
sys.exit(1 if n_fail else 0)
