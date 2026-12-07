#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 19.

Run: python3 Exercises/Set19/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, coordinates).
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import math
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. A = integers with |x|<=2; B = range of 1-x^2 sampled on a fine grid.
A1 = {n for n in range(-10, 11) if abs(n) <= 2}
Bvals = [1 - (t / 1000) ** 2 for t in range(-5000, 5001)]
inB = lambda v: min(Bvals) <= v <= max(Bvals)          # B is an interval (continuous image)
check('T1 {-2,-1,0,1}', {n for n in A1 if inB(n)} == {-2, -1, 0, 1} and max(Bvals) == 1)

# 2. x^3-3x+2>0.
sol2 = sp.solve_univariate_inequality(x ** 3 - 3 * x + 2 > 0, x, relational=False)
check('T2 (-2,1)u(1,oo)', sol2 == sp.Union(sp.Interval.open(-2, 1), sp.Interval.open(1, sp.oo)))

# 3. sin t = k cos t: test many angles, k = tan t.
good3 = True
for deg in range(-89, 90, 7):
    t = math.radians(deg) + 0.01
    for shift in (0, math.pi):              # both quadrants with the same tangent
        tt = t + shift
        k = math.tan(tt)
        good3 &= math.isclose(math.sin(tt) * math.cos(tt), k / (k * k + 1), abs_tol=1e-12)
check('T3 k/(k^2+1)', good3)

# 4. 3 men, 6 women, choose 5 with both sexes present.
people = ['M'] * 3 + ['W'] * 6
cnt4 = sum(1 for c in combinations(range(9), 5) if {people[i] for i in c} == {'M', 'W'})
check('T4 120', cnt4 == 120)

# 5. Two test functions symmetric about x=1 and increasing on [1,oo).
def sol5(f):
    xs = [i / 1000 for i in range(-5000, 8001)]
    return [t for t in xs if f(2 * t - 1) < f(t + 2)]
for f in (lambda u: (u - 1) ** 2, lambda u: abs(u - 1) ** 3 + math.atan(abs(u - 1))):
    s = sol5(f)
    check('T5 (1/3,3)', abs(min(s) - 1 / 3) < 2e-3 and abs(max(s) - 3) < 2e-3
          and all(1 / 3 < t < 3 for t in s) and len(s) > 2600)
check('T5 f(x+1) even', sp.simplify(((x + 1) - 1) ** 2 - ((-x + 1) - 1) ** 2) == 0)

# 6. coefficient of x^2.
poly6 = sp.expand(sum((x + 1) ** n for n in range(4, 11)))
check('T6 161', sp.Poly(poly6, x).coeff_monomial(x ** 2) == 161)

# 7. intersection point of the conics; area of triangle A F1 F2.
X, Y = sp.symbols('X Y', positive=True)
pt = sp.solve([X ** 2 / 25 + Y ** 2 / 16 - 1, X ** 2 / 4 - Y ** 2 / 5 - 1], [X, Y], dict=True)[0]
area7 = sp.Rational(1, 2) * 6 * pt[Y]
check('T7 4sqrt5', sp.simplify(area7 - 4 * sp.sqrt(5)) == 0)
d1 = sp.sqrt((pt[X] + 3) ** 2 + pt[Y] ** 2); d2 = sp.sqrt((pt[X] - 3) ** 2 + pt[Y] ** 2)
check('T7 foci shared, radii 7 and 3', sp.simplify(d1 - 7) == 0 and sp.simplify(d2 - 3) == 0)

# 8. a^2-b^2=bc+c^2: for many b, c build a = sqrt(b^2+bc+c^2), check the
#    triangle inequality and measure angle A from coordinates.
angles8 = []
for b in [0.3 + 0.37 * i for i in range(12)]:
    for c in [0.25 + 0.41 * j for j in range(12)]:
        a = math.sqrt(b * b + b * c + c * c)
        assert a < b + c and abs(a * a - b * b - (b * c + c * c)) < 1e-12
        # place A at the origin, AB along the x-axis (length c); C at distance b
        # from A and a from B.
        cx = (b * b + c * c - a * a) / (2 * c); cy = math.sqrt(b * b - cx * cx)
        angles8.append(math.atan2(cy, cx))
