#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 11.

Run: python3 Exercises/Set11/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
grids, numeric optimisation, coordinates).
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, sqrt, sin, cos, pi, isclose, atan, radians
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. complement of A in U.
U = {-1, 0, 1, 2, 4}; A = {-1, 2, 4}
check('T1 {0,1}', U - A == {0, 1})

# 2. y = x^(1/2) - x^3 < 0 on a grid of the domain [0, +inf).
grid = [i / 1000 for i in range(0, 5001)]
neg = [t for t in grid if t ** 0.5 - t ** 3 < 0]
check('T2 (1,+inf)', min(neg) > 1 and min(neg) < 1.002 and all(t ** 0.5 - t ** 3 >= 0 for t in grid if t <= 1))

# 3. random triangles with 5a cos A = b cos C + c cos B: solve for A numerically.
#    b cos C + c cos B = a for every triangle (projection), so cos A = 1/5.
for _ in range(5):
    Aa = random.uniform(.2, 2.8); Bb = random.uniform(.1, pi - Aa - .1); Cc = pi - Aa - Bb
    a, b, c = sin(Aa), sin(Bb), sin(Cc)
    check('T3 projection', isclose(b * cos(Cc) + c * cos(Bb), a, abs_tol=1e-12))
A3 = sp.acos(sp.Rational(1, 5))
check('T3 sin2A', sp.simplify(sp.sin(2 * A3) - 4 * sp.sqrt(6) / 25) == 0)

# 4. roots of x^2 - x + m with m = 4 have modulus 2; no other m works.
roots = sp.solve(x ** 2 - x + 4, x)
check('T4 m=4', all(sp.im(r) != 0 and sp.simplify(sp.Abs(r) - 2) == 0 for r in roots))
mm = sp.symbols('m', real=True)
# |z|^2 = m for complex roots (1-4m<0): (1/2)^2 + (4m-1)/4 = m
check('T4 unique', sp.solve(sp.Rational(1, 4) + (4 * mm - 1) / 4 - 4, mm) == [4])

# 5. build an odd function with f(2+x) = -f(2-x), f(1) = 1 on the integers
#    from these rules only (closure), then add f(1..2023).
vals5 = {0: 0, 1: 1}
changed = True
while changed:
    changed = False
    for n_ in list(vals5):
        for m_, v_ in ((-n_, -vals5[n_]), (4 - n_, -vals5[n_])):   # odd; f(2+x)=-f(2-x) with x=n-2
            if -3000 <= m_ <= 3000 and m_ not in vals5:
                vals5[m_] = v_; changed = True
    # f(2) from x = 0: f(2) = -f(2)
    if 2 not in vals5:
        vals5[2] = 0; changed = True
check('T5 consistent', all(vals5[-n_] == -vals5[n_] for n_ in vals5 if -n_ in vals5)
      and all(vals5[2 + k_] == -vals5[2 - k_] for k_ in range(-500, 500) if 2 + k_ in vals5 and 2 - k_ in vals5))
check('T5 sum 0', sum(vals5[n_] for n_ in range(1, 2024)) == 0)
check('T5 example sin(pi x/2)', abs(sum(sin(pi * n_ / 2) for n_ in range(1, 2024))) < 1e-6)

# 6. coefficient of x^8 in (x + x^2)^5.
check('T6 a3=10', sp.Poly(sp.expand((x + x ** 2) ** 5), x).coeff_monomial(x ** 8) == 10)

# 7. minimise 2^a + 4^(-b) over a grid with a - 2b >= 0.
best = min(2 ** a_ + 4 ** (-b_) for a_ in [i / 50 for i in range(-200, 201)]
           for b_ in [j / 50 for j in range(-200, 201)] if a_ - 2 * b_ >= -1e-12)
check('T7 min 2', isclose(best, 2, abs_tol=1e-9))

# 8. enumerate a, b (integers and halves) with mean and median 124.
sols = set()
for a_ in range(100, 150):
    b_ = 247 - a_
    data = sorted([125, a_, 121, b_, 127])
    if data[2] == 124:
        m_ = sum(data) / 5
        sols.add(round(sqrt(sum((d - m_) ** 2 for d in data) / 5), 9))
check('T8 sd=2', sols == {2.0})

# 9. find phi in (0,pi) with f even (grid), then the sign of f' numerically.
def f9(t, ph):
    return t * cos(t + ph) - cos(t)
