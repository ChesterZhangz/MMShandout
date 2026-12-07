#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 02.

Run: python3 Exercises/Set02/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, coordinates).
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, isclose, sqrt, sin, cos, pi, hypot
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t, k, m = sp.symbols('x t k m', real=True)
xs, ys = sp.symbols('xs ys', real=True)
random.seed(2)

# 1. A={x | |x|<3}, B = domain of sqrt(2-x).
A1 = sp.Interval.open(-3, 3)
B1 = sp.solve_univariate_inequality(2 - x >= 0, x, relational=False)
check('T1 (-oo,3)', sp.Union(A1, B1) == sp.Interval.open(-sp.oo, 3))

# 2. 1/x > 1.
check('T2 (0,1)', sp.solve_univariate_inequality(1 / x > 1, x, relational=False) == sp.Interval.open(0, 1))

# 3. positive geometric sequences scaled so that a5^2+2a6a8+a9^2=100.
good = True
for _ in range(50):
    a1, q = random.uniform(.1, 3), random.uniform(.2, 2)
    a = [a1 * q ** i for i in range(10)]          # a[n-1] = a_n
    E = a[4] ** 2 + 2 * a[5] * a[7] + a[8] ** 2
    s = sqrt(100 / E)                              # scaling a1 scales E by s^2
    good &= isclose(s * (a[4] + a[8]), 10, rel_tol=1e-12)
check('T3 10', good)

# 4. z = 1/(1-i), |conj z|.
z4 = 1 / (1 - sp.I)
check('T4 sqrt2/2', sp.simplify(sp.Abs(sp.conjugate(z4)) - sp.sqrt(2) / 2) == 0)

# 5. odd f on R with f(x)=e^x-1 for x<=0: sample the extended function.
import math
def f5(u):
    return math.exp(u) - 1 if u <= 0 else -(math.exp(-u) - 1)
vals5 = [f5(i / 100) for i in range(-3000, 3001)]
check('T5 (-1,1)', all(-1 < v < 1 for v in vals5) and min(vals5) < -0.999 and max(vals5) > 0.999
      and all(isclose(f5(-u), -f5(u), abs_tol=1e-15) for u in (0.3, 1.7, 5.0)))

# 6. coefficient sum 1024 fixes n; constant term of (x^3+x^-2)^n.
n6 = [n for n in range(1, 20) if sum(comb(n, r) for r in range(n + 1)) == 1024]
expr = sp.expand((x ** 3 + x ** -2) ** n6[0])
const = sum(term for term in expr.as_ordered_terms() if term.free_symbols == set())
check('T6 210', n6 == [10] and const == 210)

# 7. x^2 = a y, a>0: P with distance 6 to directrix y=-a/4 and 4 to the x-axis.
foci = set()
for y0 in (4, -4):
    for av in sp.solve(sp.Abs(y0 + sp.Symbol('a', positive=True) / 4) - 6, sp.Symbol('a', positive=True)):
        if av > 0 and y0 * av >= 0:               # x0^2 = a*y0 must be >= 0
            foci.add((0, av / 4))
check('T7 (0,2)', foci == {(0, 2)})

# 8. three coins: X=1 if at least one head.
outs = list(product((0, 1), repeat=3))
X = [1 if sum(o) > 0 else 0 for o in outs]
EX = F(sum(X), 8)
DX = sum((F(v) - EX) ** 2 for v in X) / 8
check('T8 7/64', DX == F(7, 64))

# 9. tasks: jia needs 2 people, yi and bing one each, chosen from 6.
assign = set()
for p in permutations(range(6), 4):
    assign.add((frozenset(p[:2]), p[2], p[3]))
check('T9 180', len(assign) == 180)

# 10. min over lambda of |BC - lambda BA| for several shapes of the triangle.
good = True
for c in (0.5, 1, 3, 7):
    Ax, Ay, Bx, By = 0, 0, c, 0
    Cx, Cy = -2, 2 * sqrt(3)                       # |AC|=4, projection on AB = -2
    best = min(hypot(Cx - Bx - lam * (Ax - Bx), Cy - By - lam * (Ay - By))
               for lam in [i / 2000 for i in range(-40000, 40001)])
    good &= isclose(best, 2 * sqrt(3), abs_tol=2e-3)
check('T10 2sqrt3', good)

# 11. corridor: the device of length L passes iff L <= min over theta of the
#     critical length; minimum found on a grid.
def crit(th):
    return (3 * (sin(th) + cos(th)) - 1) / (sin(th) * cos(th))
mn = min(crit(i * (pi / 2) / 20000) for i in range(1, 20000))
check('T11 6sqrt2-2', isclose(mn, 6 * sqrt(2) - 2, abs_tol=1e-6))

