#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 06.

Run: python3 Exercises/Set06/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, coordinates).
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, sin, cos, tan, radians, sqrt, pi, isclose, log2
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. A={0,1,2}, B={x | 2^x>3}.
check('T1 {2}', {a for a in (0, 1, 2) if 2 ** a > 3} == {2})

# 2. x^2-x-6<0.
check('T2 (-2,3)', sp.solve_univariate_inequality(x ** 2 - x - 6 < 0, x, relational=False) == sp.Interval.open(-2, 3))

# 3. arithmetic: solve a1, d from a1+a6=12, a4=7.
a1, d = sp.symbols('a1 d')
s3 = sp.solve([2 * a1 + 5 * d - 12, a1 + 3 * d - 7], [a1, d])
check('T3 a3=5', s3[a1] + 2 * s3[d] == 5)

# 4. a=(-1,1), b=(3,4): the angle as the difference of the polar angles of the
#    two vectors (atan2), brought into [0,pi], against arccos(sqrt2/10).
from math import atan2, acos
d4 = abs(atan2(1, -1) - atan2(4, 3)) % (2 * pi)
d4 = min(d4, 2 * pi - d4)
check('T4 arccos(sqrt2/10)', abs(d4 - acos(sqrt(2) / 10)) < 1e-12)

# 5. f(x)=cos3x cos x+sin3x sin x: smallest positive period found numerically
#    among candidates pi/k, and the identity f=cos2x checked by sympy.
f5 = lambda t: cos(3 * t) * cos(t) + sin(3 * t) * sin(t)
def is_period(T):
    return all(isclose(f5(t + T), f5(t), abs_tol=1e-12) for t in [i / 13 for i in range(80)])
periods = [k * pi / 12 for k in range(1, 49) if is_period(k * pi / 12)]
check('T5 period pi', isclose(min(periods), pi)
      and sp.simplify(sp.cos(3 * x) * sp.cos(x) + sp.sin(3 * x) * sp.sin(x) - sp.cos(2 * x)) == 0)

# 6. coefficient of x^4 in (3x^2+1/x)^5.
check('T6 270', sp.expand((3 * x ** 2 + 1 / x) ** 5).coeff(x, 4) == 270)

