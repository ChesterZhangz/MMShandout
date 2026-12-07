#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 18.

Run: python3 Exercises/Set18/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
coordinates, numerical search).
"""
from fractions import Fraction as F
from itertools import combinations, product
import math
from math import comb, isclose, pi, sqrt
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t, a, s = sp.symbols('x t a s', real=True)

# 1. lattice points with |x|<=3, |y|<=4.
check('T1 63', len([(i, j) for i in range(-10, 11) for j in range(-10, 11) if abs(i) <= 3 and abs(j) <= 4]) == 63)

# 2. |x+a|+|x-2|<=|x-4| holds on all of [1,2] exactly for a in [-3,0]
#    (grid of x; a scanned on a fine grid around the endpoints).
xs = [1 + i / 400 for i in range(401)]
def holds(aa):
    return all(abs(xx + aa) + abs(xx - 2) <= abs(xx - 4) + 1e-12 for xx in xs)
grid = [k / 100 for k in range(-600, 301)]
good = [aa for aa in grid if holds(aa)]
check('T2 [-3,0]', isclose(min(good), -3) and isclose(max(good), 0) and all(holds(aa) for aa in (-3, -1.5, 0))
      and not holds(-3.001) and not holds(0.001))

# 3. a3, a7 are the stationary points of x^3-6x^2+6x-1 (either order).
roots = sp.solve(sp.diff(x ** 3 - 6 * x ** 2 + 6 * x - 1, x), x)
a5s = set()
for a3, a7 in ((roots[0], roots[1]), (roots[1], roots[0])):
    q2 = sp.sqrt(a7 / a3)          # q^2 > 0
    a5s.add(sp.nsimplify(sp.simplify(a3 * q2)))
check('T3 sqrt2', a5s == {sp.sqrt(2)})

# 4. nonzero z with |z-1|=1 and |conj(z)-i|=1.
X, Y = sp.symbols('X Y', real=True)
sol = sp.solve([(X - 1) ** 2 + Y ** 2 - 1, X ** 2 + (Y + 1) ** 2 - 1], [X, Y], dict=True)
nz = [d for d in sol if not (d[X] == 0 and d[Y] == 0)]
check('T4 Im z=-1', len(nz) == 1 and nz[0][Y] == -1)

# 5. tan(3x-pi/4) undefined exactly at x = k pi/3 + pi/4.
check('T5 domain', all(sp.simplify(sp.cos(3 * (k * sp.pi / 3 + sp.pi / 4) - sp.pi / 4)) == 0 for k in range(-4, 5))
      and all(abs(math.cos(3 * xx - pi / 4)) > 1e-9 for xx in [0.1 * i for i in range(-30, 30)]))

# 6. rational terms of (1+sqrt x)^12: exponent of x an integer.
u = sp.symbols('u', positive=True)
terms = sp.Poly(sp.expand((1 + u) ** 12), u).monoms()   # u = sqrt(x)
check('T6 7', sum(1 for (e,) in terms if e % 2 == 0) == 7)

# 7. frustum r=1, R=2, slant 3: volume by integrating the cross-sections.
h = sp.sqrt(3 ** 2 - (2 - 1) ** 2)
z = sp.symbols('z')
V7 = sp.integrate(sp.pi * (1 + (2 - 1) * z / h) ** 2, (z, 0, h))
check('T7 14sqrt2 pi/3', sp.simplify(V7 - 14 * sp.sqrt(2) * sp.pi / 3) == 0)

# 8. 2 white, 3 black, two draws: enumerate both schemes.
balls = ['w', 'w', 'b', 'b', 'b']
def var(outcomes):
    n = len(outcomes)
    m = F(sum(outcomes), n)
    return F(sum((o - m) ** 2 for o in outcomes), n)
with_rep = [(p == 'w') + (q == 'w') for p, q in product(balls, balls)]
without = [(balls[i] == 'w') + (balls[j] == 'w') for i in range(5) for j in range(5) if i != j]
check('T8 3/25', var(with_rep) - var(without) == F(3, 25)
      and F(sum(with_rep), 25) == F(sum(without), 20) == F(4, 5))

# 9. a2=-9, a7=1; count S_1..S_20 in [-20,20].
d9 = F(1 - (-9), 5); a1 = -9 - d9
S = [n * a1 + n * (n - 1) * d9 / 2 for n in range(1, 21)]
check('T9 6', sum(1 for v in S if -20 <= v <= 20) == 6)

# 10. A, B fixed on the unit circle with |AB|=sqrt3; C runs over the circle.
A10 = (math.cos(math.radians(210)), math.sin(math.radians(210)))
B10 = (math.cos(math.radians(330)), math.sin(math.radians(330)))
check('T10 |AB|', isclose(math.dist(A10, B10), sqrt(3)))
vals = []
for i in range(360000):
    th = 2 * pi * i / 360000
    C = (math.cos(th), math.sin(th))
    if min(math.dist(C, A10), math.dist(C, B10)) < 1e-6:
        continue
    vals.append((B10[0] - A10[0]) * (C[0] - A10[0]) + (B10[1] - A10[1]) * (C[1] - A10[1]))
check('T10 3/2-sqrt3', isclose(min(vals), 1.5 - sqrt(3), abs_tol=1e-8))

# 11. station O, A 2 km north, B 5 km at bearing N arcsin(4/5) E, M 1 km east.
th = math.asin(4 / 5)
A11, B11, M11 = (0, 2), (5 * math.sin(th), 5 * math.cos(th)), (1, 0)
ang = math.degrees(math.atan2(B11[1] - M11[1], B11[0] - M11[0]) - math.atan2(A11[1] - M11[1], A11[0] - M11[0]))
check('T11 71.6', round(abs(ang), 1) == 71.6)

# 13. a, b > 0: test each identity at random positive values; only A holds.
random.seed(18)
def always(f):
    return all(isclose(*f(random.uniform(.1, 9), random.uniform(.1, 9)), rel_tol=1e-9) for _ in range(200))
optC = lambda p, q: (p ** (2 / 3) * p ** (3 / 2), p)
optB = lambda p, q: ((p ** 0.5 * q ** (-1 / 3)) ** 6, p ** 3 * q ** 2)
optA = lambda p, q: (math.sqrt(p * p ** (1 / 3)), p ** (2 / 3))
optD = lambda p, q: (math.log2(p ** 3), math.log2(p) ** 3)
check('T13 A', [always(o) for o in (optA, optB, optC, optD)] == [True, False, False, False])

# 14. C1: centre (a,0), r 1; C2: centre (0,2), r 3.
def rel(aa):
    d = math.hypot(aa, 2)
    if d > 4 + 1e-12: return 'apart'
    if abs(d - 4) < 1e-12: return 'ext'
    if d > 2: return 'cut'
    if abs(d - 2) < 1e-12: return 'int'
    return 'in'
optA14 = any(rel(k / 1000) == 'int' for k in range(1, 20000))          # internal tangency for some a>0
optB14 = rel(4) == 'ext'
# C claims: common point <=> 0<a<2sqrt3; tested on a grid and at a=2sqrt3 (the circles touch there).
has_common = lambda aa: math.hypot(aa, 2) <= 4 + 1e-12
optC14 = all(has_common(aa) == (aa < 2 * sqrt(3)) for aa in [k / 1000 for k in range(1, 8000)] + [2 * sqrt(3)])
xx, yy = sp.symbols('xx yy')
c1 = xx ** 2 + yy ** 2 - 4 * xx + 4 - 1
c2 = xx ** 2 + yy ** 2 - 4 * yy - 5
pts = sp.solve([c1, c2], [xx, yy], dict=True)
optD14 = len(pts) == 2 and all(sp.simplify(p_[xx] - p_[yy] - 2) == 0 for p_ in pts)
check('T14 D', [optA14, optB14, optC14, optD14] == [False, False, False, True] and rel(2 * sqrt(3)) == 'ext')

# 15. y=sin x on [a,b]: M-m by dense sampling.
def osc(lo, L):
    pts_ = [math.sin(lo + L * i / 2000) for i in range(2001)]
    return max(pts_) - min(pts_)
lows = [i * 2 * pi / 300 for i in range(300)]
# A: M-m=1 forces b-a>=pi/3 (pi/6 too short), and pi/3 is reached.
optA15 = any(osc(lo, pi / 6) >= 1 - 1e-9 for lo in lows)
reach = isclose(osc(-pi / 6, pi / 3), 1, abs_tol=1e-9)
# B: b-a>pi gives M-m>1.
optB15 = all(osc(lo, L) > 1 + 1e-9 for lo in lows for L in (pi + 0.01, pi + 0.3, 4.5, 6.0))
# C: b-a=pi/2 need not give M-m=1.
optC15 = all(isclose(osc(lo, pi / 2), 1, abs_tol=1e-6) for lo in lows)
# D: M=1, m=0 need not give b-a=pi ([0,pi/2]).
optD15 = not (isclose(osc(0, pi / 2), 1, abs_tol=1e-9))
check('T15 B', [optA15, optB15, optC15, optD15] == [False, True, False, False] and reach)

# 17. data of the charging piles.
xs17 = list(range(1, 8)); ys17 = [F(13, 10), F(32, 10), F(57, 10), F(90, 10), F(133, 10), F(188, 10), F(257, 10)]
ybar = sum(ys17) / 7
check('T17 mean 11', ybar == 11)
above = [yv > ybar for yv in ys17]
pairs = list(combinations(range(7), 2))
check('T17(1) 4/7', F(sum(1 for i, j in pairs if above[i] != above[j]), len(pairs)) == F(4, 7))
ts = [xv * xv for xv in xs17]
def reg(us, vs):
    ub, vb = F(sum(us), len(us)), F(sum(vs), len(vs))
    sxy = sum((p - ub) * (q - vb) for p, q in zip(us, vs)); sxx = sum((p - ub) ** 2 for p in us)
    syy = sum((q - vb) ** 2 for q in vs)
    return sxy / sxx, vb - sxy / sxx * ub, float(sxy) / math.sqrt(float(sxx * syy)), ub, sxx, sxy
b1, a1_, r1, _, sxx1, sxy1 = reg(xs17, ys17)
b2, a2_, r2, tbar, sxx2, sxy2 = reg(ts, ys17)
check('T17 model1 4x-5', (b1, a1_) == (4, -5) and (sxx1, sxy1) == (28, 112))
check('T17 model2 0.5t+1', (b2, a2_) == (F(1, 2), 1) and (tbar, sxx2, sxy2) == (20, 1876, 938))
check('T17 r', round(r1, 2) == 0.98 and r2 > 0.999 and r2 > r1)
check('T17(3) 27, 33', b1 * 8 + a1_ == 27 and b2 * 64 + a2_ == 33)
res1 = sum((yv - (b1 * xv + a1_)) ** 2 for xv, yv in zip(xs17, ys17))
res2 = sum((yv - (b2 * tv + a2_)) ** 2 for tv, yv in zip(ts, ys17))
check('T17 model2 fits better', res2 < res1 and ys17[-1] - (b1 * 7 + a1_) == F(27, 10) and ys17[-1] - (b2 * 49 + a2_) == F(2, 10))

# 18. folded figure: O origin, AC on the x-axis, plane PAC is y=0, plane ABC is z=0.
A18 = sp.Matrix([-1, 0, 0]); C18 = sp.Matrix([1, 0, 0])
P18 = A18 + sp.sqrt(3) * sp.Matrix([sp.cos(sp.pi / 6), 0, sp.sin(sp.pi / 6)])   # AP = AC cos30
B18 = A18 + 1 * sp.Matrix([sp.cos(sp.pi / 3), -sp.sin(sp.pi / 3), 0])          # AB = 1, angle BAC = 60
D18 = (A18 + P18) / 2; O18 = (A18 + C18) / 2
check('T18 data', sp.simplify((P18 - A18).dot(P18 - C18)) == 0 and sp.simplify((B18 - C18).norm() ** 2 - 3) == 0
      and sp.simplify((B18 - A18).dot(B18 - C18)) == 0)
BD = D18 - B18
check('T18(1) pi/3', sp.simplify(sp.asin(abs(BD[1]) / BD.norm()) - sp.pi / 3) == 0)
nPBC = (B18 - P18).cross(C18 - P18)
check('T18(2) DO parallel', sp.simplify(nPBC.dot(O18 - D18)) == 0)
vol = lambda p, q, r_, w: abs(sp.Matrix.hstack(q - p, r_ - p, w - p).det()) / 6
check('T18(2) 1/8', sp.simplify(vol(D18, P18, B18, C18) - sp.Rational(1, 8)) == 0)

# 19. f = e^x sin x - a x.
f19 = sp.exp(x) * sp.sin(x) - a * x
fp = sp.diff(f19, x)
tang = sp.expand(fp.subs({a: 0, x: sp.pi}) * (x - sp.pi) + f19.subs({a: 0, x: sp.pi}))
check('T19(1) tangent', sp.simplify(tang - (-sp.exp(sp.pi) * x + sp.pi * sp.exp(sp.pi))) == 0)
fpn = sp.lambdify((x, a), fp, 'math')
def n_ext(aa, N=20000):
    vals_ = [fpn(pi * i / N, aa) for i in range(1, N)]
    return sum(1 for p, q in zip(vals_, vals_[1:]) if p * q < 0)
e2 = math.exp(pi / 2)
check('T19(2) (1, e^{pi/2})', [n_ext(v) for v in (0.5, 1.0, 1.01, 2.0, 4.0, e2 - 1e-3, e2 + 1e-3, e2 + 0.1, -20.0, -24.0, -30.0)]
      == [1, 1, 2, 2, 2, 2, 0, 0, 1, 0, 0])
# a = e^{pi/2}: g(x) = e^x(sin x + cos x) has its maximum e^{pi/2} on [0, pi] at pi/2 only, so f' <= 0, no sign change.
g19 = sp.exp(x) * (sp.sin(x) + sp.cos(x))
check('T19(2) a=e^{pi/2} excluded', sp.solve(sp.diff(g19, x), x) == [sp.pi / 2] or sp.pi / 2 in sp.solve(sp.diff(g19, x), x))
check('T19(2) a=1 excluded', sp.simplify(g19.subs(x, 0) - 1) == 0 and n_ext(1.0) == 1)

# 20. x^2/t + y^2 = 1.
check('T20(1) t=4', sp.solve(sp.Eq((t - 1) / t, sp.Rational(3, 4)), t) == [4])
A20 = (4 * sp.sqrt(2) / 3, sp.Rational(1, 3))
F1, F2 = (-sp.sqrt(3), 0), (sp.sqrt(3), 0)
u1 = sp.Matrix([F1[0] - A20[0], F1[1] - A20[1]]); u2 = sp.Matrix([F2[0] - A20[0], F2[1] - A20[1]])
check('T20(2) A', sp.simplify(A20[0] ** 2 / 4 + A20[1] ** 2 - 1) == 0
      and sp.simplify(u1.dot(u2) / (u1.norm() * u2.norm()) - sp.Rational(1, 2)) == 0)
def prod_DM_DN(tt, kk):
    # intersections of y = k(x+1) with x^2/t + y^2 = 1, numerically
    A_ = 1 / tt + kk * kk; B_ = 2 * kk * kk; C_ = kk * kk - 1
    disc = math.sqrt(B_ * B_ - 4 * A_ * C_)
    xs_ = [(-B_ + disc) / (2 * A_), (-B_ - disc) / (2 * A_)]
    return math.prod(math.hypot(xv + 1, kk * (xv + 1)) for xv in xs_)
ks = [sg * 10 ** (e / 50) for e in range(-200, 201) for sg in (1, -1)]
def all_below_2(tt):
    return all(prod_DM_DN(tt, kk) < 2 for kk in ks)
check('T20(3) (1,3]', all(all_below_2(tt) for tt in (1.01, 2, 2.9, 3)) and not all_below_2(3.01) and not all_below_2(3.5))
check('T20(3) sup t-1', isclose(max(prod_DM_DN(3, kk) for kk in ks), 2, rel_tol=1e-6))

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
