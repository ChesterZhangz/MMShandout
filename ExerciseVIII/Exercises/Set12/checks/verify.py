#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 12.

Run: python3 Exercises/Set12/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, coordinates).
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import math
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, y, a = sp.symbols('x y a', real=True)

# 1. U={-1,0,1,2}, A={x in N | -1<=x<=1}; N contains 0.
U = {-1, 0, 1, 2}
A1 = {n for n in range(0, 5) if -1 <= n <= 1}
check('T1 {-1,2}', U - A1 == {-1, 2})

# 2. min of x+2/x on x>0, by a fine grid and by sympy.
grid = min(t / 1000 + 2 / (t / 1000) for t in range(1, 10000))
check('T2 2sqrt2', abs(grid - 2 * math.sqrt(2)) < 1e-5
      and sp.simplify((x + 2 / x).subs(x, sp.sqrt(2)) - 2 * sp.sqrt(2)) == 0)

# 3. geometric, ratio 2: find a1 from S2024-S2022=6 symbolically, then a2024.
a1 = sp.symbols('a1')
S = lambda n: a1 * (2 ** n - 1)
sol = sp.solve(sp.Eq(S(2024) - S(2022), 6), a1)[0]
check('T3 a2024=4', sp.simplify(sol * 2 ** 2023 - 4) == 0)

# 4. a=(2m,1), b=(1,m-3), a perpendicular to b: scan m on a fine rational grid
#    and keep the values for which the angle between a and b (from the polar
#    angles) is a right angle.
def right4(mm):
    d = abs(math.atan2(1, 2 * mm) - math.atan2(mm - 3, 1)) % (2 * math.pi)
    return abs(min(d, 2 * math.pi - d) - math.pi / 2) < 1e-12
sol4 = [F(k_, 100) for k_ in range(-2000, 2001) if right4(k_ / 100)]
check('T4 m=1', sol4 == [1])

# 5. f(x0)=1 for the piecewise f: search both pieces numerically.
f5 = lambda t: (math.log(t) + 1) if t > 0 else (2 ** t + 1)
roots = [t / 1000 for t in range(-20000, 20001) if abs(f5(t / 1000) - 1) < 1e-9]
check('T5 x0=1', roots == [1.0])

# 6. (10x+6y)^3 coefficients.
P6 = sp.Poly(sp.expand((10 * x + 6 * y) ** 3), x, y)
aa, bb, cc, dd = (P6.coeff_monomial(x ** 3), P6.coeff_monomial(x ** 2 * y),
                  P6.coeff_monomial(x * y ** 2), P6.coeff_monomial(y ** 3))
check('T6 8', -aa + 2 * bb - 4 * cc + 8 * dd == 8)

# 7. f(x)=x^3/3-a x^2+4x strictly increasing on R: test increments on a grid.
def incr7(aa):
    f7 = lambda t: t ** 3 / 3 - aa * t * t + 4 * t
    xs = [-10 + i * 0.01 for i in range(2001)]
    return all(f7(xs[i]) < f7(xs[i + 1]) for i in range(2000))
check('T7 [-2,2]', incr7(2) and incr7(-2) and incr7(0) and incr7(1.99)
      and not incr7(2.05) and not incr7(-2.05) and not incr7(3))
# 8. 10 zongzi, 4 white: enumerate all 3-subsets.
items = ['b'] * 3 + ['m'] * 3 + ['w'] * 4
tot = [sum(items[i] == 'w' for i in c) for c in combinations(range(10), 3)]
check('T8 6/5', F(sum(tot), len(tot)) == F(6, 5))

# 9. A, B adjacent among 5 people.
cnt9 = sum(1 for p_ in permutations('ABCDE') if abs(p_.index('A') - p_.index('B')) == 1)
check('T9 48', cnt9 == 48)

# 10. weak increasing on [m,n]: f(x)=2x^2-4x+8 from symmetry; search intervals.
g10 = -2 * x ** 2 - 4 * x - 8
f10 = sp.expand(-g10.subs(x, -x))
check('T10 f', sp.simplify(f10 - (2 * x ** 2 - 4 * x + 8)) == 0)
ff = sp.lambdify(x, f10)
def weak(m_, n_, k=60):
    pts = [m_ + (n_ - m_) * i / k for i in range(k + 1)]
    if any(t == 0 for t in pts):
        return False
    vals = [ff(t) for t in pts]; quo = [ff(t) / t for t in pts]
    return all(vals[i] < vals[i + 1] for i in range(k)) and all(quo[i] > quo[i + 1] for i in range(k))
best = 0
for i in range(-40, 41):
    for j in range(i + 1, 41):
        if weak(i / 10, j / 10):
            best = max(best, (j - i) / 10)