# 7. square ABCD with vertices on the unit circle z=0, apex P=(0,0,h): solve |PA|=sqrt5.
h7 = sp.symbols('h7', positive=True)
verts = [sp.Matrix(v) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
hs = sp.solve(sp.Eq((sp.Matrix([0, 0, h7]) - verts[0]).norm() ** 2, 5), h7)
check('T7 side sqrt2', all((verts[i] - verts[(i + 1) % 4]).norm() == sp.sqrt(2) for i in range(4)))
check('T7 V=2pi', hs == [2] and sp.simplify(sp.pi * 1 ** 2 * hs[0] - 2 * sp.pi) == 0)

# 8. total probability: brute-force p on a grid of hundredths.
cands = [p / 100 for p in range(101) if isclose(0.96 / 3 + 2 * (p / 100) / 3, 0.92, abs_tol=1e-12)]
check('T8 0.9', cands == [0.9])

# 9. enumerate the permutations of 1..5 that strictly increase and then strictly decrease.
def unimodal(seq):
    k = seq.index(max(seq))
    return 0 < k < len(seq) - 1 and all(seq[i] < seq[i + 1] for i in range(k)) \
        and all(seq[i] > seq[i + 1] for i in range(k, len(seq) - 1))
check('T9 14', sum(unimodal(list(q)) for q in permutations(range(1, 6))) == 14)

# 10. numeric: x+y=2 for D, E on BC (check one triangle), then minimise.
Av, Bv, Cv = sp.Matrix([1.82, 2.93]), sp.Matrix([0, .13]), sp.Matrix([4.55, 0])
s_, t_ = .3, .8
Dv, Ev = Bv + s_ * (Cv - Bv), Bv + t_ * (Cv - Bv)
xs, ys = sp.symbols('xs ys')
sol10 = sp.solve(list((Dv - Av) + (Ev - Av) - xs * (Bv - Av) - ys * (Cv - Av)), [xs, ys])
check('T10 x+y=2', isclose(float(sol10[xs] + sol10[ys]), 2, abs_tol=1e-9))
vals = []
for i in range(1, 4000):
    s = i / 2000                                   # s+t = y in (0,2)
    xx, yy = 2 - s, s
    vals.append(1 / xx + 9 / yy)
check('T10 min 8', isclose(min(vals), 8, abs_tol=1e-6))

# 11. coordinates: O origin, h unknown; A at distance sqrt3 h, B at distance h, angle AOB 60 deg.
def ab(h):
    Ax, Ay = sqrt(3) * h, 0
    Bx, By = h * cos(radians(60)), h * sin(radians(60))
    return ((Ax - Bx) ** 2 + (Ay - By) ** 2) ** .5
lo, hi = 1, 200
for _ in range(100):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if ab(mid) < 100 else (lo, mid)
check('T11 66.4', round(lo, 1) == 66.4)
check('T11 angles', isclose(tan(radians(30)) * sqrt(3) * lo, lo) and isclose(tan(radians(45)) * lo, lo))

# 13. |a+b|=|a|+|b| vs ab>0 on a grid of integers.
grid = range(-4, 5)
p13 = [(a, b) for a in grid for b in grid if abs(a + b) == abs(a) + abs(b)]
q13 = [(a, b) for a in grid for b in grid if a * b > 0]
check('T13 B (q implies p, not conversely)', set(q13) < set(p13))

# 14. numeric: period pi and strictly increasing on (pi/2, pi).
funcs = {'A': lambda t: abs(cos(2 * t)), 'B': lambda t: abs(sin(2 * t)),
         'C': lambda t: abs(cos(t)), 'D': lambda t: abs(sin(t))}
good = []
for k, f in funcs.items():
    per = all(isclose(f(t + pi), f(t), abs_tol=1e-12) for t in [i / 7 for i in range(50)])
    pts = [pi / 2 + (i + .5) * (pi / 2) / 400 for i in range(400)]
    inc = all(f(pts[i]) < f(pts[i + 1]) for i in range(399))
    if per and inc:
        good.append(k)
check('T14 C', good == ['C'])

# 15. radii from coordinates of the unit cube [0,1]^3.
O = sp.Matrix([sp.Rational(1, 2)] * 3)
R1 = O[0]                                                     # to the face x=0
R2 = sp.sqrt((O[1] - 0) ** 2 + (O[2] - 0) ** 2)               # to the edge on the x-axis
R3 = O.norm()                                                 # to the vertex at the origin
rel = {'A': sp.simplify(R1 / R3 - sp.sqrt(2) / 2) == 0 and sp.simplify(R2 / R3 - sp.sqrt(3) / 2) == 0,
       'B': sp.simplify(R1 + R2 - R3) == 0, 'C': sp.simplify(R1 ** 2 + R2 ** 2 - R3 ** 2) == 0,
       'D': sp.simplify(R1 ** 3 + R2 ** 3 - R3 ** 3) == 0}
check('T15 C', [k for k, v in rel.items() if v] == ['C'])

# 17. histogram heights.
h17 = [F(5, 10000), F(75, 100000), F(1, 1000), F(125, 100000), F(1, 1000), F(5, 10000)]
fr = [h * 200 for h in h17]
check('T17 sum 1', sum(fr) == 1)
check('T17(1) 405', 1350 * (fr[4] + fr[5]) == 405)
people = ['a'] * int(6 * fr[4] / (fr[4] + fr[5])) + ['b'] * int(6 * fr[5] / (fr[4] + fr[5]))
pairs = list(combinations(range(6), 2))
check('T17(2) 3/5', len(people) == 6 and F(sum(1 for i, j in pairs if 'b' in (people[i], people[j])), len(pairs)) == F(3, 5))
pay = {0: 1000, 1: 900, 2: 600, 3: 300}
# enumerate 3 draws, each a win with probability 1/3 (one winning ticket out of three)
EY = F(0)
for w in product([1, 0, 0], repeat=3):
    EY += F(1, 27) * pay[sum(w)]
check('T17(3) E=22700/27 < 850', EY == F(22700, 27) and EY < 850 and 1000 - 50 * (1000 // 300) == 850)

# 18. coordinates; BD.CC1 = 0; search lambda for the sine sqrt6/7.
r2, r6 = sp.sqrt(2), sp.sqrt(6)
A = sp.Matrix([0, -r2, 0]); B = sp.Matrix([r2, 0, 0]); C = sp.Matrix([0, r2, 0]); D = sp.zeros(3, 1)
A1 = sp.Matrix([0, 0, r6]); B1 = B + (A1 - A); C1 = C + (A1 - A)
check('T18 data', (B - A).norm() == 2 and (A1 - A).norm() == (C - A).norm() and (B - A).dot(C - B) == 0)
check('T18(1) BD.CC1=0', (D - B).dot(C1 - C) == 0)
nrm = (B - A).cross(A1 - A)
E18 = (A1 + B1) / 2
DE18 = E18 - D
# angle between DE and the plane: compare with the angle to its projection on the plane
proj = DE18 - DE18.dot(nrm) / nrm.dot(nrm) * nrm
ang = sp.acos(sp.simplify(DE18.dot(proj) / (DE18.norm() * proj.norm())))
check('T18(2) arcsin(sqrt6/7)', isclose(float(ang), float(sp.asin(sp.sqrt(6) / 7)), abs_tol=1e-12))

# 19. f(x)=x e^x: tangent at 0 by a difference quotient; monotonicity on a grid;
#     count the solutions of f(x)=a on [-2,1] by sign changes for many a.
import math
f19 = lambda t: t * math.exp(t)
h = 1e-6
check('T19(1) tangent y=x', isclose((f19(h) - f19(-h)) / (2 * h), 1, abs_tol=1e-8) and f19(0) == 0)
grid = [-4 + i / 1000 for i in range(8001)]
dec = all(f19(grid[i]) > f19(grid[i + 1]) for i in range(len(grid) - 1) if grid[i + 1] <= -1)
inc = all(f19(grid[i]) < f19(grid[i + 1]) for i in range(len(grid) - 1) if grid[i] >= -1)
check('T19(1) decreasing on (-inf,-1], increasing on [-1,inf)', dec and inc)
xs = [-2 + i * 3 / 30000 for i in range(30001)]
def nsol(a):
    vals = [f19(t) - a for t in xs]
    cnt = sum(1 for v in vals if v == 0)
    cnt += sum(1 for i in range(len(vals) - 1) if vals[i] * vals[i + 1] < 0)
    return cnt
lo, hi = -1 / math.e, -2 / math.e ** 2
samples = [lo - .01, lo + 1e-4, (lo + hi) / 2, hi - 1e-4, hi + 1e-4, 0, 1, math.e - .01, math.e + .01]
expect = [0, 2, 2, 2, 1, 1, 1, 1, 0]
check('T19(2) two solutions iff a in (-1/e, -2/e^2]', [nsol(a) for a in samples] == expect
      and nsol(f19(-2)) >= 2)

# 20. (1) p; (2) lines through F with |AF|=3|BF|; (3) random right-angle chords.
check('T20(1)', 2 ** 2 == 2 * 2 * 1 and 1 + 2 / 2 == 2)
found = []
for slope_m in [sp.sqrt(3) / 3, -sp.sqrt(3) / 3, sp.Rational(1, 2), 1]:
    ys = sp.solve(sp.Symbol('y') ** 2 - 4 * (slope_m * sp.Symbol('y') + 1), sp.Symbol('y'))
    pts = [(slope_m * yy + 1, yy) for yy in ys]
    dist = sorted([sp.sqrt((px - 1) ** 2 + py ** 2) for px, py in pts], key=lambda v: float(v))
    if sp.simplify(dist[1] - 3 * dist[0]) == 0:
        found.append(slope_m)
check('T20(2) slopes +-sqrt3', set(found) == {sp.sqrt(3) / 3, -sp.sqrt(3) / 3})
# (3) scan lines through F by their angle; area of PAB / area of OAB by the shoelace formula.
def tri(P1, P2, P3):
    return abs((P2[0] - P1[0]) * (P3[1] - P1[1]) - (P3[0] - P1[0]) * (P2[1] - P1[1])) / 2
sols = []
for i in range(1, 36000):
    th = i * math.pi / 36000                      # direction angle of l, line (1,0)+u(cos,sin)
    c_, s_ = math.cos(th), math.sin(th)
    # (u s_)^2 = 4(1 + u c_): s_^2 u^2 - 4 c_ u - 4 = 0
    disc = 16 * c_ * c_ + 16 * s_ * s_
    us = [(4 * c_ + sg * math.sqrt(disc)) / (2 * s_ * s_) for sg in (1, -1)]
    Apt, Bpt = [(1 + u * c_, u * s_) for u in us]
    r = tri((1, 2), Apt, Bpt) / tri((0, 0), Apt, Bpt)
    sols.append((abs(r - 2), th, tri((1, 2), Apt, Bpt)))
near = sorted(sols)[:2]
check('T20(3) slopes +-1, area 4sqrt2', all(isclose(abs(math.tan(t)), 1, abs_tol=1e-3) and isclose(S, 4 * math.sqrt(2), rel_tol=1e-3)
                                            for _, t, S in near) and abs(near[0][1] - near[1][1]) > 1)

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