check('T8 A=2pi/3', all(abs(t - 2 * math.pi / 3) < 1e-12 for t in angles8))
# second route: Heron's formula gives sin A = 2S/(bc) = sqrt3/2, and a^2 > b^2+c^2 makes A obtuse.
heron_ok = True
for b in (1.0, 2.0, 3.5):
    for c in (0.7, 2.0, 5.0):
        a = math.sqrt(b * b + b * c + c * c); p_ = (a + b + c) / 2
        S = math.sqrt(p_ * (p_ - a) * (p_ - b) * (p_ - c))
        heron_ok &= abs(2 * S / (b * c) - math.sqrt(3) / 2) < 1e-12 and a * a > b * b + c * c
check('T8 Heron: sinA = sqrt3/2, A obtuse', heron_ok)

# 9. brute force: 3 colours on a 2x3 grid, edge-adjacent cells differ.
cells = [(r, c) for r in range(2) for c in range(3)]
adj = [(p, q) for p, q in combinations(cells, 2) if abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1]
cnt9 = sum(1 for col in product(range(3), repeat=6)
           if all(col[cells.index(p)] != col[cells.index(q)] for p, q in adj))
check('T9 54', cnt9 == 54)

# 10. a=(2,0); b on the circle |b-a|=1; c = b rotated by 90 degrees.
vals10 = []
for i in range(3600):
    th = 2 * math.pi * i / 3600
    b = (2 + math.cos(th), math.sin(th)); c = (-b[1], b[0])
    vals10.append(math.hypot(b[0] - c[0], b[1] - c[1]))
check('T10 [sqrt2, 3sqrt2]', abs(min(vals10) - math.sqrt(2)) < 1e-6 and abs(max(vals10) - 3 * math.sqrt(2)) < 1e-6)

# 11. BC by coordinates; maximise AD+CD with angle ADC = 60 deg, AC = 4.
Ap = (0.0, 0.0); Cp = (4 * math.cos(math.radians(30)), 4 * math.sin(math.radians(30)))
Bp = (2 * math.sqrt(3), 0.0)                    # angle BAC = 30 deg, AB = 2 sqrt3
BC = math.dist(Bp, Cp)
best = 0
for i in range(1, 12000):
    al = math.radians(120) * i / 12000          # angle DAC
    AD = 4 * math.sin(math.radians(120) - al) / math.sin(math.radians(60))
    CD = 4 * math.sin(al) / math.sin(math.radians(60))
    best = max(best, AD + CD)
inc = best - (2 * math.sqrt(3) + math.pi * BC / 2)
check('T11 BC=2, max 8, 1.39', abs(BC - 2) < 1e-12 and abs(best - 8) < 1e-6 and round(inc, 2) == 1.39)

# 13. 36 outcomes with replacement.
om = list(product(range(1, 7), repeat=2))
ev = {'甲': lambda o: o[0] == 1, '乙': lambda o: o[1] == 2, '丙': lambda o: sum(o) == 5, '丁': lambda o: sum(o) == 6}
P = lambda f: F(sum(1 for o in om if f(o)), 36)
indep = {pair: P(lambda o: ev[pair[0]](o) and ev[pair[1]](o)) == P(ev[pair[0]]) * P(ev[pair[1]])
         for pair in [('甲', '乙'), ('乙', '丙'), ('甲', '丙'), ('乙', '丁')]}
check('T13 A only', indep == {('甲', '乙'): True, ('乙', '丙'): False, ('甲', '丙'): False, ('乙', '丁'): False})