# 13. A={x | x^2-3x+2<=0}, B={x | x>1}: test each statement on a fine grid of
#     rationals (endpoints included), and test the proposed negation in D by truth values.
A13 = sp.solve_univariate_inequality(x ** 2 - 3 * x + 2 <= 0, x, relational=False)
B13 = sp.Interval.open(1, sp.oo)
grid = [F(i, 8) for i in range(-40, 81)]
inA = [g for g in grid if A13.contains(sp.Rational(g.numerator, g.denominator))]
inB = [g for g in grid if B13.contains(sp.Rational(g.numerator, g.denominator))]
optA = any(g not in inB for g in inA)                          # exists x in A, x not in B
optB = A13.is_subset(B13)                                      # A subset of B
optC = all(g in inA for g in inB)                              # for all x in B, x in A
P = all(g in inB for g in inA)                                 # for all x in A, x in B
Dform = all(g not in inB for g in inA)                         # for all x in A, x not in B
optD = (Dform != P)              # a negation must have the opposite truth value
check('T13 A', (optA, optB, optC, optD) == (True, False, False, False) and optA == (not P))

# 14. on random finite probability spaces: A,B independent iff A, not-B independent.
good = True
for _ in range(2000):
    w = [random.randint(0, 3) for _ in range(4)]   # weights of AB, A~B, ~AB, ~A~B
    if sum(w) == 0:
        continue
    T = sum(w)
    pAB, pAnB = F(w[0], T), F(w[1], T)
    pA, pB = pAB + pAnB, F(w[0] + w[2], T)
    good &= ((pAB == pA * pB) == (pAnB == pA * (1 - pB)))
check('T14 C (equivalent)', good)

# 15. hyperbola x^2/4 - y^2/12 = 1.
F1, F2 = (-4.0, 0.0), (4.0, 0.0)
def pt(s, branch):                                 # x = +-2 cosh s, y = 2 sqrt3 sinh s
    from math import cosh, sinh
    return (branch * 2 * cosh(s), 2 * sqrt(3) * sinh(s))
pf2 = set()
for branch in (1, -1):
    for i in range(-40000, 40001):
        P = pt(i / 10000, branch)
        if abs(hypot(P[0] - F1[0], P[1] - F1[1]) - 3) < 2e-4:
            pf2.add(round(hypot(P[0] - F2[0], P[1] - F2[1]), 2))
check('T15 A false (only 7)', pf2 == {7.0})
asy = sp.solve(sp.Eq(xs ** 2 / 4 - ys ** 2 / 12, 0), ys)          # asymptotes y = +-sqrt3 x
dists = {sp.simplify(sp.Line(sp.Point(0, 0), sp.Point(1, ay.subs(xs, 1))).distance(sp.Point(4, 0))) for ay in asy}
check('T15 B false (2sqrt3)', dists == {2 * sp.sqrt(3)})
sols = sp.solve([xs ** 2 / 4 - ys ** 2 / 12 - 1, xs ** 2 + ys ** 2 - 16], [xs, ys])
areas = {sp.nsimplify(4 * abs(s[1])) for s in sols}  # (1/2)*|F1F2|*|y|
check('T15 C false (area 12)', areas == {12})
def common_points(kk):
    if kk is None:                                 # x = 4
        return len(sp.solve(sp.Eq(16 / 4 - ys ** 2 / 12, 1), ys))
    return len(set(sp.solve(sp.Eq(xs ** 2 / 4 - (kk * (xs - 4)) ** 2 / 12, 1), xs)))
counts = [common_points(kk) for kk in [None, sp.sqrt(3), -sp.sqrt(3), 0, 1, 2, -5, sp.Rational(1, 7), 100]]
check('T15 D true (exactly the two asymptote-parallel lines)', counts == [2, 1, 1, 2, 2, 2, 2, 2, 2])

# 17. enumerate ordered draws of 2 from {d,d,g,g,g}.
balls = ['d1', 'd2', 'g1', 'g2', 'g3']
draws = list(permutations(balls, 2))
PB = F(sum(1 for d in draws if d[1][0] == 'g'), len(draws))
dist = {}
for d in draws:
    Xv = sum(1 for b in d if b[0] == 'd')
    dist[Xv] = dist.get(Xv, 0) + F(1, len(draws))
EXv = sum(v * p for v, p in dist.items())
check('T17(1) 3/5', PB == F(3, 5))
check('T17(2)', dist == {0: F(3, 10), 1: F(3, 5), 2: F(1, 10)} and EXv == F(4, 5))

