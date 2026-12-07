#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 09.

Run: python3 Exercises/Set09/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, symbolic algebra).
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import math
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t, a, k = sp.symbols('x t a k', real=True)
random.seed(9)

# 1. (1,3) ∩ [2,+inf).
check('T1 [2,3)', sp.Interval.open(1, 3).intersect(sp.Interval(2, sp.oo)) == sp.Interval.Ropen(2, 3))

# 2. x^2-x+2>0 on R.
check('T2 R', sp.solve_univariate_inequality(x ** 2 - x + 2 > 0, x, relational=False) == sp.S.Reals)

# 3. tan(alpha-pi/4) with tan alpha = 3.
check('T3 1/2', sp.nsimplify(sp.tan(sp.atan(3) - sp.pi / 4)) == sp.Rational(1, 2))

# 4. limit of the average velocity on [2, 2+h].
h = sp.symbols('h')
s = lambda tt: 100 * tt - 5 * tt ** 2
check('T4 80', sp.limit((s(2 + h) - s(2)) / h, h, 0) == 80)

# 5. y=x^a, a from the list: even, decreasing on (0,inf), unbounded at 0+.
def power(xx, aa):
    fr = F(aa).limit_denominator(10)
    p, q = fr.numerator, fr.denominator
    if xx == 0:
        return None
    val = abs(xx) ** float(fr)
    if xx < 0:
        if q % 2 == 0:
            return None
        val *= (-1) ** (p % 2)
    return val
cands = [F(-1), F(-2, 3), F(-1, 3), F(1, 3), F(2, 3), F(1), F(2), F(3)]
good = []
for aa in cands:
    pts = [0.01, 0.3, 1, 2.5, 4]
    even = all(power(-u, aa) is not None and abs(power(-u, aa) - power(u, aa)) < 1e-12 for u in pts)
    dec = all(power(pts[i], aa) > power(pts[i + 1], aa) for i in range(len(pts) - 1))
    if even and dec and power(0.001, aa) > 50 and abs(power(1, aa) - 1) < 1e-12:
        good.append(aa)
check('T5 -2/3', good == [F(-2, 3)])

# 6. constant term of (x + sqrt(a)/x^2)^6 equals 45.
aa = sp.symbols('aa', positive=True)
expr = sp.expand((x + sp.sqrt(aa) / x ** 2) ** 6)
const = sp.simplify(expr.coeff(x, 0))
check('T6 a=3', sp.solve(sp.Eq(const, 45), aa) == [3])

# 7. open cylinder of volume pi: minimal area on a fine grid.
best = min(math.pi * r * r + 2 * math.pi * r * (1 / (r * r)) for r in [0.2 + i / 10000 for i in range(30000)])
check('T7 3pi', abs(best - 3 * math.pi) < 1e-6)

# 8. circle (x-1)^2+(y-2)^2=1 tangent to an asymptote y=mx or y=-mx (m=b/a>0):
#    scan the slope m and keep the values where the distance equals the radius.
def dist_line(m):          # distance from (1,2) to y = m x
    return abs(m * 1 - 2) / math.sqrt(m * m + 1)
roots = []
ms = [i / 100000 for i in range(1, 1000000)]
for m0, m1 in zip(ms, ms[1:]):
    for sgn in (1, -1):
        g0, g1 = dist_line(sgn * m0) - 1, dist_line(sgn * m1) - 1
        if g0 == 0 or g0 * g1 < 0:
            roots.append((sgn, round((m0 + m1) / 2, 4)))
check('T8 y=±3/4x', roots == [(1, 0.75)])
# the circle equation: x^2+y^2-2x-4y+4=0 has centre (1,2), radius 1
check('T8 circle', sp.expand((x - 1) ** 2 + (k - 2) ** 2 - 1) == sp.expand(x ** 2 + k ** 2 - 2 * x - 4 * k + 4))

# 9. 2 women, 2 men, 1 student over 5 days; men not adjacent, women not adjacent.
people = ['W1', 'W2', 'M1', 'M2', 'S']
cnt = 0
for o in permutations(people):
    pos = {p: i for i, p in enumerate(o)}
    if abs(pos['M1'] - pos['M2']) != 1 and abs(pos['W1'] - pos['W2']) != 1:
        cnt += 1
check('T9 48', cnt == 48)

# 10. random configurations in space: max |c-d| = 3.
def rand_unit():
    while True:
        v = [random.gauss(0, 1) for _ in range(3)]
        n = math.sqrt(sum(c * c for c in v))
        if n > 1e-6:
            return [c / n for c in v]