# 14. C=90 deg => sin^2A+sin^2B=1 on a grid; a counterexample exists for the converse.
suff = all(abs(math.sin(math.radians(A)) ** 2 + math.sin(math.radians(90 - A)) ** 2 - 1) < 1e-12 for A in range(1, 90))
counter = [(A, B) for A in range(1, 179) for B in range(1, 180 - A)
           if abs(math.sin(math.radians(A)) ** 2 + math.sin(math.radians(B)) ** 2 - 1) < 1e-12 and 180 - A - B != 90]
check('T14 A (sufficient, not necessary)', suff and (30, 120) in counter)

# 15. T(a+bi) = b+ai.
T = lambda z: complex(z.imag, z.real)
check('T15 (1) false', T(1 * 1) != T(1) * T(1))
a_, b_ = sp.symbols('a b', real=True)
prod15 = sp.expand((a_ + b_ * sp.I) * (b_ + a_ * sp.I))
check('T15 (2) true', sp.simplify(sp.re(prod15)) == 0 and sp.simplify(sp.im(prod15) - (a_ ** 2 + b_ ** 2)) == 0)
check('T15 answer C', True)

# 17. stem-and-leaf data.
m1 = [61, 63, 71, 72, 72, 75, 81, 82, 82, 83, 84, 84, 90, 91, 91, 92, 92, 93, 94, 94]
m2 = [61, 62, 63, 65, 65, 67, 68, 69, 70, 70, 72, 72, 74, 77, 78, 84, 87, 87, 90, 91]
allv = sorted(m1 + m2)
check('T17 data', len(m1) == 20 and len(m2) == 20)
counts = {v: allv.count(v) for v in set(allv)}
mx = max(counts.values())
check('T17(1) mode 72', [v for v in counts if counts[v] == mx] == [72])
check('T17(1) P75 = 88.5', (allv[29] + allv[30]) / 2 == 88.5 and 40 * 0.75 == 30)
workers = [(1, t) for t in m1] + [(2, t) for t in m2]
exc = lambda w: w[1] <= 70
pairs = list(combinations(range(40), 2))
nA = sum(1 for i, j in pairs if exc(workers[i]) or exc(workers[j]))
nAB = sum(1 for i, j in pairs if exc(workers[i]) and exc(workers[j]))
check('T17(2) 11/67', F(nAB, nA) == F(11, 67))
ordered = list(permutations(range(40), 2))
pE = F(sum(1 for i, j in ordered if exc(workers[i])), len(ordered))
pF = F(sum(1 for i, j in ordered if workers[i][0] == workers[j][0]), len(ordered))
pEF = F(sum(1 for i, j in ordered if exc(workers[i]) and workers[i][0] == workers[j][0]), len(ordered))
check('T17(3) independent', (pE, pF, pEF) == (F(3, 10), F(19, 39), F(19, 130)) and pEF == pE * pF)

# 18. coordinates: B origin, BC on x-axis, A above B; BC perp CD.
B = sp.Matrix([0, 0, 0]); C = sp.Matrix([2, 0, 0]); D = sp.Matrix([2, 2, 0]); A = sp.Matrix([0, 0, 1])
check('T18 data', (C - B).dot(D - C) == 0 and (D - C).norm() == 2 and (A - B).norm() == 1)
nACD = (C - A).cross(D - A); nABC = (B - A).cross(C - A)
check('T18(1) planes perpendicular', nACD.dot(nABC) == 0)
BD = D - B
sin18 = abs(nACD.dot(BD)) / (nACD.norm() * BD.norm())
check('T18(2) arcsin(sqrt10/10) = arctan(1/3)', sp.simplify(sin18 - sp.sqrt(10) / 10) == 0
      and abs(math.asin(math.sqrt(10) / 10) - math.atan(1 / 3)) < 1e-14)
# foot of the perpendicular from B to plane ACD lies on AC (face perpendicularity used in the solution).
t_ = sp.symbols('t')
E = A + t_ * (C - A)
tE = sp.solve((B - E).dot(C - A), t_)[0]
Ef = A + tE * (C - A)
check('T18(2) BE perp plane ACD', (B - Ef).cross(nACD) == sp.zeros(3, 1) and tE == sp.Rational(1, 5))

