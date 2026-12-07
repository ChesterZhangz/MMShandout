#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 10.

Run: python3 Exercises/Set10/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
coordinates, numerical search).
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, isclose, sqrt, log, asin, sin, cos, tan, pi
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)
random.seed(10)

# 1. complement of (-2,1] in R.
A1 = sp.Interval.Lopen(-2, 1)
check('T1 complement', sp.Complement(sp.S.Reals, A1) == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval.open(1, sp.oo)))

# 2. (x+5)/(x^2+2x+3) >= 1.
sol2 = sp.solve_univariate_inequality((x + 5) / (x ** 2 + 2 * x + 3) >= 1, x, relational=False)
check('T2 [-2,1]', sol2 == sp.Interval(-2, 1))

# 3. z=(a+i)/i, Re z = Im z.
a = sp.symbols('a', real=True)
z = sp.expand((a + sp.I) / sp.I)
check('T3 a=-1', sp.solve(sp.Eq(sp.re(z), sp.im(z)), a) == [-1])

# 4. C(16, x^2-x) = C(16, 5x-5) over positive integers (superscripts must lie in 0..16).
sols4 = [n for n in range(1, 60) if 0 <= n * n - n <= 16 and 0 <= 5 * n - 5 <= 16
         and comb(16, n * n - n) == comb(16, 5 * n - 5)]
check('T4 x in {1,3}', sols4 == [1, 3])

# 5. f(x)=a^x/(2^x+1) even: only a=sqrt2 among a grid; range (0,1/2].
def even(aa):
    return all(isclose(aa ** t / (2 ** t + 1), aa ** (-t) / (2 ** (-t) + 1), rel_tol=1e-12) for t in (0.3, 1.7, 2.9))
check('T5 a=sqrt2', even(sqrt(2)) and not any(even(k / 100) for k in range(1, 400) if abs(k / 100 - sqrt(2)) > 1e-3))
vals5 = [sqrt(2) ** t / (2 ** t + 1) for t in [i / 50 for i in range(-1500, 1501)]]
check('T5 range (0,1/2]', isclose(max(vals5), 0.5) and min(vals5) > 0 and min(vals5) < 1e-4)

# 6. 2^2026 mod 9.
check('T6 remainder 7', pow(2, 2026, 9) == 7)

# 7. frame of total length 14.8, long side = short side + 0.5: maximise volume on a grid.
best7 = max((xx * (xx + 0.5) * (3.2 - 2 * xx), xx) for xx in [i / 10000 for i in range(1, 16000)])
check('T7 height 1.2', isclose(3.2 - 2 * best7[1], 1.2, abs_tol=1e-3))

# 8. sticks 1,3,5,7,9: triangles among 3-subsets.
tri = [c for c in combinations((1, 3, 5, 7, 9), 3) if c[0] + c[1] > c[2]]
check('T8 3/10', F(len(tri), comb(5, 3)) == F(3, 10))

# 9. regular hexagonal prism: face diagonals skew to A'B (several heights).
import numpy as np
def count_skew(h):
    ang = {'A': 180, 'B': 240, 'C': 300, 'D': 0, 'E': 60, 'F': 120}
    P = {}
    for k_, t in ang.items():
        P[k_] = np.array([cos(t * pi / 180), sin(t * pi / 180), 0.0])
        P[k_ + "'"] = P[k_] + np.array([0, 0, h])
    order = 'ABCDEF'
    lines = []
    for i in range(6):
        X, Y = order[i], order[(i + 1) % 6]
        lines += [(X + "'", Y), (X, Y + "'")]
    def skew(l1, l2):
        d1 = P[l1[1]] - P[l1[0]]; d2 = P[l2[1]] - P[l2[0]]
        cr = np.cross(d1, d2)
        return np.linalg.norm(cr) > 1e-9 and abs(np.dot(cr, P[l2[0]] - P[l1[0]])) > 1e-9
    return sum(skew(("A'", 'B'), l) for l in lines if l != ("A'", 'B'))
check('T9 5 skew lines', all(count_skew(h) == 5 for h in (0.5, 0.9, 1.7, 3.0)))

