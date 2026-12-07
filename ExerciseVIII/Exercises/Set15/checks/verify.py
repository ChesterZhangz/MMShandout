#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 15.

Run: python3 Exercises/Set15/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
coordinates, numerical search).
"""
from fractions import Fraction as F
from itertools import combinations, product
import math
from math import comb, isclose, sqrt, sin, cos, pi, log, exp
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. M={0,1,2}, N={x | ax=1}, M ⊇ N: scan rational a=p/q.
M = {F(0), F(1), F(2)}
good = set()
for p_ in range(-24, 25):
    for q in range(1, 25):
        a = F(p_, q)
        N = set() if a == 0 else {1 / a}
        if N <= M:
            good.add(a)
check('T1 {0,1/2,1}', good == {F(0), F(1, 2), F(1)})

# 2. (m+1)x^2-2(m+1)x+3>0 for all real x: test m on a grid by the minimum
#    over x (sympy), then the endpoints.
def holds2(m):
    f = (m + 1) * x ** 2 - 2 * (m + 1) * x + 3
    if m + 1 == 0:
        return True                      # constant 3
    if m + 1 < 0:
        return False                     # opens downwards
    xm = 1                               # vertex of (m+1)(x-1)^2+2-m
    return f.subs(x, xm) > 0 and all(f.subs(x, t) > 0 for t in (-5, 0, 3, 10))
grid = [F(k, 20) for k in range(-80, 81)]
sol2 = [m for m in grid if holds2(m)]
check('T2 [-1,2)', min(sol2) == -1 and max(sol2) == F(39, 20) and not holds2(F(2)) and not holds2(F(-21, 20)))

# 3. S_n=5/2-1/2^n: a_n=S_n-S_{n-1} with S_0=0 computed exactly; compare with
#    the piecewise answer, and check the original data of the source (a_1=2,
#    a_n=2^-n for n>=2 gives these partial sums).
Sn = lambda n: F(5, 2) - F(1, 2 ** n) if n >= 1 else F(0)
a3 = [Sn(n) - Sn(n - 1) for n in range(1, 40)]
check('T3 a1=2', a3[0] == 2 and a3[0] != F(1, 2))
check('T3 a_n=1/2^n (n>=2)', all(a3[n - 1] == F(1, 2 ** n) for n in range(2, 40)))
check('T3 source data', all(sum([F(2)] + [F(1, 2 ** k) for k in range(2, n + 1)]) == Sn(n) for n in range(1, 30)))

# 4. (1,2) ∥ (2,k).
k = sp.symbols('k')
check('T4 k=4', sp.solve(sp.Matrix([[1, 2], [2, k]]).det(), k) == [4])

# 5. f=sin x+cos x on [0, pi]: dense sampling.
ys = [sin(t) + cos(t) for t in [i * pi / 40000 for i in range(40001)]]
check('T5 [-1,√2]', isclose(min(ys), -1, abs_tol=1e-12) and isclose(max(ys), sqrt(2), abs_tol=1e-8))

# 6. X~N(100, s^2) with P(80<X<120)=3/4: solve for s by bisection, then
#    1600*P(X>=120).
Phi = lambda z: 0.5 * (1 + math.erf(z / sqrt(2)))
lo, hi = 1.0, 100.0
for _ in range(200):
    s = (lo + hi) / 2
    if Phi(20 / s) - Phi(-20 / s) > 0.75:
        lo = s
    else:
        hi = s
check('T6 200', isclose(1600 * (1 - Phi(20 / s)), 200, abs_tol=1e-6))

# 7. Circle (x-1)^2+(y+1)^2=r^2, M(3,1): minimum chord through M, scan
#    the directions, with r=2√6.
r = 2 * sqrt(6)
cx, cy, mx, my = 1, -1, 3, 1
chords = []
for i in range(3600):
    th = i * pi / 3600
    ux, uy = cos(th), sin(th)
    d = abs((mx - cx) * uy - (my - cy) * ux)    # distance from C to the line
    chords.append(2 * sqrt(r * r - d * d))
check('T7 r=2√6', (mx - cx) ** 2 + (my - cy) ** 2 < r * r and isclose(min(chords), 8, abs_tol=1e-6))

# 8. distribution (1,2,3; 1/2,m,n), E=5/3: solve, then D via E[X^2]-E^2.
mm, nn = sp.symbols('m n')
sol = sp.solve([sp.Rational(1, 2) + mm + nn - 1, sp.Rational(1, 2) + 2 * mm + 3 * nn - sp.Rational(5, 3)], [mm, nn])
probs = [sp.Rational(1, 2), sol[mm], sol[nn]]
EX = sum(v * p_ for v, p_ in zip((1, 2, 3), probs))
EX2 = sum(v * v * p_ for v, p_ in zip((1, 2, 3), probs))
check('T8 m,n', (sol[mm], sol[nn]) == (sp.Rational(1, 3), sp.Rational(1, 6)) and all(p_ >= 0 for p_ in probs))
check('T8 D=5/9', sp.simplify(EX2 - EX ** 2 - sp.Rational(5, 9)) == 0)

# 9. |z-2|=|z+2i|: scan a grid of points, keep those satisfying the
#    relation up to rounding, minimise the distance to 1+3i; also an exact
#    parametrisation of the solution set found by sympy.
X, Y = sp.symbols('X Y', real=True)
rel = sp.expand((X - 2) ** 2 + Y ** 2 - (X ** 2 + (Y + 2) ** 2))
check('T9 bisector x+y=0', sp.simplify(rel + 4 * (X + Y)) == 0)
best9 = min(abs(complex(t, -t) - complex(1, 3)) for t in [i / 10000 for i in range(-50000, 50001)])
check('T9 2√2', isclose(best9, 2 * sqrt(2), abs_tol=1e-7))
zmin = complex(-1, 1)
check('T9 attained at -1+i', isclose(abs(zmin - 2), abs(zmin + 2j)) and isclose(abs(zmin - (1 + 3j)), 2 * sqrt(2)))

# 10. B(n,p) with np=30, np(1-p)=20; argmax of the exact pmf.
pp = F(1, 3); n10 = 90
check('T10 n,p', n10 * pp == 30 and n10 * pp * (1 - pp) == 20)
pmf = [comb(n10, kk) * pp ** kk * (1 - pp) ** (n10 - kk) for kk in range(n10 + 1)]
best = max(range(n10 + 1), key=lambda kk: pmf[kk])
check('T10 k=30', best == 30 and pmf[30] > pmf[29] and pmf[30] > pmf[31] and sum(pmf) == 1)

# 11. simulate the motion: arc of radius 2 from A(2,0) at pi/2 rad/s, then
#     the lower arc of radius 1 about (-1,0) from B at pi/3 rad/s; find the
#     first time the ordinate reaches -1/2 by stepping and bisection.
def pos(t):
    if t <= 2:
        a_ = pi / 2 * t
        return 2 * cos(a_), 2 * sin(a_)
    a_ = pi + pi / 3 * (t - 2)
    return -1 + cos(a_), sin(a_)
check('T11 path ends', isclose(pos(2)[0], -2) and isclose(pos(5)[0], 0, abs_tol=1e-12) and isclose(pos(5)[1], 0, abs_tol=1e-12))
check('T11 lower arc', all(pos(2 + i * 0.001)[1] <= 1e-12 for i in range(3001)))
tt = None
for i in range(500000):
    t0, t1 = i * 1e-5, (i + 1) * 1e-5
    if pos(t0)[1] > -0.5 >= pos(t1)[1]:
        lo_, hi_ = t0, t1
        for _ in range(60):
            mid = (lo_ + hi_) / 2
            if pos(mid)[1] > -0.5:
                lo_ = mid
            else:
                hi_ = mid
        tt = hi_
        break
check('T11 t=5/2', tt is not None and isclose(tt, 2.5, abs_tol=1e-9))
check('T11 source answer (piecewise y)', all(isclose(pos(t)[1], 2 * sin(pi / 2 * t) if t <= 2 else sin(pi / 3 * (t - 2) + pi), abs_tol=1e-12)
                                          for t in [i * 0.01 for i in range(501)]))

# 13. X=0,1 with 1/2 each; Y=aX+b, E[Y]=3, D[Y]=1: all (a,b), then the options.
a13, b13 = sp.symbols('a b', real=True)
EXb = sp.Rational(1, 2); DXb = sp.Rational(1, 4)
sols13 = sp.solve([a13 * EXb + b13 - 3, a13 ** 2 * DXb - 1], [a13, b13], dict=True)
pairs = {(s_[a13], s_[b13]) for s_ in sols13}
check('T13 two solutions', pairs == {(2, 2), (-2, 4)})
opt = {'A': lambda a_, b_: a_ + 2 * b_ == 6, 'B': lambda a_, b_: (a_, b_) == (4, 1),
       'C': lambda a_, b_: (a_, b_) == (2, 2), 'D': lambda a_, b_: a_ * b_ == 4}
always = [L for L, f in opt.items() if all(f(*pr) for pr in pairs)]
check('T13 A', always == ['A'])

# 14. f'(x)=0.3(x+1.75)(x-0.45)(x-2.5) as drawn: sign pattern -,+,-,+ and
#     f'(0)>0; option D (coordinates as drawn) has extrema min, max, min at
#     the zeros and rises through x=0; option B has its maximum left of 0.
fp = lambda t: 0.3 * (t + 1.75) * (t - 0.45) * (t - 2.5)
signs = [fp(t) > 0 for t in (-2, -1, 1, 3)]
check("T14 f' pattern", signs == [False, True, False, True] and fp(0) > 0)
def extrema(pts):
    ys_ = [p_[1] for p_ in pts]
    return [(pts[i][0], 'max' if ys_[i] > ys_[i - 1] else 'min') for i in range(1, len(pts) - 1)
            if (ys_[i] - ys_[i - 1]) * (ys_[i + 1] - ys_[i]) < 0]
optD = [(-2.4, -.5), (-1.75, -1.1), (-.75, 0), (.45, 1.1), (1.5, 0), (2.5, -1.1), (3.1, -.5)]
optB = [(-2.4, 0), (-1.85, -.3), (-1, .08), (-.15, .3), (.45, 0), (1.4, -1.25), (2.35, -1.8), (2.9, -.9), (3.15, 0), (3.35, .65)]
optA = [(-2.4, .22), (-1.9, .34), (-1.15, .02), (-.35, -.22), (.1, 0), (1.2, 1.25), (2.2, 1.8), (2.85, 1), (3.25, 0), (3.35, -.45)]
optC = [(-2.4, .65), (-1.8, 1.1), (-1.25, .75), (-.65, 0), (.35, -.55), (1.55, 0), (2.7, 1.1), (3.25, .65)]
check('T14 D matches', [e[1] for e in extrema(optD)] == ['min', 'max', 'min']
      and [e[0] for e in extrema(optD)] == [-1.75, .45, 2.5])
check('T14 B max left of O', [e[1] for e in extrema(optB)] == ['min', 'max', 'min'] and extrema(optB)[1][0] < 0)
check('T14 A, C wrong order', [e[1] for e in extrema(optA)][0] == 'max' and [e[1] for e in extrema(optC)][0] == 'max')

# 15. unit cube, A origin; plane A1BD through (1,0,0),(0,1,0),(0,0,1).
B15, D15, A1 = sp.Matrix([1, 0, 0]), sp.Matrix([0, 1, 0]), sp.Matrix([0, 0, 1])
nrm = (B15 - A1).cross(D15 - A1)
inplane = lambda P: nrm.dot(sp.Matrix(P) - A1) == 0
check('T15 A not', not inplane([F(1, 2)] * 3))
check('T15 B yes', inplane([1, -1, 1]))
check('T15 C not sufficient', not inplane([1, 0, 1]))          # x+y=1, z=1: B1
check('T15 D not sufficient', not inplane([1, 1, 1]))          # x=y=z=1: C1
check('T15 criterion', all(inplane([a_, b_, 1 - a_ - b_]) for a_ in range(-3, 4) for b_ in range(-3, 4)))

# 17. (1) all 4-subsets of 10 questions (5 G, 5 H); (2)(3) enumerate the
#     right/wrong outcomes of the four answers in each order.
qs = ['H'] * 5 + ['G'] * 5
sets = list(combinations(range(10), 4))
check('T17(1) 41/42', F(sum(1 for c in sets if any(qs[i] == 'G' for i in c)), len(sets)) == F(41, 42))
pr = {'H': F(3, 5), 'G': F(1, 3)}; pt = {'H': 2, 'G': 3}
def score_dist(order):
    dist = {}
    for outcome in product((True, False), repeat=4):
        prob, score, alive = F(1), 0, True
        for q, right in zip(order, outcome):
            if not alive:
                continue                       # unanswered: outcome irrelevant
            prob *= pr[q] if right else 1 - pr[q]
            if right:
                score += pt[q]
            else:
                alive = False
        # each unanswered question contributes a factor 1 over its two cases
        unanswered = 4 - (outcome.index(False) + 1 if False in outcome else 4)
        prob /= 2 ** unanswered
        dist[score] = dist.get(score, 0) + prob
    return dist
dX = score_dist('HHGG'); dY = score_dist('GGHH')
EXs = sum(k_ * v for k_, v in dX.items()); EYs = sum(k_ * v for k_, v in dY.items())
check('T17(2) dist', dX == {0: F(2, 5), 2: F(6, 25), 4: F(6, 25), 7: F(2, 25), 10: F(1, 25)})
check('T17(2) E=12/5', EXs == F(12, 5))
check('T17(3) dist', dY == {0: F(2, 3), 3: F(2, 9), 6: F(2, 45), 8: F(2, 75), 10: F(1, 25)})
check('T17(3) E=116/75 < 12/5', EYs == F(116, 75) and EYs < EXs)

# 18. coordinates: O origin, A(-2,0,0), B(2,0,0), P on the circle with
#     angle BOP=120°, A1(-2,0,h); solve for h from the line-plane angle.
h = sp.symbols('h', positive=True)
A18, B18 = sp.Matrix([-2, 0, 0]), sp.Matrix([2, 0, 0])
P18 = sp.Matrix([2 * sp.cos(sp.Rational(2, 3) * sp.pi), 2 * sp.sin(sp.Rational(2, 3) * sp.pi), 0])
A1_ = sp.Matrix([-2, 0, h])
check('T18 angle BOP', sp.simplify(B18.dot(P18) / (2 * 2) - sp.cos(sp.Rational(2, 3) * sp.pi)) == 0)
check('T18(1) BP ⊥ plane', sp.simplify((B18 - P18).dot(P18 - A18)) == 0 and sp.simplify((B18 - P18).dot(A1_ - A18)) == 0)
n18 = (P18 - A18).cross(A1_ - A18)
d18 = B18 - A1_
sin_angle = sp.Abs(n18.dot(d18)) / (n18.norm() * d18.norm())
hs = sp.solve(sp.Eq(sp.simplify(sin_angle ** 2), sp.Rational(1, 4)), h)
check('T18(2) h=4√2', hs == [4 * sp.sqrt(2)])
check('T18(2) S=16√2π', sp.simplify(2 * sp.pi * 2 * hs[0] - 16 * sp.sqrt(2) * sp.pi) == 0)

# 19. f=(ln x+1)/√x: derivative sign, and the solvability on (1,e^2).
f19 = (sp.log(x) + 1) / sp.sqrt(x)
d19 = sp.simplify(sp.diff(f19, x))
check("T19(1) f'", sp.simplify(d19 - (1 - sp.log(x)) / (2 * x * sp.sqrt(x))) == 0)
check('T19(1) max at e', sp.simplify(f19.subs(x, sp.E) - 2 * sp.sqrt(sp.E) / sp.E) == 0
      and d19.subs(x, 2) > 0 and d19.subs(x, 3) < 0)
f19n = sp.lambdify(x, f19, 'math')
xs = [1 + (exp(2) - 1) * i / 200000 for i in range(1, 200000)]   # open interval
vals = [f19n(t) for t in xs]
check('T19(2) inf 1 not attained', min(vals) > 1 and isclose(min(vals), 1, abs_tol=1e-4)
      and isclose(f19n(exp(2)), 3 / math.e) and 3 / math.e > 1)
solvable = lambda a_: any(log(t) + 1 <= a_ * sqrt(t) for t in xs)
check('T19(2) a>1', not solvable(1.0) and solvable(1.001) and solvable(5))

# 20. (1) a=2, e=c/a=1/2: c=1, b^2=a^2-c^2.
check('T20(1) b=√3', sp.sqrt(4 - (sp.Rational(1, 2) * 2) ** 2) == sp.sqrt(3))
#     (2) b=√3: for the line through A with direction angle th, the two
#     intersections are A+t1 u, A+t2 u (t1>0>t2).  AM=2NA means M=A+t u,
#     N=A+s u with t=-2s, i.e. t1=-2 t2 or t2=-2 t1.  Find all th in (0,pi)
#     by sign changes and bisection; the x-axis (th=0) is tested separately.
def ts(th, bb=sqrt(3)):
    ux, uy = cos(th), sin(th)
    A_ = ux * ux / 4 + uy * uy / (bb * bb); B_ = 2 * ux / 4; C_ = 1 / 4 - 1
    dd = sqrt(B_ * B_ - 4 * A_ * C_)
    return (-B_ + dd) / (2 * A_), (-B_ - dd) / (2 * A_)
def g20(th):
    t1, t2 = ts(th)
    return (t1 + 2 * t2) * (t2 + 2 * t1)
roots = []
grid20 = [i * pi / 7200 for i in range(1, 7200)]
for u0, u1 in zip(grid20, grid20[1:]):
    if g20(u0) == 0 or g20(u0) * g20(u1) < 0:
        lo_, hi_ = u0, u1
        for _ in range(80):
            mid = (lo_ + hi_) / 2
            if g20(lo_) * g20(mid) <= 0:
                hi_ = mid
            else:
                lo_ = mid
        roots.append(lo_)
slopes = sorted(math.tan(th) for th in roots)
check('T20(2) slopes ±√5/2', len(slopes) == 2 and isclose(slopes[0], -sqrt(5) / 2, abs_tol=1e-9)
      and isclose(slopes[1], sqrt(5) / 2, abs_tol=1e-9))
t1x, t2x = ts(0.0)
check('T20(2) x-axis excluded', not isclose(t1x, -2 * t2x) and not isclose(t2x, -2 * t1x))
#     (3) for b on a grid: the set of values of OM·ON over all lines through
#     A (direction angle th in [0,pi), the x-axis included); a line with
#     OM·ON=-1 exists iff -1 lies between the minimum and the maximum
#     (the value depends continuously on th).
def dot_values(bb):
    out = []
    for i in range(0, 3600):
        th = i * pi / 3600
        t1, t2 = ts(th, bb)
        p1 = (1 + t1 * cos(th), t1 * sin(th)); p2 = (1 + t2 * cos(th), t2 * sin(th))
        out.append(p1[0] * p2[0] + p1[1] * p2[1])
    return out
def exists20(bb):
    v = dot_values(bb)
    return min(v) <= -1 + 1e-12 and max(v) >= -1 - 1e-12
bc = 2 * sqrt(6) / 3
check('T20(3) range (0,2√6/3]', all(exists20(bb) == (bb <= bc) for bb in [0.04 * i for i in range(1, 50)]))
check('T20(3) endpoint', exists20(bc) and not exists20(bc + 1e-3))
check('T20(3) max = 1-3b^2/4 (vertical line)', all(isclose(max(dot_values(bb)), 1 - 3 * bb * bb / 4, abs_tol=1e-9)
                                                   for bb in (0.5, 1.0, 1.5)))

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
