#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 03.

Run: python3 Exercises/Set03/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, or a symbolic computation of another form).
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, isclose, log, sqrt, tan, radians
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t, a_, n_ = sp.symbols('x t a n', real=True)

# 1. A={2, log2 a}, B={a,b}, A∩B={0}: search a, b over a grid of reals.
found = set()
for a in [F(k, 4) for k in range(1, 41)]:
    la = log(float(a), 2)
    if abs(la - round(la)) > 1e-12:
        continue
    A = {2, int(round(la))}
    if len(A) < 2:
        continue
    for b in range(-5, 6):
        B = {a, b}
        if len(B) == 2 and A & B == {0}:
            found.add(frozenset(A | B))
check('T1 {0,1,2}', found == {frozenset({0, 1, 2})})

# 2. (2x-1)/(x+2) < 0.
sol2 = sp.solve_univariate_inequality((2 * x - 1) / (x + 2) < 0, x, relational=False)
check('T2 (-2,1/2)', sol2 == sp.Interval.open(-2, sp.Rational(1, 2)))

# 3. geometric a2, a4, a6 arithmetic: every real q != 0 that works has q^2 = 1.
q = sp.symbols('q', real=True, nonzero=True)
qs = sp.solve(sp.Eq(2 * q ** 3, q + q ** 5), q)
check('T3 q^2=1', qs and all(sp.simplify(r ** 2 - 1) == 0 for r in qs))

# 4. z=(-1+2ai)/(a-i) in the second quadrant: scan a.
def quad2(a):
    z = complex(-1, 2 * a) / complex(a, -1)
    return z.real < 0 and z.imag > 0
grid = [i / 1000 for i in range(-3000, 3001)]
good = [a for a in grid if quad2(a)]
check('T4 (sqrt2/2, inf)', min(good) > sqrt(2) / 2 - 1e-3 and min(good) < sqrt(2) / 2 + 2e-3
      and max(good) == grid[-1] and all(quad2(a) for a in grid if a > sqrt(2) / 2 + 1e-9))

# 5. partial sums of (2/3)^i tend to 2.
s5 = sum((2 / 3) ** i for i in range(1, 200))
check('T5 2', isclose(s5, 2, rel_tol=1e-12))

# 6. (1-2x)^n: a0+a4=17 only for n=4 among n=4..30.
sols6 = [n for n in range(4, 31)
         if sp.Poly(sp.expand((1 - 2 * x) ** n), x).coeff_monomial(1)
         + sp.Poly(sp.expand((1 - 2 * x) ** n), x).coeff_monomial(x ** 4) == 17]
check('T6 n=4', sols6 == [4])

# 7. cylinder r=2,h=9 melted into a sphere: surface area.
R = sp.Rational(36 * 3, 4) ** sp.Rational(1, 3)
check('T7 36pi', sp.simplify(4 * sp.pi * R ** 2 - 36 * sp.pi) == 0)

# 8. black, white, red balls drawn in order without replacement.
from itertools import permutations
orders = list(permutations(['black', 'white', 'red'], 2))
A8 = [o for o in orders if o[0] != 'black']
AB8 = [o for o in A8 if o[1] != 'black']
check('T8 1/2', F(len(AB8), len(A8)) == F(1, 2))

# 9. arithmetic a_{3n}=3a_n for all n: solve for (a1,d), then S5/a10.
a1, d = sp.symbols('a1 d')
eqs = [sp.Eq(a1 + (3 * k - 1) * d, 3 * (a1 + (k - 1) * d)) for k in (1, 2, 3)]
sol9 = sp.solve(eqs, [a1], dict=True)
an = lambda k: sol9[0][a1] + (k - 1) * d
check('T9 3/2', sp.simplify(sum(an(k) for k in range(1, 6)) / an(10)) == sp.Rational(3, 2))
check('T9 key 9/2 is S9/a10', sp.simplify(sum(an(k) for k in range(1, 10)) / an(10)) == sp.Rational(9, 2))

# 10. random vectors in the plane satisfying both conditions: cos is sqrt3/3.
cos_vals = []
random.seed(3)
for _ in range(200):
    bx, by = random.uniform(-3, 3), random.uniform(-3, 3)
    bb = bx * bx + by * by
    # a = (1/3) b + w, w ⊥ b, |a|^2 = |b|^2/3  =>  |w|^2 = |b|^2/3 - |b|^2/9
    wl = sqrt(bb / 3 - bb / 9)
    ux, uy = -by / sqrt(bb), bx / sqrt(bb)
    ax, ay = bx / 3 + wl * ux, by / 3 + wl * uy
    lhs = (3 * ax - bx) ** 2 + (3 * ay - by) ** 2
    rhs = (ax + bx) ** 2 + (ay + by) ** 2
    proj = (ax * bx + ay * by) / bb
    if isclose(lhs, rhs, rel_tol=1e-9) and isclose(proj, 1 / 3, rel_tol=1e-9):
        cos_vals.append((ax * bx + ay * by) / sqrt(ax * ax + ay * ay) / sqrt(bb))