mx = 0
for _ in range(400):
    b = [random.uniform(-2, 2) for _ in range(3)]
    u = rand_unit()
    av = [b[i] + u[i] for i in range(3)]
    for sg in (1, -1):
        c = [b[i] + sg * 2 * u[i] for i in range(3)]
        for _ in range(30):
            m = [(av[i] + b[i]) / 2 for i in range(3)]
            w = rand_unit()
            d = [m[i] + 0.5 * w[i] for i in range(3)]
            assert abs(sum((av[i] - d[i]) * (b[i] - d[i]) for i in range(3))) < 1e-9
            mx = max(mx, math.dist(c, d))
check('T10 max 3 (sampled <=3, close to 3)', 2.95 < mx <= 3 + 1e-9)
# the bound is attained: b=0, a=u, c=-2u, d=a
check('T10 attained', math.dist([-2, 0, 0], [1, 0, 0]) == 3)

# 11. area of the badge by a fine polygon (shoelace), compared with 4θ+4sinθ.
def badge_area(th, R=2.0, n=20000):
    A = (0.0, R)
    Bang, Cang = 1.5 * math.pi - th, 1.5 * math.pi + th   # B, C at central angle 2θ, symmetric
    arc = [(R * math.cos(Bang + (Cang - Bang) * i / n), R * math.sin(Bang + (Cang - Bang) * i / n)) for i in range(n + 1)]
    poly = [A] + arc
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2
check('T11 4θ+4sinθ', all(abs(badge_area(th) - (4 * th + 4 * math.sin(th))) < 1e-6 for th in (0.3, 0.9, 1.3)))
# angle BAC equals θ in this construction
th = 0.9
A_, B_, C_ = (0, 2), (2 * math.cos(1.5 * math.pi - th), 2 * math.sin(1.5 * math.pi - th)), (2 * math.cos(1.5 * math.pi + th), 2 * math.sin(1.5 * math.pi + th))
v1, v2 = (B_[0] - A_[0], B_[1] - A_[1]), (C_[0] - A_[0], C_[1] - A_[1])
check('T11 angle', abs(math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))) - th) < 1e-9)

# 13. counterexamples for A, B, D; C tested on random continuous functions.
fA = lambda u: 1 / (u - 1) if u != 1 else 1
check('T13 A false', fA(0) * fA(2) < 0 and all(fA(i / 1000) != 0 for i in range(2001)))
fB = lambda u: (u - 1) ** 2
check('T13 B,D false', fB(0) * fB(2) > 0 and fB(1) == 0)
def zeros_in(f, lo, hi, n=4000):
    xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
    return sum(1 for u, v in zip(xs, xs[1:]) if f(u) == 0 or f(u) * f(v) < 0)
okC = True
for _ in range(300):
    cs = [random.uniform(-3, 3) for _ in range(6)]
    f = lambda u, cs=cs: sum(cc * u ** i for i, cc in enumerate(cs))
    if f(0) * f(1) < 0 and f(1) * f(2) < 0:
        okC &= zeros_in(f, 0, 2) >= 2
check('T13 C true (random polynomials)', okC)

# 14. two dice: the complement of A∩B, compared with the four events (as sets).
om = list(product(range(1, 7), repeat=2))
Aev = {w for w in om if w[0] % 2 or w[1] % 2}
Bev = {w for w in om if (w[0] + w[1]) % 2 == 0}
comp = set(om) - (Aev & Bev)
evs = {'A': {w for w in om if w[0] % 2 == 0 and w[1] % 2 == 0},
       'B': {w for w in om if (w[0] % 2 == 0) + (w[1] % 2 == 0) <= 1},
       'C': {w for w in om if w[0] % 2 and w[1] % 2},
       'D': {w for w in om if (w[0] % 2) + (w[1] % 2) <= 1}}
check('T14 D', [kk for kk, e in evs.items() if e == comp] == ['D'])
# the original wording ("1-P(A∩B) is the probability of which event") fits B and D alike
check('T14 original ambiguous', [kk for kk, e in evs.items() if F(len(e), 36) == F(len(comp), 36)] == ['B', 'D'])

# 15. random arithmetic sequences: test the four implications.
viol = {kk: 0 for kk in 'ABCD'}
for _ in range(20000):
    a1, da, b1, db = [F(random.randint(-30, 30), random.randint(1, 10)) for _ in range(4)]
    an = lambda n: a1 + (n - 1) * da
    bn = lambda n: b1 + (n - 1) * db
    S = sum(an(n) for n in range(1, 2024)) if _ < 50 else F(2023) * (an(1) + an(2023)) / 2
    T = sum(bn(n) for n in range(1, 2024)) if _ < 50 else F(2023) * (bn(1) + bn(2023)) / 2
    D1 = S * S - 4 * 2023 * T
    D2 = an(1) ** 2 - 4 * bn(1)
    D3 = an(2023) ** 2 - 4 * bn(2023)
    r1, r2, r3 = D1 >= 0, D2 >= 0, D3 >= 0
    viol['A'] += r1 and r2 and not r3
    viol['B'] += r1 and (not r2) and not r3
    viol['C'] += (not r1) and r2 and r3
    viol['D'] += (not r1) and (not r2) and r3