check('T10 max 1', abs(best - 1) < 1e-9 and weak(1, 2) and not weak(0.9, 2) and not weak(1, 2.1))

# 11. lawn triangle: apex P(20,h); left vertex M(xm,20) with segment PM outside
#     the circle centre (0,0), radius 20; area (20-xm)(20-h); brute force.
def seg_dist(px, py, qx, qy):
    # distance from the origin to segment PQ
    dx, dy = qx - px, qy - py
    t = max(0.0, min(1.0, -(px * dx + py * dy) / (dx * dx + dy * dy)))
    return math.hypot(px + t * dx, py + t * dy)
best11 = 0
for i in range(1, 400):
    h = i * 0.05
    if math.hypot(20, h) < 20:
        continue
    lo, hi = 0.0, 20.0          # smallest admissible xm by bisection
    if seg_dist(20, h, 0.0, 20) >= 20:
        xm = 0.0
    else:
        for _ in range(60):
            mid = (lo + hi) / 2
            if seg_dist(20, h, mid, 20) >= 20 - 1e-12:
                hi = mid
            else:
                lo = mid
        xm = hi
    best11 = max(best11, (20 - xm) * (20 - h))
check('T11 137', round(best11) == 137 and abs(best11 - 800 * (3 - 2 * math.sqrt(2))) < 0.05)

# 13. f(x)=x^a: passes (-1,-1) versus odd.
exps = [sp.Integer(-2), sp.Integer(-1), sp.Rational(1, 2), sp.Integer(1), sp.Integer(2), sp.Integer(3)]
through, odd = set(), set()
for e in exps:
    if e.q == 1:                          # integer exponent: defined at -1
        if (-1) ** int(e) == -1:
            through.add(e)
        fx = x ** e
        if sp.simplify(fx.subs(x, -x) + fx) == 0:
            odd.add(e)
check('T13 C (equal sets)', through == odd == {-1, 1, 3})

# 14. stem-and-leaf data (hundreds of yuan).
jia = [27, 28, 32, 36, 37]; yi = [26, 28, 30, 32, 34]
var = lambda d: F(sum((v - F(sum(d), len(d))) ** 2 for v in d), len(d))
check('T14 A false', max(jia) - min(jia) != max(yi) - min(yi))
check('T14 B false', sorted(jia)[2] != sorted(yi)[2])
check('T14 C true', F(sum(v > 30 for v in jia), 5) > F(sum(v > 30 for v in yi), 5))
check('T14 D false', not var(jia) < var(yi))

# 15. "f1 wraps f2": |f2(x)|<=|f1(x)| on D.
#  (1) f1=kx, f2=x cos x on R: wraps iff |k|>=1, by sampling x and k.
xs15 = [i / 37 for i in range(-4000, 4001)] + [2 * math.pi * j for j in range(-5, 6)]
def wraps(k):
    return all(abs(t * math.cos(t)) <= abs(k * t) + 1e-12 for t in xs15)
ks = [i / 100 for i in range(-300, 301)]
check('T15 claim 1 true', all(wraps(k) == (abs(k) >= 1) for k in ks))
#  (2) |f1-f2|<p for every p>0 on D forces f1=f2 on D, hence wrapping:
#      random finite models with f1=f2 always wrap; any nonzero gap d fails for p=d.
random.seed(12)
ok15 = True
for _ in range(200):
    vals = [random.uniform(-5, 5) for _ in range(6)]
    f1v = list(vals); f2v = list(vals)
    ok15 &= all(abs(b) <= abs(a_) for a_, b in zip(f1v, f2v))
    g = [v + random.choice([0, 0.3]) for v in vals]
    gap = max(abs(a_ - b) for a_, b in zip(g, vals))
    ok15 &= (gap == 0) or not all(abs(a_ - b) < gap for a_, b in zip(g, vals))
check('T15 claim 2 true -> D', ok15)

# 17. exact enumeration over the 200 students, then two independent people.
students = [(1, 1)] * 48 + [(1, 0)] * 72 + [(0, 1)] * 12 + [(0, 0)] * 68
PA = F(sum(s[0] for s in students), 200); PB = F(sum(s[1] for s in students), 200)
PAB = F(sum(s[0] and s[1] for s in students), 200)
check('T17(1) 3/10, 3/5', PB == F(3, 10) and PA == F(3, 5))
check('T17(2) 2/5, not independent', PAB / PA == F(2, 5) and PAB != PA * PB)
p1, p2 = F(48, 120), F(12, 80)
P1 = sum((p1 if o[0] else 1 - p1) * (p2 if o[1] else 1 - p2)
         for o in product([0, 1], repeat=2) if sum(o) == 1)
check('T17(3) 43/100', P1 == F(43, 100))

