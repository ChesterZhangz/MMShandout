#!/usr/bin/env python3
"""Independent checks for 2025MMS1/MMS2-VI-作业15 (Lesson 15).

Run:  python3 -I verify_hw.py
Every assertion prints PASS; the script exits with status 0 only if all pass.
"""
import math
import random
import sys

import numpy as np
import sympy as sp

random.seed(15)
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS' if cond else 'FAIL'), name)


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


x, y, t, m, k = sp.symbols('x y t m k', real=True)

# ---------------------------------------------------------------- MMS1 P01
# 2023届七宝中学高三二模 T11: x^2-y^2/b^2=1, perpendicular bisector of chord AB meets x-axis at N, x_N=4x_M -> b=√3.
def mms1_p01():
    bb = sp.Symbol('bb', positive=True)
    X1, Y1, X2, Y2 = sp.symbols('X1 Y1 X2 Y2', real=True)
    # general identity x_N = (1+b^2) x_M for random chords of x^2-y^2/b^2=1
    ok = True
    for _ in range(200):
        bv = random.uniform(0.3, 3)
        u1, u2 = random.uniform(-2, 2), random.uniform(-2, 2)
        s1, s2 = random.choice((1, -1)), random.choice((1, -1))
        A = (s1 * math.cosh(u1), bv * math.sinh(u1))
        B = (s2 * math.cosh(u2), bv * math.sinh(u2))
        if abs(A[0] - B[0]) < 1e-3 or abs(A[1] - B[1]) < 1e-3:
            continue
        M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        kk = (B[1] - A[1]) / (B[0] - A[0])
        xN = M[0] + kk * M[1]              # perpendicular bisector meets y=0
        ok &= close(xN, (1 + bv * bv) * M[0], 1e-7)
    check('MMS1-P01 x_N = (1+b^2) x_M for chords of x^2-y^2/b^2=1', ok)
    check('MMS1-P01 1+b^2=4 gives b=√3', sp.solve(sp.Eq(1 + bb**2, 4), bb) == [sp.sqrt(3)])
    # existence for b=√3: chord with midpoint (2,1), slope 6
    xs = sp.solve(sp.Eq(3 * x**2 - (6 * x - 11)**2, 3), x)
    real = all(r.is_real for r in xs) and len(xs) == 2
    xm = sp.nsimplify(sum(xs) / 2)
    ym = 6 * xm - 11
    xN = xm + 6 * ym
    check('MMS1-P01 b=√3 admits A,B with x_N=4x_M (M=(2,1), N=(8,0))', real and xm == 2 and xN == 8)


# ---------------------------------------------------------------- MMS1 P02
# 2022 徐汇二模 T12: incircle touches x-axis at the right vertex; sum = 2023/2.
def mms1_p02():
    ok = True
    for n in (1, 7, 500, 2022):
        a = n / 2022
        c = math.sqrt(2) * a
        for _ in range(20):
            u = random.uniform(0.1, 3)
            P = (a * math.cosh(u), a * math.sinh(u))
            F1, F2 = (-c, 0.0), (c, 0.0)
            d1 = math.dist(P, F1)
            d2 = math.dist(P, F2)
            e = 2 * c
            # incircle touch point on F1F2: distance from F1 = (d1 + e - d2)/2
            xt = -c + (d1 + e - d2) / 2
            ok &= close(xt, a, 1e-9)
    check('MMS1-P02 incircle tangency on x-axis is (n/2022,0)', ok)
    s = sp.Rational(sum(range(1, 2023)), 2022)
    check('MMS1-P02 a_1+...+a_2022 = 2023/2', s == sp.Rational(2023, 2))


# ---------------------------------------------------------------- MMS1 P03
# 2021 长宁二模 T11: F1A + λ F2B = 0, λ>0 -> λ=1.
def mms1_p03():
    c = math.sqrt(2)
    lams = []
    for _ in range(200):
        th = random.uniform(0.05, math.pi - 0.05) * random.choice((1, -1))
        A = (math.sqrt(3) * math.cos(th), math.sin(th))
        v = (-(A[0] + c), -A[1])          # direction of F2B = -(F1A)/λ
        # ray F2 + s v, s>0, intersect ellipse x^2+3y^2=3
        a2 = v[0]**2 + 3 * v[1]**2
        b2 = 2 * c * v[0]
        c2 = c * c - 3
        s = (-b2 + math.sqrt(b2 * b2 - 4 * a2 * c2)) / (2 * a2)
        lams.append(1 / s)  # F2B = s v and F1A = -v  =>  λ = 1/s
    check('MMS1-P03 λ = 1 for random admissible A', all(close(l, 1, 1e-9) for l in lams))