# 10. functions {1,2,3} onto {1,2}; monotone (non-strict) ones.
funcs = [f for f in product((1, 2), repeat=3) if set(f) == {1, 2}]
mono = [f for f in funcs if list(f) == sorted(f) or list(f) == sorted(f, reverse=True)]
check('T10 2/3', len(funcs) == 6 and F(len(mono), len(funcs)) == F(2, 3))

# 11. bridge cost: coordinates of the tangent point, arc length from the central angle.
from math import acos, atan2
def cost(th):
    # D on the x-axis with angle ADO = th; A is the tangent point from D on the upper half.
    D = (-4 / sin(th), 0.0)
    t = sqrt(D[0] ** 2 - 16)                       # tangent length
    phi = atan2(4, t)                              # angle ODA, must equal th
    A = (D[0] + t * cos(phi), t * sin(phi))
    assert isclose(A[0] ** 2 + A[1] ** 2, 16) and isclose(phi, th)
    B = (-A[0], A[1])
    angAOB = acos((A[0] * B[0] + A[1] * B[1]) / 16)
    return 0.4 * 2 * t + 2.5 * 4 * angAOB
lo, hi = asin(1 / 3), pi / 6
grid = [lo + (hi - lo) * i / 200000 for i in range(200001)]
best11 = min(grid, key=cost)
check('T11 arcsin(2/5)', isclose(best11, asin(0.4), abs_tol=1e-4) and lo < asin(0.4) < hi)

# 13. y = x ln x: sign of the difference quotient on both sides of 1/e.
fx = lambda t: t * log(t)
check('T13 D', fx(0.1) > fx(0.2) > fx(0.3) and fx(0.5) < fx(1) < fx(2)
      and all(fx(t + 1e-6) < fx(t) for t in (0.05, 0.2, 0.36)) and all(fx(t + 1e-6) > fx(t) for t in (0.38, 1, 5)))

# 14. diving scores.
jia = [F('85.5'), F(96), F('86.4'), F('75.9'), F('94.4')]
yi = [F('79.5'), F(80), F('95.7'), F('94.05'), F('86.4')]
mean = lambda v: sum(v) / len(v)
var = lambda v: sum((t - mean(v)) ** 2 for t in v) / len(v)
med = lambda v: sorted(v)[2]
check('T14 B', med(jia) == med(yi) and mean(jia) > mean(yi) and var(jia) > var(yi)
      and var(jia) == F('51.9064') and var(yi) == F('46.1836'))

# 15. tetrahedra with AB=BC, AD=CD: A(-1,0,0), C(1,0,0), B, D in the plane x=0.
def conds(b, d):
    A = np.array([-1.0, 0, 0]); C = np.array([1.0, 0, 0])
    B = np.array([0.0, *b]); D = np.array([0.0, *d])
    L = lambda U, V: float(np.dot(U - V, U - V))
    target = abs(np.dot(B - A, D - C)) < 1e-9
    c1 = abs(np.dot(D - A, C - B)) < 1e-9
    c2 = abs(L(A, C) - L(B, D)) < 1e-9
    c3 = abs(L(A, B) + L(C, D) - L(A, C) - L(B, D)) < 1e-9
    return target, c1, c2, c3
samples = []
for _ in range(3000):
    b = (random.uniform(-3, 3), random.uniform(-3, 3))
    if random.random() < .5:   # force AB ⊥ CD: b·d = 1
        t = random.uniform(-3, 3); s = (1 - b[0] * t) / b[1] if abs(b[1]) > .1 else None
        if s is None:
            continue
        d = (t, s)
    else:
        d = (random.uniform(-3, 3), random.uniform(-3, 3))
    if abs(b[0] * d[1] - b[1] * d[0]) < 1e-3:
        continue   # B, D, A, C coplanar
    samples.append(conds(b, d))
