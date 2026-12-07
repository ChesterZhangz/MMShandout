#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 08.

Run: python3 Exercises/Set08/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
coordinates, numerical scans).
"""
from fractions import Fraction as F
from itertools import product, permutations
from math import comb, isclose, pi, sqrt, sin, cos, tan
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. A = range of x^2+2, B = {x^2-4x+3>=0}; test sample points.
A = sp.Interval(2, sp.oo)
B = sp.solve_univariate_inequality(x ** 2 - 4 * x + 3 >= 0, x, relational=False)
check('T1 [3,+oo)', A.intersect(B) == sp.Interval(3, sp.oo))

# 2. (x-3)/(x+1) >= 2.
sol2 = sp.solve_univariate_inequality((x - 3) / (x + 1) >= 2, x, relational=False)
check('T2 [-5,-1)', sol2 == sp.Interval.Ropen(-5, -1))

# 3. minimise f(a)+f(a+1)+f(a+2) over a grid of a.
f3 = lambda t: t * t - 8 * t + 10
best = min((f3(a) + f3(a + 1) + f3(a + 2), a) for a in [i / 1000 for i in range(-5000, 10001)])
check('T3 a1=3', isclose(best[1], 3))

# 4. z1 = 2+i, z2 = mirror in the imaginary axis = -conj(z1).
z1 = 2 + 1j
z2 = -z1.conjugate()
check('T4 -5', z1 * z2 == -5)

# 5. sin(2(x-pi/3)+phi) odd: scan phi in (-2pi, 2pi) on a grid of pi/24.
good = []
for k in range(-48, 49):
    phi = k * pi / 24
    g = lambda t: sin(2 * (t - pi / 3) + phi)
    if all(abs(g(-t) + g(t)) < 1e-9 for t in (0.3, 0.7, 1.9, 2.6)):
        good.append(F(k, 24))
check('T5 phi = 2pi/3 + k pi', good == [F(-4, 3), F(-1, 3), F(2, 3), F(5, 3)])

# 6. (1+x)(1-x)^5: a0 + a3 from the expanded polynomial.
poly6 = sp.Poly(sp.expand((1 + x) * (1 - x) ** 5), x)
check('T6 a0+a3=1', poly6.coeff_monomial(1) + poly6.coeff_monomial(x ** 3) == 1)

# 7. tangent to y=sqrt(x) parallel to x-2y-4=0 (slope 1/2), not the line itself.
t7 = sp.solve(sp.Eq(sp.diff(sp.sqrt(x), x), sp.Rational(1, 2)), x)
tangent_c = sp.sqrt(1) - sp.Rational(1, 2) * 1          # y = x/2 + c
check('T7 x=1', t7 == [1] and tangent_c != -2)

# 8. enumerate the 4^4 sign-ups.
projects = range(4)          # 2 = traffic
Bset = [s for s in product(projects, repeat=4) if s[0] == 2 and all(v != 2 for v in s[1:])]
ABset = [s for s in Bset if len(set(s)) == 4]
check('T8 2/9', F(len(ABset), len(Bset)) == F(2, 9))

# 9. surjections of 5 volunteers onto 4 groups.
check('T9 240', sum(1 for s in product(range(4), repeat=5) if len(set(s)) == 4) == 240)

# 10. concrete vectors: a=(1,0,0), b=(0,1,0), c=(1,1,sqrt7); scan lambda.
c = (1, 1, sqrt(7))
check('T10 |c|=3', isclose(sum(v * v for v in c), 9))
m10 = min(sqrt((c[0] - l) ** 2 + (c[1] - l) ** 2 + c[2] ** 2) for l in [i / 1000 for i in range(-3000, 3001)])
check('T10 sqrt7', isclose(m10, sqrt(7), rel_tol=1e-6))

# 11. shaded area by direct geometry (shoelace + sector) for C at angle phi.
def shaded(phi):
    r = 20
    O = (0, 0); Ap = (-r * cos(pi / 6), r / 2); Bp = (r * cos(pi / 6), r / 2)
    D = (10 / tan(phi), 10)
    tri = lambda P, Q, R: abs((Q[0] - P[0]) * (R[1] - P[1]) - (R[0] - P[0]) * (Q[1] - P[1])) / 2
    sector = r * r * (phi - pi / 6) / 2
    return tri(Ap, D, O) + sector - tri(O, Bp, D), sqrt(D[0] ** 2 + D[1] ** 2)
vals = [shaded(pi / 6 + i * (2 * pi / 3) / 20000) for i in range(1, 20000)]
area, od = min(vals)
check('T11 OD=10sqrt2', isclose(od, 10 * sqrt(2), rel_tol=1e-3))

# 13. test each inequality on a fine grid against (-1,1).
grid = [i / 400 for i in range(-1200, 1201)]
def solset(fn):
    out = set()
    for g in grid:
        try:
            if fn(g):
                out.add(g)
        except ZeroDivisionError:
            pass
    return out
target = {g for g in grid if -1 < g < 1}
opts = {'A': lambda t: 1 / ((t + 1) * (t - 1)) <= 0, 'B': lambda t: t * t - 1 <= 0,
        'C': lambda t: abs(t) - 1 <= 0, 'D': lambda t: (t - 1) / (t + 1) <= 0}
check('T13 A', [k for k, fn in opts.items() if solset(fn) == target] == ['A'])

# 14. the four claims for f(x)=sqrt3 sin x cos x + sin^2 x - 1/2.
f14 = sp.sqrt(3) * sp.sin(x) * sp.cos(x) + sp.sin(x) ** 2 - sp.Rational(1, 2)
c1 = all(abs(float(f14.subs(x, 5 * sp.pi / 12 + h) + f14.subs(x, 5 * sp.pi / 12 - h))) < 1e-9 for h in (0.1, 0.4))
fl = sp.lambdify(x, f14)
xs = [pi / 6 + i * (pi / 2) / 4000 for i in range(4001)]
c2 = isclose(min(map(fl, xs)), -0.5, abs_tol=1e-9) and isclose(max(map(fl, xs)), 1, abs_tol=1e-6)
c3 = all(abs(fl(t + pi / 3) + cos(2 * t)) < 1e-9 for t in (0.2, 0.9, 2.1))
c4 = sp.simplify(sp.diff(f14, x).subs(x, sp.pi / 4) - 1) == 0
check('T14 C (2,4 true; 1,3 false)', (c1, c2, c3, c4) == (False, True, False, True))

# 15. coordinate planes z=0, x=0, y=0: a direction in all three is impossible;
#     examples for A, C, D.
dirs = [(p, q, r) for p in (-1, 0, 1) for q in (-1, 0, 1) for r in (-1, 0, 1) if (p, q, r) != (0, 0, 0)]
check('T15 B impossible', not [d for d in dirs if d[2] == 0 and d[0] == 0 and d[1] == 0])
lines = [((0, 1, 0), (1, 0, 0)), ((0, 0, 1), (0, 1, 0)), ((1, 0, 0), (0, 0, 1))]   # point, direction
def skew(L1, L2):
    (p1, d1), (p2, d2) = L1, L2
    M = sp.Matrix([d1, d2, [p2[i] - p1[i] for i in range(3)]])
    return M.det() != 0
check('T15 D possible', all(skew(lines[i], lines[j]) for i in range(3) for j in range(i + 1, 3))
      and lines[0][0][2] == 0 and lines[1][0][0] == 0 and lines[2][0][1] == 0)

# 17. (1) frequencies; (2) chi-square; (3) total probability and Bayes,
#     checked by building an explicit population of patients.
check('T17(1) 0.356, 0.164', round(16 / 45, 3) == 0.356 and round(9 / 55, 3) == 0.164)
a, b, cc, d = 29, 16, 46, 9
chi = F(100 * (a * d - b * cc) ** 2, (a + b) * (cc + d) * (a + cc) * (b + d))
check('T17(2) 1444/297 > 3.841', chi == F(1444, 297) and chi > F(3841, 1000))
# 25 patients x 4 equally likely treatment outcomes: not taking (16): 2 of 4 effective;
# taking (9): 3 of 4 effective.
pool = [('no', e < 2) for _ in range(16) for e in range(4)] + [('yes', e < 3) for _ in range(9) for e in range(4)]
eff = [g for g, e in pool if e]
check('T17(3) P(A)=59/100', F(len(eff), len(pool)) == F(59, 100))
check('T17(3) P(B2|A)=27/59', F(eff.count('yes'), len(eff)) == F(27, 59))

# 18. coordinates: O origin, A(-2,0,0), C(2,0,0), B(0,-2,0), P(0,0,2sqrt3)
#     (axes chosen differently from the written solution).
O3 = sp.Matrix([0, 0, 0]); A3 = sp.Matrix([-2, 0, 0]); C3 = sp.Matrix([2, 0, 0])
B3 = sp.Matrix([0, -2, 0]); P3 = sp.Matrix([0, 0, 2 * sp.sqrt(3)])
check('T18 data', (A3 - B3).norm() == 2 * sp.sqrt(2) and (C3 - B3).norm() == 2 * sp.sqrt(2)
      and all((P3 - X).norm() == 4 for X in (A3, B3, C3)) and (C3 - A3).norm() == 4)
check('T18(1) PO perp plane', (P3 - O3).dot(A3 - C3) == 0 and (P3 - O3).dot(B3 - O3) == 0)
M3 = B3 + (C3 - B3) / 3
check('T18 MC=2MB', (C3 - M3).norm() == 2 * (M3 - B3).norm())
n18 = (A3 - P3).cross(M3 - P3)
sin18 = abs(n18.dot(C3 - P3)) / (n18.norm() * (C3 - P3).norm())
check('T18(2) arcsin(sqrt3/4)', sp.simplify(sin18 - sp.sqrt(3) / 4) == 0)
# numerical cross-check: minimum angle between PC and directions in plane PAM
import random
random.seed(1)
u = [float(v) for v in (A3 - P3)]; w = [float(v) for v in (M3 - P3)]; pc = [float(v) for v in (C3 - P3)]
best_cos = 0
for _ in range(20000):
    s1, s2 = random.uniform(-1, 1), random.uniform(-1, 1)
    v = [s1 * u[k] + s2 * w[k] for k in range(3)]
    nv = sqrt(sum(t * t for t in v))
    if nv > 1e-9:
        best_cos = max(best_cos, abs(sum(v[k] * pc[k] for k in range(3))) / (nv * 4))
check('T18(2) numeric', isclose(sqrt(1 - best_cos ** 2), sqrt(3) / 4, abs_tol=2e-3))

# 19. f = x sin x + cos x.
f19 = x * sp.sin(x) + sp.cos(x)
# tangent y = -pi x + pi^2 - 1: same value and slope as f at x = pi.
line = -sp.pi * x + sp.pi ** 2 - 1
check('T19(1) tangent', sp.simplify((f19 - line).subs(x, sp.pi)) == 0
      and sp.simplify(sp.diff(f19 - line, x).subs(x, sp.pi)) == 0)
ff = sp.lambdify(x, f19)
dd = sp.lambdify(x, sp.diff(f19, x))
check('T19(1) even', all(abs(ff(t) - ff(-t)) < 1e-12 for t in (0.3, 1.1, 2.7, 5.9)))
check('T19(2) monotone on [0,pi]', all(dd(t) > 0 for t in [i * (pi / 2) / 100 for i in range(1, 100)])
      and all(dd(t) < 0 for t in [pi / 2 + i * (pi / 2) / 100 for i in range(1, 100)]))
def zeros(av, n=200000):
    """Count sign changes / exact roots of f-a on [-pi,pi] by a fine scan."""
    xs_ = [-pi + 2 * pi * i / n for i in range(n + 1)]
    vs = [ff(t) - av for t in xs_]
    cnt = 0
    for i in range(n):
        if abs(vs[i]) < 1e-12:
            cnt += 1
        elif vs[i] * vs[i + 1] < 0:
            cnt += 1
    if abs(vs[n]) < 1e-12:
        cnt += 1
    return cnt
samples = [-2, -1.0, -0.5, 0.5, 0.99, 1.0, 1.0001, 1.2, 1.4, 1.57, 1.6, 3]
four = [av for av in samples if zeros(av) == 4]
check('T19(2) exactly 4 zeros iff 1<a<pi/2', four == [1.0001, 1.2, 1.4, 1.57] and max(ff(t) for t in [-pi + i * 2 * pi / 20000 for i in range(20001)]) <= pi / 2 + 1e-9)

# 20. (1) b; (2) and (3) by coordinates.
bb = sp.symbols('bb', positive=True)
sol_b = sp.solve(sp.Eq(sp.sqrt(2 - bb ** 2) / sp.sqrt(2) * sp.sqrt(2 + bb ** 2) / sp.sqrt(2), sp.sqrt(3) / 2), bb)
check('T20(1) b=1', sol_b == [1])
def config(m):
    # l: x = m y - 1 meets x^2/2 + y^2 = 1
    A_, B_, C_ = m * m + 2, -2 * m, -1
    disc = B_ * B_ - 4 * A_ * C_
    y1 = (-B_ + sqrt(disc)) / (2 * A_); y2 = (-B_ - sqrt(disc)) / (2 * A_)
    return (m * y1 - 1, y1), (m * y2 - 1, y2)
found = []
for i in range(-3000, 3001):
    m = i / 1000
    (x1, y1), (x2, y2) = config(m)
    for (xa, ya), (xb, yb) in (((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))):
        if isclose(-1 - xa, 3 * (xb + 1), abs_tol=1e-9) and isclose(-ya, 3 * yb, abs_tol=1e-9):
            found.append((m, ((ya + yb) / 2) / ((xa + xb) / 2)))
slopes = sorted({round(s, 6) for _, s in found})
check('T20(2) PQ: y = -x/2 or y = x/2', slopes == [-0.5, 0.5])
def area(m):
    (x1, y1), (x2, y2) = config(m)
    xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
    k = ym / xm
    if 1 / 2 - k * k <= 0:
        return None
    xp = sqrt(1 / (1 / 2 - k * k)); P = (xp, k * xp); Q = (-xp, -k * xp)
    pts = [(x1, y1), P, (x2, y2), Q]
    # area of the quadrilateral A P B Q (diagonals AB and PQ cross at M)
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4)))
def ratio(m):
    """S(APBQ) / S(OAB) by the shoelace formula."""
    (x1, y1), (x2, y2) = config(m)
    s1 = area(m)
    if s1 is None:
        return None
    s2 = 0.5 * abs(x1 * y2 - x2 * y1)
    return s1 / s2
rs = [r for r in (ratio(i / 1000) for i in range(-1413, 1414)) if r is not None]
check('T20(3) min ratio 2sqrt2 at m=0', isclose(min(rs), 2 * sqrt(2), rel_tol=1e-9) and isclose(ratio(0), 2 * sqrt(2)))
check('T20(3) ratio unbounded (no upper restriction on lambda)', ratio(1.414) > 50)
check('T20(3) ratio formula', all(isclose(ratio(m), 2 * (m * m + 2) / sqrt(2 - m * m), rel_tol=1e-9)
                                  for m in (0.3, -0.7, 1.1, 1.4)))
# lambda = 2sqrt2 works for every admissible l, any larger lambda fails at m = 0
check('T20(3) lambda <= 2sqrt2', all(r >= 2 * sqrt(2) - 1e-12 for r in rs) and ratio(0) < 2 * sqrt(2) + 1e-3)

bad = [n_ for n_, c_ in ok if not c_]
for n_, c_ in ok:
    print(('PASS ' if c_ else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