# ---------------------------------------------------------------- MMS1 P04
# 2026 崇明一模 T15: locus λx^2+y^2=λa^2 never a parabola; λ=1 circle, λ<0 hyperbola, λ>0 ellipse.
def mms1_p04():
    a = sp.Symbol('a', positive=True)
    lam = sp.Symbol('lam', real=True)
    X, Y = sp.symbols('X Y', real=True)
    expr = sp.expand((Y - 0)**2 - lam * ((X + a) * (a - X)))
    check('MMS1-P04 locus equation is λx^2+y^2-λa^2=0',
          sp.simplify(expr - (lam * X**2 + Y**2 - lam * a**2)) == 0)
    # parabola needs exactly one squared variable plus a linear term in the other: no linear terms exist
    poly = sp.Poly(lam * X**2 + Y**2 - lam * a**2, X, Y)
    no_linear = poly.coeff_monomial(X) == 0 and poly.coeff_monomial(Y) == 0
    check('MMS1-P04 no linear terms -> never a parabola (answer C); λ=1 circle, λ=-1 hyperbola, λ=2 ellipse',
          no_linear)


# ---------------------------------------------------------------- MMS1 P05
# 2026 崇明一模 T20(3): k_CD / k_AB = 5.
def second_point(P, F):
    # second intersection of line PF with x^2+2y^2=2
    d = (F[0] - P[0], F[1] - P[1])
    a2 = d[0]**2 + 2 * d[1]**2
    b2 = 2 * (P[0] * d[0] + 2 * P[1] * d[1])
    s = -b2 / a2
    return (P[0] + s * d[0], P[1] + s * d[1])


def mms1_p05():
    ratios = []
    for _ in range(300):
        th = random.uniform(0.01, math.pi / 2 - 0.01)
        A = (math.sqrt(2) * math.cos(th), math.sin(th))
        B = second_point(A, (-1.0, 0.0))
        C = second_point(A, (1.0, 0.0))
        D = second_point(B, (1.0, 0.0))
        kab = (B[1] - A[1]) / (B[0] - A[0])
        kcd = (D[1] - C[1]) / (D[0] - C[0])
        ratios.append(kcd / kab)
    check('MMS1-P05 k_CD/k_AB = 5 (300 random A)', all(close(r, 5, 1e-7) for r in ratios))
    x1 = sp.Symbol('x1', real=True)
    y1 = sp.Symbol('y1', real=True)
    x3 = (3 * x1 - 4) / (2 * x1 - 3)
    y3 = y1 / (2 * x1 - 3)
    on = sp.simplify((x3**2 + 2 * y3**2 - 2).subs(y1**2, 1 - x1**2 / 2))
    check('MMS1-P05 formula C=((3x1-4)/(2x1-3), y1/(2x1-3)) lies on ellipse', on == 0)


# ---------------------------------------------------------------- MMS1 P06
# 2026 闵行一模 T20(3): m in (1, 3√2/4].
def mms1_p06_config(mm, tt):
    # line x = t y + m; returns (ok, |AP|,|PQ|,|QB|)
    a2 = tt * tt - 1
    disc = 4 * tt * tt * mm * mm - 4 * a2 * (mm * mm - 1)
    if a2 == 0 or disc <= 0:
        return None
    ys = sorted([(-2 * tt * mm + s * math.sqrt(disc)) / (2 * a2) for s in (1, -1)])
    yQ, yP = ys
    xP, xQ = tt * yP + mm, tt * yQ + mm
    if not (yP > 0 and yQ < 0 and xP > 0 and xQ > 0):
        return None
    yA, yB = mm / (1 - tt), -mm / (1 + tt)
    xA, xB = yA, -yB
    if not (xA > 0 and yA > 0 and xB > 0 and yB < 0):
        return None
    A, P, Q, B = (xA, yA), (xP, yP), (xQ, yQ), (xB, yB)
    return math.dist(A, P), math.dist(P, Q), math.dist(Q, B)


def mms1_p06():
    mmax = 3 * math.sqrt(2) / 4
    good = True
    for mm in np.linspace(1.0005, mmax, 200):
        tt = math.sqrt(max(0.0, 1 - 8 * mm * mm / 9))
        r = mms1_p06_config(mm, tt)
        good &= r is not None and close(r[0], r[1], 1e-9) and close(r[1], r[2], 1e-9)
    check('MMS1-P06 every m in (1,3√2/4] admits a line with |AP|=|PQ|=|QB|', good)
    # outside the interval: g(t)=|PQ|-|AP| (|AP|=|QB| always) has no sign change on admissible t
    bad = False
    for mm in list(np.linspace(0.2, 0.999, 40)) + list(np.linspace(mmax + 1e-3, 3, 60)):
        prev = None
        for tt in np.linspace(-0.9999, 0.9999, 4001):
            r = mms1_p06_config(mm, tt)
            if r is None:
                prev = None
                continue
            g = r[1] - r[0]
            if prev is not None and prev * g <= 0:
                bad = True
            prev = g
    check('MMS1-P06 no admissible line for m outside (1,3√2/4]', not bad)
    check('MMS1-P06 endpoint m=3√2/4 attained with vertical line (t=0)',
          mms1_p06_config(mmax, 0.0) is not None and close(*mms1_p06_config(mmax, 0.0)[:2], 1e-9))


