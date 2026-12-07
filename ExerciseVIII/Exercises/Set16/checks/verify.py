#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 16.

Run: python3 Exercises/Set16/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem by a route
different from the written solution where one is available (enumeration,
coordinates, numerical search, exact sympy algebra).
"""
from fractions import Fraction as F
from itertools import combinations, permutations
import math
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, y, t, k, a = sp.symbols('x y t k a', real=True)

# 1. A = {x, x^2}, 1 in A: try every candidate and keep those giving a
#    two-element set containing 1.
cands = set(sp.solve(x - 1, x)) | set(sp.solve(x ** 2 - 1, x))
good = [c for c in cands if len({c, c ** 2}) == 2 and 1 in {c, c ** 2}]
check('T1 x=-1', good == [-1])

# 2. z + 2/z = 0: solve over C directly, then substitute back.
z = sp.symbols('z')
sols = sp.solve(z + 2 / z, z)
check('T2 z=±sqrt2 i', set(sols) == {sp.sqrt(2) * sp.I, -sp.sqrt(2) * sp.I}
      and all(sp.simplify(s + 2 / s) == 0 for s in sols))

# 3. sin t - cos t = 1/2, t in (0, pi): solve numerically on a fine grid.
roots = []
N = 200000
prev = None
for i in range(1, N):
    th = math.pi * i / N
    v = math.sin(th) - math.cos(th) - 0.5
    if prev is not None and prev * v <= 0:
        roots.append(th)
    prev = v
check('T3 single root', len(roots) == 1)
th = roots[0]
check('T3 sin+cos = sqrt7/2', abs(math.sin(th) + math.cos(th) - math.sqrt(7) / 2) < 1e-4)

# 4. a, b, c in arithmetic progression; distance from P(-1,0) to ax+by+c=0.
#    Random search over (a, b) with c = 2b - a, plus the exact maximiser.
random.seed(4)
best4 = 0.0
for _ in range(200000):
    aa, bb = random.uniform(-1, 1), random.uniform(-1, 1)
    if aa * aa + bb * bb < 1e-12:
        continue
    cc = 2 * bb - aa
    best4 = max(best4, abs(-aa + cc) / math.hypot(aa, bb))
check('T4 sup = 2sqrt2 (search)', abs(best4 - 2 * math.sqrt(2)) < 1e-3 and best4 <= 2 * math.sqrt(2) + 1e-12)
check('T4 attained at (1,-1,-3)', abs(abs(-1 + (-3)) / math.hypot(1, -1) - 2 * math.sqrt(2)) < 1e-12 and (-1) - 1 == (-3) - (-1))

# 5. A sin(w x + phi): max 2 at x0, min -2 at x0 + 2pi, (0,1), 0 < phi < pi/2.
A_, w = 2, sp.Rational(1, 2)                      # half period 2pi
phis = [p for p in sp.solve(sp.Eq(2 * sp.sin(t), 1), t) if 0 < p < sp.pi / 2]
check('T5 phi=pi/6', phis == [sp.pi / 6])
f5 = lambda u: 2 * sp.sin(w * u + phis[0])
x0 = sp.solve(sp.Eq(w * t + phis[0], sp.pi / 2), t)[0]
check('T5 x0>0 first max, min at x0+2pi', x0 > 0 and f5(x0) == 2 and sp.simplify(f5(x0 + 2 * sp.pi)) == -2
      and sp.simplify(f5(0)) == 1)
check('T5 f(pi/3)=sqrt3', sp.simplify(f5(sp.pi / 3) - sp.sqrt(3)) == 0)

# 6. (1-2/x)^6: the term with the largest binomial coefficient.
terms = [sp.binomial(6, r) * (-2 / x) ** r for r in range(7)]
rmax = max(range(7), key=lambda r: sp.binomial(6, r))
check('T6 unique max r=3', [sp.binomial(6, r) for r in range(7)].count(sp.binomial(6, 3)) == 1 and rmax == 3)
check('T6 term -160/x^3', sp.simplify(terms[3] + 160 / x ** 3) == 0)
coefs = [sp.binomial(6, r) * (-2) ** r for r in range(7)]
check('T6 largest coefficient is a different term (240/x^4)', max(coefs) == 240 and coefs.index(240) == 4)

# 7. cube of side 2; angle between lines A1C1 and DE, E midpoint of D1C1.
A1 = sp.Matrix([0, 0, 2]); C1 = sp.Matrix([2, 2, 2]); D = sp.Matrix([0, 2, 0]); D1 = sp.Matrix([0, 2, 2])
E = (D1 + C1) / 2
u, v = C1 - A1, E - D
cosang = sp.Abs(u.dot(v)) / (u.norm() * v.norm())
check('T7 arccos(sqrt10/10)', sp.simplify(cosang - sp.sqrt(10) / 10) == 0)
check('T7 skew', sp.Matrix.hstack(u, v, D - A1).det() != 0)

# 8. |PF| + |PQ| with P on y^2=4x, Q on (x-4)^2+(y-1)^2=1: numerical minimum.
best = 1e9
for i in range(-4000, 4001):
    yy = i / 500
    P = (yy * yy / 4, yy)
    dPF = math.hypot(P[0] - 1, P[1])
    dPM = math.hypot(P[0] - 4, P[1] - 1)
    best = min(best, dPF + dPM - 1)           # nearest point of the circle
check('T8 min=4', abs(best - 4) < 1e-4)
check('T8 circle radius 1 centre (4,1)', sp.expand((x - 4) ** 2 + (y - 1) ** 2 - 1) == sp.expand(x ** 2 + y ** 2 - 8 * x - 2 * y + 16))

# 9. two groups (20: mean 8 var 4; 30: mean 6 var 3): build actual data sets
#    with these statistics and compute the pooled variance directly.
def group(n, mean, var):
    # n/2 values at mean - s, n/2 at mean + s gives the mean and the variance
    s = math.sqrt(var)
    return [mean - s] * (n // 2) + [mean + s] * (n // 2)
g1, g2 = group(20, 8, 4), group(30, 6, 3)
allv = g1 + g2
mu = sum(allv) / 50
var = sum((q - mu) ** 2 for q in allv) / 50
check('T9 group stats', abs(sum(g1) / 20 - 8) < 1e-12 and abs(sum((q - 8) ** 2 for q in g1) / 20 - 4) < 1e-12)
check('T9 pooled variance 4.36', abs(var - 4.36) < 1e-9 and abs(mu - 6.8) < 1e-12)

# 10. three-digit even numbers with distinct digits from 0..5.
cnt = sum(1 for p in permutations(range(6), 3) if p[0] != 0 and p[2] % 2 == 0)
check('T10 52', cnt == 52)

# 11. two vertical walls at 120 deg, height 3, shadow widths 1.5 and 1:
#     search the direction of the shadow of the top of the common edge.
best = None
for i in range(1, 120000):
    al = math.radians(120) * i / 120000           # angle from wall 1
    for L in (1.5 / math.sin(al),):
        q = L * math.sin(math.radians(120) - al)
        if best is None or abs(q - 1) < best[0]:
            best = (abs(q - 1), L)
L = best[1]
h = math.degrees(math.atan(3 / L))
check('T11 shadow length sqrt(7/3)', abs(L - math.sqrt(7 / 3)) < 1e-4)
check('T11 63.0 deg', round(h, 1) == 63.0)

# 13. negations: decide each proposition numerically / by enumeration.
grid = [i / 100 for i in range(-1000, 1001)]
pA = all(q * q - q + 1 > 0 for q in grid)                       # forall, true
pB = any(q * q + 2 * q + 2 <= 0 for q in grid)                  # exists, false
pC = all(n * n >= n for n in range(-1000, 1001))                # forall Z, true
pD = any(q + 1 / q <= 2 for q in [i / 100 for i in range(1, 1001)])  # exists, true
neg_true = [not pA, not pB, not pC, not pD]
check('T13 only B has a true negation', neg_true == [False, True, False, False])
check('T13 B false exactly', sp.solve_univariate_inequality(x ** 2 + 2 * x + 2 <= 0, x, relational=False) == sp.EmptySet)

# 14. AQI readings of the 20 days (as drawn): judge the four statements.
aqi = [140, 133, 64, 26, 39, 34, 58, 66, 92, 130, 166, 140, 206, 235, 280, 122, 162, 74, 26, 39]
srt = sorted(aqi)
med = (srt[9] + srt[10]) / 2
optC = 150 < med < 160                                   # "slightly above 150"
optB = all(aqi[i + 1] < aqi[i] for i in range(3, 10))    # quality better = AQI falls, days 4..11
optA = F(sum(1 for v in aqi if v <= 50), 20) == F(1, 4)
optD = (max(aqi[:10]) - min(aqi[:10])) > (max(aqi[10:]) - min(aqi[10:]))
check('T14 only A true', [optA, optB, optC, optD] == [True, False, False, False])
# robustness: shift every reading by up to +-8 (reading error) and re-judge.
robust = True
for trial in range(2000):
    noisy = [v + random.uniform(-8, 8) for v in aqi]
    s_ = sorted(noisy); m_ = (s_[9] + s_[10]) / 2
    res = [sum(1 for v in noisy if v <= 50) == 5, all(noisy[i + 1] < noisy[i] for i in range(3, 10)),
           150 < m_ < 160,
           (max(noisy[:10]) - min(noisy[:10])) > (max(noisy[10:]) - min(noisy[10:]))]
    robust &= res == [True, False, False, False]
check('T14 robust to reading errors of 8', robust)

# 15. hyperbola x^2/4 - y^2/5 = 1, P on the right branch: incentre by
#     coordinates (weighted by opposite sides), then the four statements.
F1, F2 = (-3.0, 0.0), (3.0, 0.0)
xs_I, diffs, ratios, areas = [], [], [], []
for s in [0.05 * j for j in range(1, 200)] + [-0.3, -1.7, -4.0]:
    Px, Py = 2 * math.cosh(s), math.sqrt(5) * math.sinh(s)
    a1 = math.hypot(F2[0] - Px, F2[1] - Py)        # side opposite F1 = |PF2|
    a2 = math.hypot(F1[0] - Px, F1[1] - Py)        # side opposite F2 = |PF1|
    a3 = 6.0                                        # side opposite P
    Ix = (a1 * F1[0] + a2 * F2[0] + a3 * Px) / (a1 + a2 + a3)
    Iy = (a1 * F1[1] + a2 * F2[1] + a3 * Py) / (a1 + a2 + a3)
    tri = lambda p, q, r: abs((q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1])) / 2
    S1 = tri((Ix, Iy), (Px, Py), F1); S2 = tri((Ix, Iy), (Px, Py), F2); S3 = tri((Ix, Iy), F1, F2)
    xs_I.append(Ix); diffs.append(S1 - S2); ratios.append((S1 - S2) / S3); areas.append(tri((Px, Py), F1, F2))
check('T15 A false (x_I constant 2)', max(abs(q - 2) for q in xs_I) < 1e-9)
check('T15 B false (difference varies)', max(diffs) - min(diffs) > 0.5)
check('T15 C true (ratio 2/3)', max(abs(q - 2 / 3) for q in ratios) < 1e-9)
check('T15 D false (areas approach 0, never 0)', min(areas) < 0.4 and min(areas) > 0)

# 17. table: ages [20,30) ... [60,70], counts and supporters.
cnt17 = [30, 75, 105, 60, 30]; sup = [24, 66, 90, 42, 18]; mids = [25, 35, 45, 55, 65]
check('T17(1) stratified 7', F(105, 300) * 20 == 7)
check('T17(1) mean 44.5', F(sum(c * m_ for c, m_ in zip(cnt17, mids)), 300) == F(89, 2))
s_hi, s_lo = sup[3] + sup[4], sum(sup[:3])          # 60, 180
people = [(age >= 50, i < sup[g]) for g, age in enumerate([20, 30, 40, 50, 60]) for i in range(cnt17[g])]
nA = sum(1 for b50, s in people if s); nAB = sum(1 for b50, s in people if s and b50)
nAc = sum(1 for b50, s in people if not s); nAcB = sum(1 for b50, s in people if not s and b50)
check('T17(2) P(B|A)=1/4, P(B|notA)=1/2', F(nAB, nA) == F(1, 4) and F(nAcB, nAc) == F(1, 2))
a_, b_ = s_hi, cnt17[3] + cnt17[4] - s_hi           # >=50: support, not
c_, d_ = s_lo, sum(cnt17[:3]) - s_lo                # <50: support, not
n_ = a_ + b_ + c_ + d_
chi2 = F(n_ * (a_ * d_ - b_ * c_) ** 2, (a_ + b_) * (c_ + d_) * (a_ + c_) * (b_ + d_))
check('T17(3) table', (a_, b_, c_, d_) == (60, 30, 180, 30))
check('T17(3) chi2=100/7>3.841', chi2 == F(100, 7) and float(chi2) > 3.841)

# 18. square ABCD side 2, plane PAD perpendicular to the base, PA=PD,
#     volume 4/3: height, then the dihedral angle P-BD-A by the angle between
#     the perpendiculars to BD in the two half-planes.
h18 = sp.Rational(4, 3) * 3 / 4
check('T18 height 1', h18 == 1)
A = sp.Matrix([1, 0, 0]); Dd = sp.Matrix([-1, 0, 0]); B = sp.Matrix([1, 2, 0]); P = sp.Matrix([0, 0, h18])
e = (B - Dd) / (B - Dd).norm()
def perp(Q):
    w_ = Q - Dd
    return w_ - w_.dot(e) * e
u_, v_ = perp(P), perp(A)
ang = sp.acos(sp.simplify(u_.dot(v_) / (u_.norm() * v_.norm())))
check('T18(2) arctan sqrt2', abs(float(ang) - math.atan(math.sqrt(2))) < 1e-12)
check('T18(1) AB perp PD', (B - A).dot(Dd - P) == 0)
check('T18 PA=PD', (P - A).norm() == (P - Dd).norm())

# 19. f = (x+3)/(x+1): (1) f(x) >= x+1; (2) normal at (1,2) is y=2x; no common
#     point with a e^x iff a > 2/e.
f19 = (x + 3) / (x + 1)
sol = sp.solve_univariate_inequality(f19 >= x + 1, x, relational=False, domain=sp.S.Reals)
check('T19(1)', sol == sp.Union(sp.Interval(-sp.oo, -2), sp.Interval.Lopen(-1, 1)))
slope = sp.diff(f19, x).subs(x, 1)
check('T19(2) tangent slope -1/2, point (1,2)', slope == sp.Rational(-1, 2) and f19.subs(x, 1) == 2)
normal = 2 + (-1 / slope) * (x - 1)
check('T19(2) normal y=2x', sp.expand(normal - 2 * x) == 0)
def meets(aa):
    g = lambda q: aa * math.exp(q) - 2 * q
    qs = [i / 100 for i in range(-3000, 1500)]
    vals = [g(q) for q in qs]
    return any(v1 == 0 or v1 * v2 < 0 for v1, v2 in zip(vals, vals[1:])) or min(vals) <= 1e-12
check('T19(2) boundary 2/e', not meets(2 / math.e + 1e-3) and meets(2 / math.e - 1e-3)
      and meets(0.0) and meets(-1.0) and not meets(5.0))

# 20. y^2 = 2px with M(2,y0), |MF| = 4.
p = sp.symbols('p', positive=True)
p20 = sp.solve(sp.Eq(2 + p / 2, 4), p)[0]
check('T20(1) p=4', p20 == 4)
# (2) focal chord with midpoint ordinate 2: scan slopes.
def mid_y(kk):
    # y^2 = 8x, x = y/kk + 2: y^2 - (8/kk) y - 16 = 0
    return 4 / kk
check('T20(2) slope 2', abs(mid_y(2) - 2) < 1e-12 and all(abs(mid_y(kk) - 2) > 1e-9 for kk in [0.5, 1, 3, -2]))
yy = sp.solve(y ** 2 - 4 * y - 16, y)
check('T20(2) chord exists', len(yy) == 2 and sp.simplify((yy[0] + yy[1]) / 2 - 2) == 0)
# (3) 1/|PA| + 1/|PB| = lam/|PF| for many slopes, numerically.
lams = []
for kk in [0.3, 0.7, 1, 1.5, 2, 3.7, -0.4, -2.5, 10]:
    # intersections of y = kk(x-2) with y^2 = 8x
    qa, qb, qc = kk * kk, -(4 * kk * kk + 8), 4 * kk * kk
    disc = math.sqrt(qb * qb - 4 * qa * qc)
    xs2 = [(-qb - disc) / (2 * qa), (-qb + disc) / (2 * qa)]
    pts = [(q, kk * (q - 2)) for q in xs2]
    Pp = (-2.0, kk * (-4))
    dA = math.hypot(pts[0][0] - Pp[0], pts[0][1] - Pp[1])
    dB = math.hypot(pts[1][0] - Pp[0], pts[1][1] - Pp[1])
    dF = math.hypot(2 - Pp[0], 0 - Pp[1])
    lams.append(dF * (1 / dA + 1 / dB))
check('T20(3) lambda=2 for every slope', max(abs(q - 2) for q in lams) < 1e-9)

bad = [n for n, c in ok if not c]
for n, c in ok:
    print(('PASS ' if c else 'FAIL ') + n)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