check('T15 (1) iff', all(s[0] == s[1] for s in samples))
check('T15 (3) iff', all(s[0] == s[3] for s in samples))
check('T15 (2) not iff', conds((2, 0), (.5, 1))[0] and not conds((2, 0), (.5, 1))[2])
check('T15 C', sum([all(s[0] == s[1] for s in samples), all(s[0] == s[3] for s in samples),
                     all(s[0] == s[2] for s in samples)]) == 2)

# 17. table, chi-square, stratified sample of 7 and the probability for 2 of them (enumeration).
a_, b_, c_, d_ = 60, 40, 20, 50
check('T17(1) totals and 5/9', (a_ + b_, c_ + d_, a_ + c_, b_ + d_, a_ + b_ + c_ + d_) == (100, 70, 80, 90, 170)
      and F(d_, b_ + d_) == F(5, 9))
n_ = a_ + b_ + c_ + d_
chi2 = F(n_ * (a_ * d_ - b_ * c_) ** 2, (a_ + b_) * (c_ + d_) * (a_ + c_) * (b_ + d_))
check('T17(2) chi2 16.33 > 3.841', round(float(chi2), 2) == 16.33 and chi2 > F('3.841'))
check('T17(3) strata 2,5', F(20 * 7, 70) == 2 and F(50 * 7, 70) == 5)
people = ['y'] * 2 + ['o'] * 5
pairs = list(combinations(range(7), 2))
check('T17(3) 11/21', F(sum(any(people[i] == 'y' for i in c) for c in pairs), len(pairs)) == F(11, 21))

# 18. square prism: (1) BD ⊥ AA1, AC; (2) dihedral angle A1-BD-C1 by normals and by the plane angle.
Av = sp.Matrix([0, 0, 0]); Dv = sp.Matrix([2, 0, 0]); Bv = sp.Matrix([0, 2, 0]); Cv = sp.Matrix([2, 2, 0])
A1 = sp.Matrix([0, 0, 3]); C1 = sp.Matrix([2, 2, 3])
BD = Dv - Bv
check('T18(1)', BD.dot(A1 - Av) == 0 and BD.dot(Cv - Av) == 0)
n1 = (Bv - A1).cross(Dv - A1); n2 = (Bv - C1).cross(Dv - C1)
O = (Bv + Dv) / 2
cosplane = (A1 - O).dot(C1 - O) / ((A1 - O).norm() * (C1 - O).norm())
check('T18(2) arccos(7/11)', sp.simplify(cosplane - sp.Rational(7, 11)) == 0
      and sp.simplify(abs(n1.dot(n2)) / (n1.norm() * n2.norm()) - sp.Rational(7, 11)) == 0
      and (A1 - O).dot(BD) == 0 and (C1 - O).dot(BD) == 0)

# 19. f(x)=x^2-2x+a ln x.
def f19(t, aa):
    return t * t - 2 * t + aa * log(t)
def crit_count(aa):
    # sign changes of f' on a fine grid of (0, 10)
    ts = [(i + 0.37) / 4000 for i in range(0, 40000)]   # grid avoids exact zeros
    sg = [2 * t - 2 + aa / t for t in ts]
    return sum(1 for u, v_ in zip(sg, sg[1:]) if u * v_ < 0)
fa = sp.diff(x ** 2 - 2 * x - 4 * sp.log(x), x)
check('T19(1) min -4ln2 at 2, no max', [r for r in sp.solve(fa, x) if r > 0] == [2] and isclose(f19(2, -4), -4 * log(2))
      and f19(1.99, -4) > f19(2, -4) < f19(2.01, -4) and crit_count(-4) == 1)
# (2) f(x)=x^2  <=>  g(x)=a ln x - 2x has a zero on (0,+oo); scan a log grid of x for a sign change,
#     and use the maximum of g at x=a/2 (a>0) for the boundary a=2e.
from math import e as E_
def has_root(aa):
    xs = [10 ** (k / 2000) for k in range(-16000, 8001)]
    gs = [aa * log(t) - 2 * t for t in xs]
    return any(u == 0 or u * w < 0 for u, w in zip(gs, gs[1:]))