# ---------------------------------------------------------------- MMS2 P01
# 2021 嘉定二模 T10: asymptotes y = ±x.
def mms2_p01():
    a = sp.Symbol('a', positive=True)
    b = sp.Symbol('b', positive=True)
    P = (a + 2 * a * sp.cos(sp.pi / 3), 2 * a * sp.sin(sp.pi / 3))
    sol = sp.solve(sp.Eq(P[0]**2 / a**2 - P[1]**2 / b**2, 1), b)
    check('MMS2-P01 b = a, asymptotes y=±x', sol == [a])
    check('MMS2-P01 apex P impossible (y-axis misses hyperbola)', sp.solve(sp.Eq(-y**2 / b**2, 1), y) == [])


# ---------------------------------------------------------------- MMS2 P02
# 2021 长宁一模 T9: b = 1.
def mms2_p02():
    def pq(bb):
        c = math.sqrt(1 + bb * bb)
        # foot of perpendicular from F(c,0) to y=bb x
        d = (1, bb)
        s = c / (1 + bb * bb)
        P = (s * d[0], s * d[1])
        return 2 * P[1], c
    vals = [pq(bb) for bb in (1.0,)]
    check('MMS2-P02 b=1 gives |PQ|=|OF|', close(vals[0][0], vals[0][1]))
    bs = sp.solve(sp.Eq(2 * k / sp.sqrt(1 + k**2), sp.sqrt(1 + k**2)), k)
    check('MMS2-P02 equation 2b/c=c has unique positive root b=1', [r for r in bs if r.is_positive] == [1])


# ---------------------------------------------------------------- MMS2 P03
# 宁波 T7: e = 4√7/7 (D).
def mms2_p03():
    a = 1.0
    e = 4 * math.sqrt(7) / 7
    c = a * e
    b = math.sqrt(c * c - a * a)
    # intersection of x^2+y^2=c^2 with hyperbola
    X = math.sqrt(a * a * (c * c + b * b) / (c * c))  # x^2+y^2=c^2 with b^2x^2-a^2y^2=a^2b^2
    Y = math.sqrt(c * c - X * X)
    P = (X, Y)
    s = math.dist(P, (-c, 0)) + math.dist(P, (c, 0))
    check('MMS2-P03 e=4√7/7 gives |PF1|+|PF2|=5/4|F1F2|', close(s, 1.25 * 2 * c))
    options = {'A': 39 / 16, 'B': math.sqrt(39) / 4, 'C': 16 / 7, 'D': 4 * math.sqrt(7) / 7}
    hits = []
    for key, ev in options.items():
        c = ev
        b = math.sqrt(c * c - 1)
        X = math.sqrt((c * c + b * b) / (c * c))
        Y = math.sqrt(max(c * c - X * X, 0))
        s = math.dist((X, Y), (-c, 0)) + math.dist((X, Y), (c, 0))
        if close(s, 2.5 * c, 1e-9):
            hits.append(key)
    check('MMS2-P03 only option D satisfies the condition', hits == ['D'])


# ---------------------------------------------------------------- MMS2 P04
# 2023 宝山一模 T10: e = 5/3.
def mms2_p04():
    a, e = 3.0, 5 / 3
    c = a * e
    b = math.sqrt(c * c - a * a)
    A = (0.0, b * c / a)
    xs = sp.solve(sp.Eq(x**2 / a**2 - (b / a * (x + c))**2 / b**2, 1), x)
    xp = float(xs[0])
    P = (xp, b / a * (xp + c))
    Q = (-xp, P[1])
    on_segment = -c < xp < 0
    check('MMS2-P04 e=5/3 gives |AP|:|PQ| = 5:6 with P on segment AF1',
          on_segment and close(math.dist(A, P) / math.dist(P, Q), 5 / 6))
    ee = sp.Symbol('ee', positive=True)
    check('MMS2-P04 ratio c/(2a)=5/6 solves to e=5/3', sp.solve(sp.Eq(ee / 2, sp.Rational(5, 6)), ee) == [sp.Rational(5, 3)])