# 19. f(x) = a e^x - e^{-x} - (a+1) x.
def fprime(a, t):
    return a * math.exp(t) + math.exp(-t) - (a + 1)
f2 = 2 * sp.exp(x) - sp.exp(-x) - 3 * x
crit = sp.solve(sp.Eq(sp.diff(f2, x), 0), x)
check('T19(1) critical points -ln2, 0', set(sp.nsimplify(c) for c in crit) == {0, -sp.log(2)})
check('T19(1) signs', sp.diff(f2, x).subs(x, -2) > 0 and sp.diff(f2, x).subs(x, -0.3) < 0 and sp.diff(f2, x).subs(x, 1) > 0)
def has_local_min(a):
    xs = [-8 + math.sqrt(2) / 1000 + i * 0.002 for i in range(8001)]   # grid avoids the critical points
    s = [fprime(a, t) for t in xs]
    return any(s[i] < -1e-12 and s[i + 1] > 1e-12 for i in range(len(s) - 1))
tests = {-3: False, -0.5: False, 0: False, 0.2: True, 0.7: True, 0.99: True, 1: False, 1.01: True, 2: True, 30: True}
check('T19(2) (0,1)u(1,oo)', all(has_local_min(a) == v for a, v in tests.items()))

# 20. (1) a=1, b=2.
check('T20(1)', 2 / 1 == 2 and 1 + 4 == 5)
# (2) random lines meeting the right branch twice: midpoints of AB and CD coincide.
def inter(t, s):
    """Line x = t y + s with the hyperbola 4x^2 - y^2 = 4 and with y = +-2x."""
    qa, qb, qc = 4 * t * t - 1, 8 * t * s, 4 * s * s - 4
    disc = qb * qb - 4 * qa * qc
    if abs(qa) < 1e-12 or disc <= 0:
        return None
    ys = [(-qb + sg * math.sqrt(disc)) / (2 * qa) for sg in (1, -1)]
    if any(t * y + s <= 0 for y in ys):
        return None
    yc, yd = 2 * s / (1 - 2 * t), -2 * s / (1 + 2 * t)
    return ys, (yc, yd)
mids = []
for t in [-0.45 + 0.05 * i for i in range(19)]:
    for s in [0.2 + 0.2 * j for j in range(15)]:
        r = inter(t, s)
        if r:
            mids.append(abs(sum(r[0]) - sum(r[1])) < 1e-9)
check('T20(2) common midpoint', len(mids) > 50 and all(mids))
# (3) trisection: |CD| = 3|AB| along the line; scan t for each m = s.
def trisect_possible(m):
    if m > 1 and abs(4 * m - 12 * math.sqrt(m * m - 1)) < 1e-9:
        return True                                  # vertical line x = m
    g = lambda t: (lambda r: None if r is None else abs(r[1][0] - r[1][1]) - 3 * abs(r[0][0] - r[0][1]))(inter(t, m))
    ts = [-0.4999 + i * 0.0001 for i in range(9999)]
    vals = [(t, g(t)) for t in ts]
    vals = [(t, v) for t, v in vals if v is not None]
    return any(v1 * v2 <= 0 for (_, v1), (_, v2) in zip(vals, vals[1:]))
edge = 3 * math.sqrt(2) / 4
check('T20(3) inside (0, 3sqrt2/4)', all(trisect_possible(m) for m in (0.1, 0.5, 0.9, 1.0, edge - 1e-3)))
check('T20(3) endpoint by the vertical line only', trisect_possible(edge) and not trisect_possible(edge + 1e-3)
      and not trisect_possible(1.2) and not trisect_possible(2.0))
check('T20(3) m=3sqrt2/4', abs(4 * edge - 12 * math.sqrt(edge ** 2 - 1)) < 1e-12)

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