# 18. cone: base radius from AE=4, slant AD=4; ABC equilateral inscribed.
r = 2
h = sp.sqrt(4 ** 2 - r ** 2)
O = sp.Matrix([0, 0, 0]); D = sp.Matrix([0, 0, h]); Pp = D / sp.sqrt(6)
ang = sp.Rational(7, 5)                            # any position of A on the circle
A = sp.Matrix([r * sp.cos(ang), r * sp.sin(ang), 0])
Bq = sp.Matrix([r * sp.cos(ang + 2 * sp.pi / 3), r * sp.sin(ang + 2 * sp.pi / 3), 0])
Cq = sp.Matrix([r * sp.cos(ang + 4 * sp.pi / 3), r * sp.sin(ang + 4 * sp.pi / 3), 0])
E = -A
check('T18(1) PA.PB=PA.PC=0', sp.simplify((A - Pp).dot(Bq - Pp)) == 0 and sp.simplify((A - Pp).dot(Cq - Pp)) == 0)
# distance from B to plane PCE by the volume (Gram determinant), then sin = d/|PB|
M = sp.Matrix.hstack(Cq - Pp, E - Pp, Bq - Pp)
vol6 = abs(sp.simplify(M.det()))
area2 = sp.sqrt(sp.simplify((Cq - Pp).cross(E - Pp).dot((Cq - Pp).cross(E - Pp))))
dB = vol6 / area2
sin18 = sp.simplify(dB / sp.sqrt((Bq - Pp).dot(Bq - Pp)))
from math import asin, acos
# angle between PB and plane PCE, from the angle with the normal (complement)
nrm = (Cq - Pp).cross(E - Pp); vPB = Bq - Pp
ang_normal = acos(abs(float(nrm.dot(vPB))) / (float(sp.sqrt(nrm.dot(nrm))) * float(sp.sqrt(vPB.dot(vPB)))))
check('T18(2) angle arcsin(sqrt5/5)', abs(float(sin18) - sqrt(5) / 5) < 1e-12
      and isclose(pi / 2 - ang_normal, asin(sqrt(5) / 5), abs_tol=1e-12))

# 19. f(x)=x^3-3x^2.
f19 = x ** 3 - 3 * x ** 2
d19 = sp.diff(f19, x)
signs = [(xv, sp.sign(d19.subs(x, xv))) for xv in (-1, sp.Rational(1, 2), 1, sp.Rational(3, 2), 3)]
check('T19(1) intervals', [s for _, s in signs] == [1, -1, -1, -1, 1] and d19.subs(x, 0) == 0 and d19.subs(x, 2) == 0)
def tangents_through(px, py):
    """distinct tangent lines (slope, intercept) of y=f19 through (px,py), numerically."""
    poly = sp.Poly(sp.expand(f19.subs(x, t) + d19.subs(x, t) * (px - t) - py), t)
    roots = [complex(rt) for rt in sp.Poly(poly, t).nroots()]
    lines = set()
    for rt in roots:
        if abs(rt.imag) < 1e-9:
            tv = rt.real
            sl = float(d19.subs(x, tv)); ic = float(f19.subs(x, tv)) - sl * tv
            lines.add((round(sl, 6), round(ic, 6)))
    return lines
check('T19(1) tangents through P: y=0 and y=9x-27', tangents_through(3, 0) == {(0.0, 0.0), (9.0, -27.0)})
good = True
for i in range(-300, 600):
    mv = i / 100 + 0.005
    three = len(tangents_through(mv, 0)) == 3
    pred = (mv < 0) or (0 < mv < 1 / 3) or (mv > 3)
    good &= (three == pred)
check('T19(2) (-oo,0)U(0,1/3)U(3,+oo)', good and len(tangents_through(0, 0)) == 2
      and len(tangents_through(F(1, 3), 0)) == 2 and len(tangents_through(3, 0)) == 2)

# 20. hyperbola x^2 - y^2/3 = 1.
check('T20(1) e=2', isclose(sqrt(1 + 3) / 1, 2))
from math import cosh, sinh
sums = []
for i in range(-30000, 30001):
    s = i / 10000
    X0, Y0 = cosh(s), sqrt(3) * sinh(s)
    sums.append(abs(sqrt(3) * X0 - Y0) / 2 + abs(sqrt(3) * X0 + Y0) / 2)
check('T20(2) min |PM|+|PN| = sqrt3 > sqrt2', isclose(min(sums), sqrt(3), abs_tol=1e-9) and min(sums) > sqrt(2))
vals = []
for i in range(1, 4000):
    for sgn in (1, -1):
        kk = sgn * (i / 100)
        a2, b2, c2 = 3 - kk * kk, 4 * kk * kk, -4 * kk * kk - 3     # (3-k^2)x^2+4k^2x-4k^2-3=0
        if abs(a2) < 1e-12:
            continue
        disc = b2 * b2 - 4 * a2 * c2
        if disc <= 0:
            continue
        r1 = (-b2 + sqrt(disc)) / (2 * a2); r2 = (-b2 - sqrt(disc)) / (2 * a2)
        if r1 >= 1 and r2 >= 1:                    # both on the right branch
            vals.append(r1 * r2 + kk * kk * (r1 - 2) * (r2 - 2))
            if not kk * kk > 3:
                vals.append(None)
vals_ok = None not in vals and all(v < -5 for v in vals) and max(vals) > -5.02 and min(vals) < -100
vertical = 2 * 2 - 3 * 3                           # P(2,3), Q(2,-3)
check('T20(3) (-oo,-5]', vals_ok and vertical == -5)

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