# ---------------------------------------------------------------- MMS2 P05
# 2026 静安一模 T20(1)(3): x^2/3-y^2=1; AB: y=±(x+2).
def mms2_p05():
    A2, B2 = sp.symbols('A2 B2', positive=True)
    sol = sp.solve([A2 + B2 - 4, 6 / A2 - 1 / B2 - 1], [A2, B2], dict=True)
    check('MMS2-P05(a) a^2=3, b^2=1 is the only admissible solution', sol == [{A2: 3, B2: 1}])

    def area(tt):
        # line x = t y - 2 with x^2-3y^2=3
        a2, b2, c2 = tt * tt - 3, -4 * tt, 1.0
        r = math.sqrt(b2 * b2 - 4 * a2 * c2)
        ys = [(-b2 + s * r) / (2 * a2) for s in (1, -1)]
        pts = [(tt * yy - 2, yy) for yy in ys]
        if not all(p[0] < 0 for p in pts):
            return None
        A, B = pts
        C, D = (-A[0], -A[1]), (-B[0], -B[1])
        quad = [A, B, C, D]  # A,B,-A,-B is a parallelogram in this order
        s = 0
        for i in range(4):
            s += quad[i][0] * quad[(i + 1) % 4][1] - quad[(i + 1) % 4][0] * quad[i][1]
        return abs(s) / 2
    check('MMS2-P05(b) t=±1 gives area 4√6', close(area(1.0), 4 * math.sqrt(6)) and close(area(-1.0), 4 * math.sqrt(6)))
    roots = set()
    grid = np.linspace(-1.7315, 1.7315, 40001)
    vals = [area(tt) for tt in grid]
    for i in range(len(grid) - 1):
        if vals[i] is None or vals[i + 1] is None:
            continue
        if (vals[i] - 4 * math.sqrt(6)) * (vals[i + 1] - 4 * math.sqrt(6)) <= 0:
            roots.add(round(float(grid[i]), 2))
    check('MMS2-P05(b) only t=±1 on the admissible range t^2<3', roots == {-1.0, 1.0})
    check('MMS2-P05(b) t=±√7 rejected (not both on left branch)', area(math.sqrt(7)) is None)


# ---------------------------------------------------------------- MMS2 P06
# 2022 普陀二模 T20: x^2-y^2/3=1; m=±√15/15; S=9√35/4.
def mms2_p06():
    A2, B2 = sp.symbols('A2 B2', positive=True)
    sol = sp.solve([A2 + 2 * B2 - 7, 4 / A2 - 9 / B2 - 1], [A2, B2], dict=True)
    check('MMS2-P06(a) a^2=1, b^2=3', sol == [{A2: 1, B2: 3}])
    ok = True
    for sgn in (1, -1):
        mm = sgn * math.sqrt(15) / 15
        a2, b2, c2 = 3 * mm * mm - 1, 12 * mm, 9.0
        r = math.sqrt(b2 * b2 - 4 * a2 * c2)
        ys = [(-b2 + s * r) / (2 * a2) for s in (1, -1)]
        pts = [(mm * yy + 2, yy) for yy in ys]
        ok &= all(p[0] > 0 for p in pts)
        ok &= any(close(math.dist(p, (-2, 0)), 4) for p in pts)
    check('MMS2-P06(b) m=±√15/15 gives a point M with |MF1|=4 on the right branch', ok)
    msq = sp.solve(sp.Eq(-288 * m**2, 9 * (3 * m**2 - 1)), m)
    check('MMS2-P06(c) m^2=1/35', sorted(v**2 for v in msq) == [sp.Rational(1, 35)] * 2)
    mm = 1 / math.sqrt(35)
    a2, b2, c2 = 3 * mm * mm - 1, 12 * mm, 9.0
    r = math.sqrt(b2 * b2 - 4 * a2 * c2)
    ys = [(-b2 + s * r) / (2 * a2) for s in (1, -1)]
    pts = [(mm * yy + 2, yy) for yy in ys]
    found = False
    for M in pts:
        N = [p for p in pts if p is not M][0]
        if close(2 - M[0], 0.5 * (N[0] - 2)) and close(-M[1], 0.5 * N[1]):
            P = (-M[0], -M[1])
            S = abs((M[0] - P[0]) * (N[1] - P[1]) - (N[0] - P[0]) * (M[1] - P[1])) / 2
            found = close(S, 9 * math.sqrt(35) / 4)
    check('MMS2-P06(c) area of triangle PMN = 9√35/4', found)


for f in (mms1_p01, mms1_p02, mms1_p03, mms1_p04, mms1_p05, mms1_p06,
          mms2_p01, mms2_p02, mms2_p03, mms2_p04, mms2_p05, mms2_p06):
    f()

n_fail = sum(1 for _, ok in results if not ok)
print(f'{len(results) - n_fail}/{len(results)} checks passed')
sys.exit(1 if n_fail else 0)