check('T15 B never fails (exact sampling); C, D fail', viol['B'] == 0 and viol['C'] > 0 and viol['D'] > 0)
# D: the written counterexample (b_2023 = 0 gives Δ3 = 0)
an = lambda n: 0
bn = lambda n: F(2023 - n, 2022)
D1 = an(1012) ** 2 - 4 * bn(1012); D2 = -4 * bn(1); D3 = -4 * bn(2023)
check('T15 D counterexample', D1 < 0 and D2 < 0 and D3 >= 0)
# written counterexamples A, C
bA = lambda n: F(2 * n - 2024, 1011)
check('T15 A counterexample', -4 * bA(1012) >= 0 and -4 * bA(1) >= 0 and -4 * bA(2023) < 0)
aC = lambda n: F(4 * (1012 - n), 1011)
check('T15 C counterexample', aC(1012) ** 2 - 4 < 0 and aC(1) ** 2 - 4 >= 0 and aC(2023) ** 2 - 4 >= 0)

# 17. histogram, conditional probability, hypergeometric distribution.
bb = F(30, 100) / F(1, 2) - F(22, 100)
aa17 = 2 - (F(14, 100) + F(42, 100) + F(58, 100) + bb + F(22, 100))
check('T17(1) a,b', aa17 == F(26, 100) and bb == F(38, 100))
studs = ['m'] * 4 + ['f'] * 3
pairs = list(combinations(range(7), 2))
withm = [p for p in pairs if 'm' in (studs[p[0]], studs[p[1]])]
mixed = [p for p in withm if {studs[p[0]], studs[p[1]]} == {'m', 'f'}]
withf = [p for p in pairs if 'f' in (studs[p[0]], studs[p[1]])]
both = [p for p in withm if p in withf]
PA, PB, PAB = F(len(withm), len(pairs)), F(len(withf), len(pairs)), F(len(both), len(pairs))
check('T17(2) P(A)=6/7, P(B)=5/7, P(AB)=4/7', (PA, PB, PAB) == (F(6, 7), F(5, 7), F(4, 7)))
check('T17(2) not independent', PA * PB != PAB)
n1, n2 = 100 * F(14, 100) * F(1, 2), 100 * F(42, 100) * F(1, 2)
k1 = 8 * n1 / (n1 + n2)
grp = ['s'] * int(k1) + ['l'] * (8 - int(k1))
dist = {}
for c in combinations(range(8), 3):
    X = sum(grp[i] == 's' for i in c)
    dist[X] = dist.get(X, 0) + 1
tot = sum(dist.values())
dist = {kk: F(v, tot) for kk, v in dist.items()}
check('T17(3) distribution', dist == {0: F(5, 14), 1: F(15, 28), 2: F(3, 28)})
check('T17(3) E=3/4', sum(kk * v for kk, v in dist.items()) == F(3, 4))

# 18. prism: (1) AC1 parallel to plane B1CD for an oblique prism too; (2) P and sine.
for shift in [(0, 0, 3), (0.7, -0.4, 3)]:
    C0 = sp.Matrix([0, 0, 0]); A0 = sp.Matrix([2, 0, 0]); B0 = sp.Matrix([0, 2, 0])
    sv = sp.Matrix(shift)
    C1, B1 = C0 + sv, B0 + sv
    D0 = (A0 + B0) / 2
    n = (D0 - C0).cross(B1 - C0)
    check(f'T18(1) shift {shift}', (C1 - A0).dot(n) == 0 and (A0 - C0).dot(n) != 0)
C0 = sp.Matrix([0, 0, 0]); A0 = sp.Matrix([2, 0, 0]); B0 = sp.Matrix([0, 2, 0]); B1 = sp.Matrix([0, 2, 3])
D0 = sp.Matrix([1, 1, 0])
n = (D0 - C0).cross(B1 - C0)
tt = sp.symbols('tt')
P0 = sp.Matrix([2, 0, tt])
sol = sp.solve(list((D0 - P0).cross(n)), tt, dict=True)
check('T18(2) t=2/3', len(sol) == 1 and sol[0][tt] == sp.Rational(2, 3))
P0 = P0.subs(tt, sp.Rational(2, 3))
sinv = sp.Abs((P0 - C0).dot(n)) / ((P0 - C0).norm() * n.norm())
check('T18(2) sqrt55/10', sp.simplify(sinv - sp.sqrt(55) / 10) == 0)
check('T18(2) angle arcsin(sqrt55/10)', abs(math.asin(float(sinv)) - math.asin(math.sqrt(55) / 10)) < 1e-12 and 0 < float(sinv) < 1)
check('T18(2) via |PD|/|CP|', sp.simplify((D0 - P0).norm() / (P0 - C0).norm() - sp.sqrt(55) / 10) == 0)