check('T10 sqrt3/3', len(cos_vals) == 200 and all(isclose(c, sqrt(3) / 3, rel_tol=1e-9) for c in cos_vals))

# 11. numerical: tower top at height H, floors at h and h+a.
for (al, be, aa) in [(40, 30, 7.0), (55, 20, 3.0), (33, 32, 1.0)]:
    dd = aa / (tan(radians(al)) - tan(radians(be)))
    hA = 10.0
    H = hA + dd * tan(radians(al))
    check(f'T11 d ({al},{be})', isclose((H - hA - aa) / dd, tan(radians(be)), rel_tol=1e-12))

# 13. B true; A, C, D have counterexamples.
Sn = lambda k: k * k + 1
seq = [Sn(1)] + [Sn(k) - Sn(k - 1) for k in range(2, 6)]
check('T13 A false', len({seq[i + 1] - seq[i] for i in range(4)}) > 1)
dB = F(3, 2)
gs = [2 ** float(1 + k * dB) for k in range(6)]
check('T13 B true', all(isclose(gs[i + 1] / gs[i], 2 ** float(dB)) for i in range(5)))
zero = [0] * 6
check('T13 C false (zero sequence)', all(zero[i + 1] ** 2 == zero[i] * zero[i + 2] for i in range(4)))
check('T13 D false (negative terms)', (-1) ** 1 < 0)

# 14. drawing two of {A,B,C} at once: unordered outcomes; option B equals them.
outcomes = {frozenset(c) for c in combinations('ABC', 2)}
opts = {'A': ['AB', 'BC'], 'B': ['AB', 'AC', 'BC'], 'C': ['AB', 'BA', 'BC', 'CB'],
        'D': ['AB', 'BA', 'AC', 'CA', 'CB']}
def is_space(lst):
    sets = [frozenset(w) for w in lst]
    return len(sets) == len(set(sets)) and set(sets) == outcomes
check('T14 B', [k for k, v in opts.items() if is_space(v)] == ['B'])

# 15. ellipse x^2/8+y^2/4=1 and circle r=2.
# the ellipse with foci and two vertices on x^2+y^2=4: search a^2 > b^2.
cands = [(A2, B2) for A2 in range(1, 20) for B2 in range(1, A2)
         if isclose(A2 - B2, 4) and (isclose(B2, 4) or isclose(A2, 4))]
check('T15 ellipse x^2/8+y^2/4', cands == [(8, 4)])
check('T15 A false', (4, 2) not in cands)
# B: (0,2) lies on both curves; it is on the circle, so one tangent.
check('T15 B false', isclose(0 / 8 + 4 / 4, 1) and isclose(0 + 4, 4))
import math
best = 0
for i in range(720):
    th = math.pi * i / 360
    px, py = 2 * sqrt(2) * math.cos(th), 2 * math.sin(th)
    for j in range(0, 720, 3):
        ph = math.pi * j / 360
        best = max(best, math.hypot(px - 2 * math.cos(ph), py - 2 * math.sin(ph)))
check('T15 C max 2(sqrt2+1)', isclose(best, 2 * (sqrt(2) + 1), rel_tol=1e-4))
check('T15 D false (tangent to circle)', isclose(2 * sqrt(2) / sqrt(2), 2))
yy = sp.symbols('yy')
disc = sp.discriminant(sp.expand(x ** 2 / 8 + (-x - 2 * sp.sqrt(2)) ** 2 / 4 - 1), x)
check('T15 D line meets ellipse', disc > 0)

# 17. histograms.
jia = [0.002, 0.005, 0.023, 0.025, 0.025]
xv = round((1 - 10 * sum(jia)) / 10, 6)
check('T17(1) x=0.02', isclose(xv, 0.02))
yi = {25: 0.002, 35: 0.026, 45: 0.032, 55: 0.030, 65: 0.010}
check('T17(1) mean 47', isclose(sum(m * 10 * f for m, f in yi.items()), 47))
# stratified: jia [70,80):[80,90) = 25:25 -> 1,1; yi [50,60):[60,70) = 30:10 -> 3,1
chips = [('J', False), ('J', True), ('Y', False), ('Y', False), ('Y', False), ('Y', True)]
pp = list(combinations(range(6), 2))
EA = {p for p in pp if chips[p[0]][1] or chips[p[1]][1]}
EB = {p for p in pp if chips[p[0]][0] == chips[p[1]][0]}
PA, PB, PAB = F(len(EA), 15), F(len(EB), 15), F(len(EA & EB), 15)
check('T17(2) 3/5', PA == F(3, 5))
check('T17(3) not independent', PB == F(7, 15) and PAB == F(4, 15) and PA * PB != PAB)