check('T19(2) a in (-oo,0)U[2e,+oo)', all(has_root(aa) for aa in (-30, -1, -0.05, 2 * E_ + 1e-3, 6, 40))
      and not any(has_root(aa) for aa in (0, 0.5, 2, 5, 2 * E_ - 1e-3))
      and abs(2 * E_ * log(E_) - 2 * E_) < 1e-12)   # a=2e: g(e)=0 is the maximum, a double root

# 20. ellipse x^2/9+y^2/5=1.
def A_of(k):
    x0 = sqrt(45 / (5 + 9 * k * k))
    return x0, k * x0
# (1) AF2 ⊥ x-axis: A=(2, ±5/3), slope ±5/6.
sol20 = sp.solve([x ** 2 / 9 + sp.Symbol('y') ** 2 / 5 - 1, x - 2], [x, sp.Symbol('y')])
check('T20(1) k1=±5/6', sorted(s_[1] / s_[0] for s_ in sol20) == [-sp.Rational(5, 6), sp.Rational(5, 6)]
      and sp.sqrt(9 - 5) == 2)
ok1 = True
prods = []
for k in [s * 10 ** e for s in (0.37, 1, 2.9, -0.6, -4.1) for e in (-2, -1, 0, 1)]:
    x0, y0 = A_of(k)
    for X0, Y0 in ((x0, y0), (-x0, -y0)):   # A may be either intersection point
        AF1 = sqrt((X0 + 2) ** 2 + Y0 ** 2); AF2 = sqrt((X0 - 2) ** 2 + Y0 ** 2)
        BF2 = sqrt((-X0 - 2) ** 2 + Y0 ** 2)
        ok1 &= isclose(AF1 / abs(X0 + 4.5), 2 / 3)
        prods.append(AF2 * BF2)
check('T20 focal radius |AF1|/(x0+9/2)=2/3 (used in (2))', ok1)
check('T20(2) (5,9)', all(5 < p < 9 for p in prods) and min(prods) < 5.01 and max(prods) > 8.99)
# (3) A on the right of the y-axis; C = second intersection of line AF2 with the ellipse,
#     found numerically from the quadratic in a direction parameter (not from Vieta in x);
#     angle ACB obtuse <=> CA.CB < 0.  Expect exactly |k1| < 5/6.
def C_of(k):
    x0, y0 = A_of(k)                       # x0 > 0
    dx, dy = 2 - x0, -y0                    # direction A -> F2
    # (x0 + s dx)^2/9 + (y0 + s dy)^2/5 = 1, root s=0 is A; the other root:
    qa = dx * dx / 9 + dy * dy / 5; qb = 2 * x0 * dx / 9 + 2 * y0 * dy / 5
    s_ = -qb / qa
    return (x0, y0), (x0 + s_ * dx, y0 + s_ * dy)
def obtuse(k):
    (x0, y0), (xc, yc) = C_of(k)
    assert abs(xc * xc / 9 + yc * yc / 5 - 1) < 1e-9
    return (x0 - xc) * (-x0 - xc) + (y0 - yc) * (-y0 - yc) < -1e-12
grid20 = [s * i / 1000 for i in range(1, 6000) for s in (1, -1)]
check('T20(3) obtuse iff |k1|<5/6', all(obtuse(k) == (abs(k) < 5 / 6 - 1e-9) for k in grid20 if abs(abs(k) - 5 / 6) > 1e-6))
(xa, ya), (xc, yc) = C_of(1.2360330811826106 / 2.5)
check('T20(3) x_C=(36-13x0)/(13-4x0) at x0=5/2', isclose(xc, (36 - 13 * 2.5) / (13 - 4 * 2.5)))
check('T20(3) right angle at k1=5/6', abs((2 - C_of(5 / 6)[1][0]) * (-2 - C_of(5 / 6)[1][0])
                                          + (5 / 3 - C_of(5 / 6)[1][1]) * (-5 / 3 - C_of(5 / 6)[1][1])) < 1e-9)
# the original (2) condition AF2 ⊥ BF2 is impossible: |OA| = 2 has no point on the ellipse
check('T20 original (2) impossible', all(sqrt(sum(t * t for t in A_of(k))) > 2.2 for k in (0.01, 1, 100)))

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