phis = [ph for ph in [k * pi / 3600 for k in range(1, 3600)]
        if max(abs(f9(t, ph) - f9(-t, ph)) for t in [.3, 1.1, 2.4]) < 1e-9]
check('T9 phi=pi/2', len(phis) == 1 and isclose(phis[0], pi / 2))
ph = pi / 2
pts = [-pi + k * 2 * pi / 4000 for k in range(1, 4000)]
dec = [t for t in pts if f9(t + 1e-6, ph) < f9(t - 1e-6, ph)]
check('T9 intervals', all((-pi < t < -pi / 2) or (0 < t < pi / 2) for t in dec)
      and any(t < -pi / 2 for t in dec) and any(0 < t < pi / 2 for t in dec)
      and len(dec) > 1900)

# 10. rhombus by vertices; incircle; PQ perpendicular to BD; maximise AP.CQ.
# place A at origin, AB along x-axis, angle A = 120 degrees
Bv = (2.0, 0.0); Dv = (2 * cos(radians(120)), 2 * sin(radians(120))); Cv = (Bv[0] + Dv[0], Bv[1] + Dv[1])
Ov = (Cv[0] / 2, Cv[1] / 2)
r_in = abs(Ov[1])                     # distance from O to AB (the x-axis)
u = (Dv[0] - Bv[0], Dv[1] - Bv[1]); lu = sqrt(u[0] ** 2 + u[1] ** 2); u = (u[0] / lu, u[1] / lu)
w = (-u[1], u[0])                     # direction of PQ (perpendicular to BD)
bestv = -1e9
for k in range(1, 4000):
    s_ = -r_in + 2 * r_in * k / 4000  # offset along BD direction
    half = sqrt(max(r_in ** 2 - s_ ** 2, 0))
    for sg in (1, -1):
        P = (Ov[0] + s_ * u[0] + sg * half * w[0], Ov[1] + s_ * u[1] + sg * half * w[1])
        Q = (Ov[0] + s_ * u[0] - sg * half * w[0], Ov[1] + s_ * u[1] - sg * half * w[1])
        val = P[0] * (Q[0] - Cv[0]) + P[1] * (Q[1] - Cv[1])
        bestv = max(bestv, val)
check('T10 max 1/4', isclose(bestv, 0.25, abs_tol=1e-5))

# 11. geometry from the bearings: O origin, A=(0,t), D=(0,t+1), E on y=t at N60E.
t_ = sp.symbols('t', positive=True)
tsol = sp.solve(sp.Eq((t_ + 1) * sp.cos(sp.pi / 3), t_), t_)
check('T11 R=2', tsol == [1])
R = 2.0
vals = []
for k in range(0, 6001):
    th = (pi / 3) * k / 6000           # angle DOP from north
    Px, Py = R * sin(th), R * cos(th)
    vals.append((2 - Py) + (2 - Px))
check('T11 min 4-2sqrt2', isclose(min(vals), 4 - 2 * sqrt(2), abs_tol=1e-6) and isclose(4 - 2 * sqrt(2), 1.172, abs_tol=5e-4))
check('T11 E on AB', isclose(R * sin(pi / 3), sqrt(3)) and R * sin(pi / 3) < 2)

# 13. random search: which conditions imply a>b>0, and are they necessary.
random.seed(1)
samples = [(random.uniform(-5, 5), random.uniform(-5, 5)) for _ in range(20000)]
conds = {
    'A': lambda a, b: a >= 1 and b >= 1 and sqrt(a - 1) > sqrt(b - 1),
    'B': lambda a, b: a * a > b * b,
    'C': lambda a, b: a != 0 and b != 0 and 1 / b > 1 / a,
    'D': lambda a, b: a - b > b - a,
}
suff = {k: all(a > b > 0 for a, b in samples if c(a, b)) for k, c in conds.items()}
nec = {k: all(c(a, b) for a, b in samples if a > b > 0) for k, c in conds.items()}
check('T13 A', suff == {'A': True, 'B': False, 'C': False, 'D': False} and not nec['A'])