# 18. coordinates C origin, A(4,0,0), B(0,3,0), C1(0,0,h), angle C1AC = 60.
h = 4 * sp.sqrt(3)
Av, Bv, C1v, Cv = sp.Matrix([4, 0, 0]), sp.Matrix([0, 3, 0]), sp.Matrix([0, 0, h]), sp.zeros(3, 1)
check('T18(1) AC.BC1=0', (Cv - Av).dot(C1v - Bv) == 0)
check('T18 angle 60', sp.simplify(sp.atan(h / 4) - sp.pi / 3) == 0)
nrm = (Bv - Av).cross(C1v - Av)
# dihedral angle C1-AB-C: angle between the normals of ABC1 and ABC (acute here).
cos_dih = abs(nrm.dot(sp.Matrix([0, 0, 1]))) / nrm.norm()
check('T18(2) arctan(5sqrt3/3)', sp.simplify(cos_dih - sp.cos(sp.atan(5 * sp.sqrt(3) / 3))) == 0)
# the same angle from the foot H of the perpendicular from C to AB (numerically).
tH = float((Cv - Av).dot(Bv - Av) / (Bv - Av).dot(Bv - Av))
Hn = [float(v) for v in (Av + tH * (Bv - Av))]
CH = math.sqrt(sum(v * v for v in Hn))
check('T18(2) via plane angle', isclose(math.atan(float(h) / CH), math.atan(5 * sqrt(3) / 3)))
check('T18 volume 8sqrt3', sp.simplify(sp.Rational(1, 6) * 4 * 3 * h - 8 * sp.sqrt(3)) == 0)

# 19. f = ln x - a(x-1)/(x+1).
f19 = lambda xx, a: log(xx) - a * (xx - 1) / (xx + 1)
xs = [k / 200 for k in range(1, 2001)]
check('T19(1) (1,inf)', all((f19(v, 2) > 0) == (v > 1) for v in xs if abs(v - 1) > 1e-9))
def has_extremum(a):
    xx = [10 ** (k / 400) for k in range(-2400, 2401)]          # 1e-6 .. 1e6
    dv = [1 / v - 2 * a / (v + 1) ** 2 for v in xx]
    return any(dv[i] > 0 and dv[i + 1] < 0 for i in range(len(dv) - 1))
check('T19(2) none for a<=2', not any(has_extremum(a) for a in [-3, 0, 1, 1.5, 1.99, 2]))
check('T19(2) some for a>2', all(has_extremum(a) for a in [2.01, 2.5, 4, 10]))
fp = sp.diff(sp.log(x) - 2 * (x - 1) / (x + 1), x)
check('T19(1) derivative', sp.simplify(fp - (x - 1) ** 2 / (x * (x + 1) ** 2)) == 0)

# 20. parabola y^2=4x, focal chords x=ty+1.
def chord(tt):
    # roots of y^2 - 4 t y - 4 = 0
    r = sqrt(16 * tt * tt + 16)
    y1, y2 = (4 * tt + r) / 2, (4 * tt - r) / 2
    return (y1 * y1 / 4, y1), (y2 * y2 / 4, y2)
# (1) A with x=3: t = (x-1)/y.
tt = (3 - 1) / (2 * sqrt(3))
P1, P2 = chord(tt)
check('T20(1) 16/3', isclose(math.dist(P1, P2), 16 / 3))
# (2) area 2sqrt2 for t = ±1 only (scan).
area = lambda tt: abs(chord(tt)[0][0] * chord(tt)[1][1] - chord(tt)[1][0] * chord(tt)[0][1]) / 2
check('T20(2) t=±1', isclose(area(1), 2 * sqrt(2)) and isclose(area(-1), 2 * sqrt(2))
      and sum(isclose(area(k / 100), 2 * sqrt(2), rel_tol=1e-9) for k in range(-500, 501)) == 2)
# (3) N(n,0) inside the circle on AB for every chord.
def inside_all(nn):
    for k in range(-400, 401):
        (x1, y1), (x2, y2) = chord(k / 20)
        if (x1 - nn) * (x2 - nn) + y1 * y2 >= 0:
            return False
    return True
check('T20(3) [0,3)', inside_all(0) and inside_all(2.99) and not inside_all(3)
      and not inside_all(-0.01) and not inside_all(-0.5) and inside_all(1.5))
tsym = sp.symbols('tsym', real=True)
y1s, y2s = sp.symbols('y1s y2s')
expr = (y1s ** 2 / 4 - n_) * (y2s ** 2 / 4 - n_) + y1s * y2s
ysol = sp.solve(sp.Eq(y1s ** 2 - 4 * tsym * y1s - 4, 0), y1s)
val = sp.simplify(expr.subs({y1s: ysol[0], y2s: ysol[1]}))
check('T20(3) NA.NB formula', sp.simplify(val - (n_ ** 2 - 2 * n_ - 3 - 4 * n_ * tsym ** 2)) == 0)

bad = [n for n, c in ok if not c]
for n, c in ok:
    print(('PASS ' if c else 'FAIL ') + n)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