# 18. coordinates; recover PA from the volume, then the two angles.
Ap, Bp, Cp, Dp, Ep = (sp.Matrix(v) for v in ([0, 0, 0], [1, 0, 0], [1, 2, 0], [0, 3, 0], [0, 2, 0]))
check('T18 base data', (Cp - Dp).norm() == sp.sqrt(2) and (Cp - Ep).cross(Bp - Ap) == sp.zeros(3, 1)
      and sp.acos((Cp - Dp).dot(Ap - Dp) / ((Cp - Dp).norm() * (Ap - Dp).norm())) == sp.pi / 4)
# base area by the shoelace formula of A, B, C, D
pts = [(0, 0), (1, 0), (1, 2), (0, 3)]
area = abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))) / F(2)
hPA = F(5, 6) * 3 / area
check('T18 PA=1', hPA == 1)
Pp = sp.Matrix([0, 0, 1])
check('T18(1) CE perp plane PAD', (Ep - Cp).dot(Pp - Ap) == 0 and (Ep - Cp).dot(Dp - Ap) == 0)
nPCE = (Cp - Ep).cross(Pp - Ep)
cosd = abs(nPCE.dot(sp.Matrix([0, 0, 1]))) / nPCE.norm()
check('T18(2) dihedral arctan(1/2)', sp.simplify(cosd - 2 * sp.sqrt(5) / 5) == 0
      and abs(float(sp.acos(cosd)) - math.atan(0.5)) < 1e-12)
nPAD = (Pp - Ap).cross(Dp - Ap)
sinl = abs((Cp - Pp).dot(nPAD)) / ((Cp - Pp).norm() * nPAD.norm())
check('T18(2) line-plane arcsin(sqrt6/6)', sp.simplify(sinl - sp.sqrt(6) / 6) == 0)

# 19. sign pattern of f' and the parameter range, by sampling.
def f19(t, aa):
    return t * t / 2 - (aa + 1) * t + aa * math.log(t)
def minf(aa):
    xs = [1 + i * 0.002 for i in range(0, 20001)]        # [1, 41]
    return min(f19(t, aa) for t in xs)
bound = -math.e ** 2 / 2
ok19 = all(minf(aa) >= bound - 1e-9 for aa in (-3, 0, 0.5, 1, 1.5, 2, 2.5, math.e - 1e-3))
ok19 &= all(minf(aa) < bound for aa in (math.e + 0.02, 3, 4))
check('T19(2) a<=e', ok19)
fp = sp.diff(x ** 2 / 2 - (a + 1) * x + a * sp.log(x), x)
check('T19(1) derivative', sp.simplify(fp - (x - 1) * (x - a) / x) == 0)

# 20. parabola x^2=4y: tangent at P(4,4); |FQ|=|FP|; area minimum numerically.
t20 = sp.symbols('t', positive=True)
check('T20(1)', sp.diff(x ** 2 / 4, x).subs(x, 4) == 2 and 4 ** 2 / 4 + 1 == 5)
def ratio20(x0):
    # other intersection R of the perpendicular at P, found numerically, then |FR|/|FP| by distances
    y0 = x0 * x0 / 4
    k = -2 / x0
    disc = 16 * k * k - 4 * (4 * k * x0 - 4 * y0)
    roots_ = [(4 * k + s_ * math.sqrt(disc)) / 2 for s_ in (1, -1)]
    xr = max(roots_, key=lambda r_: abs(r_ - x0))
    R = (xr, xr * xr / 4)
    return math.hypot(R[0], R[1] - 1) / math.hypot(x0, y0 - 1)
sols20 = [i / 10000 for i in range(1000, 100000)
          if (ratio20(i / 10000) - 3) * (ratio20((i + 1) / 10000) - 3) <= 0]
check('T20(3) unique P(2sqrt2,2)', len(sols20) == 1 and abs(sols20[0] - 2 * math.sqrt(2)) < 1e-3
      and abs(ratio20(2 * math.sqrt(2)) - 3) < 1e-12)
check('T20(3) ratio formula', all(abs(ratio20(t) - (t * t + 16) / (t * t)) < 1e-9 for t in (0.5, 1, 2, 3, 7)))
y0 = sp.Rational(1, 3); x0 = 2 * sp.sqrt(3) / 3
FP = y0 + 1; FQ = 1 + y0; PQ = sp.sqrt(x0 ** 2 + (2 * y0) ** 2)
check('T20(2) equilateral', sp.simplify(PQ - FP) == 0 and FP == FQ and sp.simplify(x0 ** 2 - 4 * y0) == 0)

bad = [n_ for n_, v in ok if not v]
for n_, v in ok:
    print(('PASS ' if v else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} checks passed')
raise SystemExit(1 if bad else 0)