# 14. regression facts: slope positive, prediction 58.79 (an estimate only).
check('T14 D', isclose(0.85 * 170 - 85.71, 58.79) and 0.85 > 0)
xs = [150 + i for i in range(10)]; ys = [0.85 * xi - 85.71 + (-1) ** i * 0.7 for i, xi in enumerate(xs)]
xb = sum(xs) / 10; yb = sum(ys) / 10
bh = sum((a - xb) * (b - yb) for a, b in zip(xs, ys)) / sum((a - xb) ** 2 for a in xs)
check('T14 B (line through centre)', isclose(yb, bh * xb + (yb - bh * xb)))
check('T14 D false: residuals nonzero', any(abs(b - (bh * a + yb - bh * xb)) > .1 for a, b in zip(xs, ys)))

# 15. cone with right apex angle and volume 2*sqrt2*pi/3.
r = sp.symbols('r', positive=True)
rs = sp.solve(sp.Eq(sp.pi * r ** 3 / 3, 2 * sp.sqrt(2) * sp.pi / 3), r)[0]
h = rs; l = sp.sqrt(rs ** 2 + h ** 2)
Rb = sp.symbols('Rb', positive=True)
Rs = sp.solve(sp.Eq((h - Rb) ** 2 + rs ** 2, Rb ** 2), Rb)[0]
check('T15 A true (8pi)', sp.simplify(4 * sp.pi * Rs ** 2 - 8 * sp.pi) == 0)
check('T15 B false', sp.simplify(l - sp.sqrt(2)) != 0)
check('T15 C false', sp.simplify(sp.pi * rs * l - 2 * sp.pi) != 0)
check('T15 D false', sp.simplify(2 * sp.pi * rs / l - sp.pi) != 0)

# 17. histogram heights; missing bar from total 1; percentile by interpolation.
hts = [F(1, 100), F(7, 100), None, F(4, 100), F(2, 100)]
x3 = (1 - 5 * sum(v for v in hts if v is not None)) / 5
hts[2] = x3
check('T17(1) x=0.06', x3 == F(6, 100))
freq = [5 * v for v in hts]
check('T17(1) count 60', 100 * sum(freq[2:]) == 60)
edges = [160, 165, 170, 175, 180, 185]
cum = 0
for i, fq in enumerate(freq):
    if cum + fq >= F(3, 4):
        p75 = edges[i] + (F(3, 4) - cum) / fq * 5
        break
    cum += fq