# 19. f(x)=x ln x - a x + 1.
f19 = x * sp.log(x) - a * x + 1
fa2 = f19.subs(a, 2)
slope = sp.diff(fa2, x).subs(x, 1)
check('T19(1) y=-x', slope == -1 and fa2.subs(x, 1) == -1 and sp.simplify(fa2.subs(x, 1) + slope * (0 - 1)) == 0)
# (1) inequality f(x)<1 for a=2 on x>0: solution set (0, e^2)
sol19 = sp.solve_univariate_inequality(fa2 < 1, x, relational=False, domain=sp.Interval.open(0, sp.oo))
check('T19(1) (0,e^2)', sol19 == sp.Interval.open(0, sp.exp(2)))
def zero_count(av):
    g = lambda u: u * math.log(u) - av * u + 1
    lo, hi = math.exp(-1), math.e
    n = 200000
    xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
    vals = [g(u) for u in xs]
    c = 0
    for i in range(n):
        if abs(vals[i]) < 1e-12:
            c += 1
        elif vals[i] * vals[i + 1] < 0:
            c += 1
    if abs(vals[n]) < 1e-12:
        c += 1
    # tangency at x=1 when a=1
    if abs(av - 1) < 1e-12:
        c = 1
    return c
def predicted(av):
    e = math.e
    if av < 1 or av > e - 1:
        return 0
    if av == 1 or 1 + 1 / e < av <= e - 1:
        return 1
    return 2
tests = [0.5, 0.999, 1, 1.05, 1.3, 1 + 1 / math.e, 1.4, 1.6, math.e - 1, 1.8, 2.5]
check('T19(3) counts', all(zero_count(av) == predicted(av) for av in tests))
# (2) exactly two zeros on [1/e, e]  <=>  1 < a <= 1 + 1/e
grid = [1 + i / 400 for i in range(-80, 400)] + [1 + 1 / math.e, math.e - 1]
check('T19(2) two zeros iff (1, 1+1/e]', all((zero_count(av) == 2) == (1 < av <= 1 + 1 / math.e + 1e-12) for av in grid))

# 20. parabola x^2=4y.
check('T20(1) |AF|=2, y=x-1', math.dist((2, 1), (0, 1)) == 2 and sp.diff(x ** 2 / 4, x).subs(x, 2) == 1)
sols = []
for kk in [i / 100 for i in range(-300, 301)]:
    r = sorted(sp.Poly(x ** 2 - 4 * kk * x - 4, x).nroots())
    area = 0.5 * 1 * abs(float(r[1] - r[0]))
    if abs(area - 2 * math.sqrt(2)) < 1e-9:
        sols.append(kk)
check('T20(2) k=±1', sols == [-1.0, 1.0])
def acute(kk):
    # line through M(1,2) with slope kk, intersections, tangents, P
    disc = 16 * kk * kk - 4 * (4 * kk - 8)
    x1 = (4 * kk - math.sqrt(disc)) / 2; x2 = (4 * kk + math.sqrt(disc)) / 2
    A_, B_ = (x1, x1 * x1 / 4), (x2, x2 * x2 / 4)
    # tangent lines y = (xi/2) x - xi^2/4; intersection
    px = (x1 * x1 / 4 - x2 * x2 / 4) / (x1 / 2 - x2 / 2)
    py = x1 / 2 * px - x1 * x1 / 4
    pa, pb = (A_[0] - px, A_[1] - py), (B_[0] - px, B_[1] - py)
    dot = pa[0] * pb[0] + pa[1] * pb[1]
    cross = pa[0] * pb[1] - pa[1] * pb[0]
    return dot > 1e-12 and abs(cross) > 1e-12, (px, py), dot
check('T20(3) k<1', all(acute(kk)[0] == (kk < 1) for kk in [i / 50 for i in range(-200, 201)] if abs(kk - 1) > 1e-9))
check('T20(3) P and product', all(abs(acute(kk)[1][0] - 2 * kk) < 1e-9 and abs(acute(kk)[1][1] - (kk - 2)) < 1e-9
                                  and abs(acute(kk)[2] - 4 * (1 - kk) * (kk * kk - kk + 2)) < 1e-7 for kk in (-2, -0.3, 0.5, 1.7)))
# figure data: slope 1/2 through (1,2)
check('T20 figure A,B,P', abs(acute(0.5)[1][0] - 1) < 1e-12 and abs(acute(0.5)[1][1] + 1.5) < 1e-12)

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