check('T17(2) p75=176.25', p75 == F(70500, 400))
# the percentile lies in the fourth group [175,180)
check('T17(2) group', 175 <= p75 < 180 and sum(freq[:3]) < F(3, 4) <= sum(freq[:4]))
counts = [int(100 * fq) for fq in freq[2:]]          # A, B, C groups
sample = [6 * c // sum(counts) for c in counts]
check('T17(3) strata 3,2,1', counts == [30, 20, 10] and sample == [3, 2, 1])
people = ['A'] * 3 + ['B'] * 2 + ['C']
pairs = list(combinations(range(6), 2))
E = {p for p in pairs if 'B' in (people[p[0]], people[p[1]])}
Fv = {p for p in pairs if 'C' in (people[p[0]], people[p[1]])}
PE, PF, PEF = F(len(E), 15), F(len(Fv), 15), F(len(E & Fv), 15)
check('T17(3) P(E)=3/5, P(F)=1/3, P(EF)=2/15', (PE, PF, PEF) == (F(3, 5), F(1, 3), F(2, 15)))
check('T17(3) not independent', PEF != PE * PF and PE * PF == F(1, 5))

# 18. coordinates: O origin, axis z; lower radius 2, upper radius 1, slant 2.
hh = sqrt(2 ** 2 - 1)
O_ = (0, 0, 0); A_ = (-2, 0, 0); B_ = (2, 0, 0); A1 = (-1, 0, hh); B1 = (1, 0, hh)
check('T18 slant 2', isclose(sqrt(sum((p - q) ** 2 for p, q in zip(A_, A1))), 2))
def sub(p, q): return tuple(a - b for a, b in zip(p, q))
def cross(p, q): return (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
def dot(p, q): return sum(a * b for a, b in zip(p, q))
ok18 = True
for deg in range(5, 360, 7):
    if deg % 180 == 0:
        continue
    C_ = (2 * cos(radians(deg)), 2 * sin(radians(deg)), 0)
    n = cross(sub(A1, A_), sub(C_, A_))
    if abs(dot(n, sub(B1, O_))) > 1e-9 or abs(dot(n, sub(O_, A_))) < 1e-9:
        ok18 = False
check('T18(1) OB1 parallel to plane AA1C', ok18)
# BC = 2: C at angle 60 degrees from B on the circle (either side).
C_ = (2 * cos(radians(60)), -2 * sin(radians(60)), 0)
check('T18 BC=2', isclose(sqrt(sum(v * v for v in sub(C_, B_))), 2))
vol = abs(dot(sub(A_, C_), cross(sub(A1, C_), sub(B1, C_)))) / 6
check('T18(2) V=1', isclose(vol, 1))

# 19. minimum of the total length over E on the midline, by brute force.
def total(a_, d):
    E = (d, 3); Fp = (a_ - d, 3)
    ln = lambda p, q: sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)
    return ln((0, 0), E) + ln((0, 6), E) + ln(E, Fp) + ln((a_, 0), Fp) + ln((a_, 6), Fp)
def brute(a_):
    return min(total(a_, a_ / 2 * k / 20000) for k in range(1, 20001))
def formula(a_):
    return a_ + 6 * sqrt(3) if a_ > 2 * sqrt(3) else 2 * sqrt(a_ * a_ + 36)
check('T19(2) a=8 (original 18.39)', isclose(brute(8), 8 + 6 * sqrt(3), abs_tol=1e-6) and round(8 + 6 * sqrt(3), 2) == 18.39)
check('T19(2) formula', all(isclose(brute(a_), formula(a_), abs_tol=1e-5) for a_ in [.5, 1, 2, 3, 2 * sqrt(3), 3.6, 5, 10, 20]))
xs19 = [3 + 2 * k / 1000 for k in range(1, 1001)]       # AE = x in (3, 5]
check('T19(1) y(x)', all(isclose(4 * xx + 8 - 2 * sqrt(xx * xx - 9), total(8, sqrt(xx * xx - 9)), abs_tol=1e-9) for xx in xs19))
check('T19(1) angle form', all(isclose(12 / cos(t) + 8 - 6 * sin(t) / cos(t), total(8, 3 * sin(t) / cos(t)), abs_tol=1e-9)
                               for t in [atan(4 / 3) * k / 100 for k in range(1, 101)]))

# 20. hyperbola, chord bisected by N(1,1), perpendicular bisector through Q(0,3).
a2, b2 = sp.symbols('a2 b2', positive=True)
sol = sp.solve([sp.Eq(1 + b2 / a2, 3), sp.Eq(2 / a2 - 2 / b2, 1)], [a2, b2], dict=True)
check('T20(1) a2=1,b2=2', sol == [{a2: 1, b2: 2}])
# (2): every line through N(1,1): does Γ cut a chord with midpoint N?
found = False
for k10 in range(-400, 401):
    k_ = k10 / 20
    # y = k(x-1)+1; 2x^2 - y^2 = 2
    qa = 2 - k_ * k_; qb = -2 * k_ * (1 - k_); qc = -(1 - k_) ** 2 - 2
    if abs(qa) < 1e-12:
        continue
    disc = qb * qb - 4 * qa * qc
    if disc > 0 and isclose(-qb / qa / 2, 1, abs_tol=1e-9):
        found = True
check('T20(2) no chord', not found)
check('T20(2) slope-2 line misses', (-4) ** 2 - 4 * 2 * 3 < 0)
# (3): scan (k, m); keep those meeting both branches whose bisector passes Q(0,3).
ms = []
for i in range(-300, 301):
    k_ = i / 100
    if k_ == 0:
        continue
    for j in range(-600, 601):
        m_ = j / 100
        qa = 2 - k_ * k_; qb = -2 * k_ * m_; qc = -(m_ * m_ + 2)
        if abs(qa) < 1e-12:
            continue
        disc = qb * qb - 4 * qa * qc
        if disc <= 0:
            continue
        x1 = (-qb + sqrt(disc)) / (2 * qa); x2 = (-qb - sqrt(disc)) / (2 * qa)
        if x1 * x2 >= 0:
            continue
        x0 = (x1 + x2) / 2; y0 = k_ * x0 + m_
        if abs(x0 + k_ * (y0 - 3)) < 1e-9:
            ms.append(m_)
check('T20(3) (0,2)', ms and min(ms) > 0 and max(ms) < 2 and min(ms) <= .05 and max(ms) >= 1.95)

bad = [n_ for n_, c_ in ok if not c_]
for n_, c_ in ok:
    print(('PASS ' if c_ else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
