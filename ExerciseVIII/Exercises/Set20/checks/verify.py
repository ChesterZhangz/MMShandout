#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 20.

Run: python3 Exercises/Set20/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical scans, sympy).
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import math
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. 45 students; build every possible pair of sets on a 45-element class
#    with |A|=26, |B|=21 and 8 outside A∪B: the overlap is forced.
over = [k for k in range(0, 22) if 45 - (26 + 21 - k) == 8]
check('T1 overlap 10', over == [10])

# 2. log5(4^x-11)-1 = log5(2^x-3): scan x on a fine grid for sign changes of
#    the difference inside the domain, then refine.
def g2(t):
    return math.log(4 ** t - 11, 5) - 1 - math.log(2 ** t - 3, 5)
dom = [1.75 + i / 10000 for i in range(1, 60000)]          # 4^x>11 needs x>1.73
dom = [t for t in dom if 4 ** t > 11 and 2 ** t > 3]
roots = [t for a_, t in zip(dom, dom[1:]) if g2(a_) == 0 or g2(a_) * g2(t) < 0]
check('T2 unique root x=2', len(roots) == 1 and abs(roots[0] - 2) < 1e-3 and abs(g2(2)) < 1e-12)

# 3. sin(pi/4-x)=3/5: both families of x give sin 2x = 7/25.
for u in (math.asin(0.6), math.pi - math.asin(0.6)):
    xx = math.pi / 4 - u
    check('T3 sin2x=7/25', abs(math.sin(2 * xx) - 7 / 25) < 1e-12)

# 4. assignments of 2 doctors and 4 nurses to two schools, 1+2 each.
cnt = 0
for d in permutations(['d1', 'd2']):
    for nurses in combinations(range(4), 2):
        cnt += 1
check('T4 12', cnt == 12)
# brute force over all maps person -> school
cnt = sum(1 for m in product((0, 1), repeat=6)
          if m[0] != m[1] and sum(1 for i in range(2, 6) if m[i] == 0) == 2)
check('T4 12 brute force', cnt == 12)

# 5. cos x = log_8 x: sign changes of h on (0,8] (x>8 impossible).
h = lambda t: math.cos(t) - math.log(t, 8)
N5 = 400000
pts = [8 * (i + 1) / N5 for i in range(N5)]
sc = sum(1 for a_, b_ in zip(pts, pts[1:]) if h(a_) * h(b_) < 0)
check('T5 three roots', sc == 3 and h(8) < 0 and all(h(t) < 0 for t in [8 + i / 10 for i in range(1, 200)]))
# no tangency: minimum of |h| away from the three roots is not tiny
check('T5 no double root', min(abs(h(t)) + abs(-math.sin(t) - 1 / (t * math.log(8))) for t in pts) > 1e-4)

# 6. coefficient of x^3 in (x^2+x-2)^4.
check('T6 40', sp.Poly(sp.expand((x ** 2 + x - 2) ** 4), x).coeff_monomial(x ** 3) == 40)
check('T6 factor', sp.expand((x + 2) ** 4 * (x - 1) ** 4 - (x ** 2 + x - 2) ** 4) == 0)

# 7. cylinder inscribed in the unit sphere: lateral area 2 pi r h, r^2+(h/2)^2=1.
best = max(2 * math.pi * math.sin(t) * 2 * math.cos(t) for t in [i * (math.pi / 2) / 100000 for i in range(100001)])
check('T7 2pi', abs(best - 2 * math.pi) < 1e-8)

# 8. three dice: P(A|B), enumerate 216 outcomes.
om = list(product(range(1, 7), repeat=3))
B = [o for o in om if o.count(2) == 1]
AB = [o for o in B if len(set(o)) == 3]
check('T8 4/5', F(len(AB), len(B)) == F(4, 5))

# 9. geometric a_n with q>0, a3+a1a5=6, a6=16; b_n = lam*3^n - a_n strictly increasing.
qq, a1s = sp.symbols('q a1', real=True)
sols = [s_ for s_ in sp.solve([a1s * qq ** 2 + a1s * a1s * qq ** 4 - 6, a1s * qq ** 5 - 16], [a1s, qq], dict=True)
        if s_[qq].is_real and s_[qq] > 0]
check('T9 a_n = 2^(n-2)', len(sols) == 1 and sols[0][qq] == 2 and sols[0][a1s] == sp.Rational(1, 2))
def incr9(lam, n=60):
    b = [lam * 3 ** k - F(2) ** (k - 2) for k in range(1, n + 1)]
    return all(p_ < q_ for p_, q_ in zip(b, b[1:]))
grid9 = [F(i, 7200) for i in range(0, 3601)]
good9 = [g for g in grid9 if incr9(g)]
check('T9 (1/12,+inf)', min(good9) > F(1, 12) and min(good9) - F(1, 12) <= F(1, 7200)
      and not incr9(F(1, 12)) and incr9(F(1, 2)) and incr9(F(5)))

# 10. tetrahedra from the cube's vertices: non-coplanar 4-subsets.
V = list(product((0, 1), repeat=3))
def vol(p, q, r, s):
    return sp.Matrix([[q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)], [s[i] - p[i] for i in range(3)]]).det()
tet = sum(1 for c in combinations(V, 4) if vol(*c) != 0)
check('T10 58', tet == 58 and math.comb(8, 4) - tet == 12)

# 11. y=kx on (0,1/3), y=9^(b-x) after; continuity at the peak (1/3,1).
b = sp.Rational(1, 3)
check('T11 b', sp.Integer(9) ** (b - sp.Rational(1, 3)) == 1)
tt = sp.solve(sp.Eq(9 ** (b - x), sp.Rational(1, 3)), x)
check('T11 50 min', len(tt) == 1 and sp.nsimplify(tt[0]) == sp.Rational(5, 6) and tt[0] * 60 == 50)
check('T11 below after', all(9 ** (1 / 3 - t) < 1 / 3 for t in [5 / 6 + i / 100 for i in range(1, 100)]))

# 13. which transformation of y=ln x gives y=ln(2x)?
ts = [0.3 + i / 7 for i in range(40)]
cand = {'A': lambda t: math.log(t / 2), 'B': lambda t: 2 * math.log(t),
        'C': lambda t: math.log(t + math.log(2)), 'D': lambda t: math.log(t) + math.log(2)}
right = [k for k, f in cand.items() if all(abs(f(t) - math.log(2 * t)) < 1e-12 for t in ts)]
check('T13 D', right == ['D'])

# 14. chi-square of the table and the four statements.
a_, b_, c_, d_ = 121, 162, 13, 43
n = a_ + b_ + c_ + d_
chi = F(n * (a_ * d_ - b_ * c_) ** 2, (a_ + b_) * (c_ + d_) * (a_ + c_) * (b_ + d_))
check('T14 chi2≈7.469 (original prints 7.468)', n == 339 and round(float(chi), 3) == 7.469)
stC = False                      # chi^2 does not give the probability that H0 holds
stB = F(d_, b_ + d_) > F(99, 100)  # sample rate of disease among smokers is 43/205
stA = float(chi) > 6.635         # reject H0 at alpha=0.01
stD = not (float(chi) > 2.706)   # "cannot infer at 0.1" would need chi^2<2.706
check('T14 only A', [stA, stB, stC, stD] == [True, False, False, False])

# 15. min_t |a+tb| = |a| sin(theta) = 1.
import random
random.seed(5)
worst = 0.0
for _ in range(200):
    th = random.uniform(0.05, math.pi - 0.05); la = random.uniform(0.2, 3); lb = random.uniform(0.2, 3)
    av = (la, 0.0); bv = (lb * math.cos(th), lb * math.sin(th))
    # ternary search for the minimum of the convex function t -> |a+tb|
    lo_, hi_ = -100.0, 100.0
    for _ in range(200):
        m1, m2 = lo_ + (hi_ - lo_) / 3, hi_ - (hi_ - lo_) / 3
        if math.hypot(av[0] + m1 * bv[0], av[1] + m1 * bv[1]) < math.hypot(av[0] + m2 * bv[0], av[1] + m2 * bv[1]):
            hi_ = m2
        else:
            lo_ = m1
    mval = math.hypot(av[0] + lo_ * bv[0], av[1] + lo_ * bv[1])
    worst = max(worst, abs(mval - la * math.sin(th)))
check('T15 min |a+tb| = |a| sin theta', worst < 1e-9)
# claim 1: |a|=2 admits theta=pi/6 and 5pi/6 (not unique); claim 2: theta fixes |a|.
check('T15 claim1 false', abs(2 * math.sin(math.pi / 6) - 1) < 1e-12 and abs(2 * math.sin(5 * math.pi / 6) - 1) < 1e-12)
check('T15 claim2 true', all(abs(1 / math.sin(t) * math.sin(t) - 1) < 1e-12 for t in (0.3, 1.2, 2.5)))

# 17. data of the original problem.
data = [1, 9, 5, 6, 2, 3, 8, 5, 3, 4, 2, 6, 10, 5, 5, 2, 1, 7, 6, 6]
freq = {v: data.count(v) for v in range(1, 11)}
check('T17 chart counts', freq == {1: 2, 2: 3, 3: 2, 4: 1, 5: 4, 6: 4, 7: 1, 8: 1, 9: 1, 10: 1})
mean = F(sum(data), 20)
var = sum((F(v) - mean) ** 2 for v in data) / 20
check('T17(1) mean 4.8, var 6.26', mean == F(24, 5) and var == F(626, 100))
p = F(sum(1 for v in data if v > 8), 20)
check('T17(2) p=0.1', p == F(1, 10))
P1 = sum(1 for o in product((0, 1), repeat=4) if sum(o) == 1 for _ in [0]) * p * (1 - p) ** 3
Pge1 = 1 - (1 - p) ** 4
check('T17(2) 0.2916, 0.3439', P1 == F(2916, 10000) and Pge1 == F(3439, 10000))
def total(k):
    groups = 1000 // k
    q = (1 - p) ** k
    return groups * (1 * q + (k + 1) * (1 - q))
check('T17(3) 593.9 vs 609.51', total(4) == F(5939, 10) and total(5) == F(60951, 100) and total(4) < total(5))
# simulation of scheme expectations as a second route
random.seed(1)
def sim(k, reps=4000):
    s = 0
    for _ in range(reps):
        for _ in range(1000 // k):
            inf = any(random.random() < 0.1 for _ in range(k))
            s += 1 + (k if inf else 0)
    return s / reps
check('T17(3) simulation agrees', abs(sim(4) - 593.9) < 3 and abs(sim(5) - 609.51) < 3)

# 18. square prism side a=1, height h from the angle condition.
hh = sp.symbols('h', positive=True)
A = sp.Matrix([0, 0, 0]); Bq = sp.Matrix([1, 0, 0]); C = sp.Matrix([1, 1, 0]); D = sp.Matrix([0, 1, 0])
B1 = sp.Matrix([1, 0, hh]); C1 = sp.Matrix([1, 1, hh]); D1 = sp.Matrix([0, 1, hh]); A1 = sp.Matrix([0, 0, hh])
M = (B1 + C1) / 2; Nn = (C1 + D1) / 2
cosang = sp.Abs((Nn - M).dot(B1 - A)) / ((Nn - M).norm() * (B1 - A).norm())
hs = [s for s in sp.solve(sp.Eq(cosang ** 2, sp.Rational(1, 10)), hh) if s > 0]
check('T18 h=2a', hs == [2])
sub = {hh: 2}
check('T18(1) AM perp B1N', sp.simplify((M - A).dot(Nn - B1)).subs(sub) == 0)
# dihedral angle C-MN-C1 by projecting C and C1 perpendicular to MN.
Ms, Ns, Cs, C1s = [v.subs(sub) for v in (M, Nn, C, C1)]
e = (Ns - Ms) / (Ns - Ms).norm()
u = Cs - Ms; w = C1s - Ms
u = u - u.dot(e) * e; w = w - w.dot(e) * e
ang = sp.acos(sp.simplify(u.dot(w) / (u.norm() * w.norm())))
check('T18(2) arctan 4sqrt2', abs(float(ang) - math.atan(4 * math.sqrt(2))) < 1e-12)

# 19. f(x)=log2 x.
f = lambda t: math.log2(t)
ok1 = [t for t in [i / 1000 for i in range(1, 5000)] if t > 1 and f(t - 1) + f(t + 1) < 1 + f(t)]
check('T19(1) (1,1+sqrt2)', abs(min(ok1) - 1.001) < 1e-9 and abs(max(ok1) - (1 + math.sqrt(2))) < 1e-3)
def exists19(m):
    # 2 log2(x+m) = log2 x + log2(x+4) with x>0, x+m>0: scan x and look for sign changes
    xs = [10 ** (k / 200) for k in range(-1200, 1201)]
    vals = [(t, 2 * f(t + m) - f(t) - f(t + 4)) for t in xs if t + m > 0]
    return any(v == 0 or v * w < 0 for (_, v), (_, w) in zip(vals, vals[1:]))
ms_ok = [m / 50 for m in range(-150, 250) if exists19(m / 50)]
check('T19(2) (0,2)', ms_ok and min(ms_ok) == 0.02 and max(ms_ok) == 1.98)
m_ = sp.symbols('m', real=True)
check('T19(2) x=m^2/(4-2m)', sp.simplify(((m_ ** 2 / (4 - 2 * m_)) + m_) ** 2 - (m_ ** 2 / (4 - 2 * m_)) * (m_ ** 2 / (4 - 2 * m_) + 4)) == 0)

# 20. (1) point (2, sqrt2) on x^2/2 - y^2/b^2 = 1.
b2 = sp.solve(sp.Eq(sp.Integer(4) / 2 - 2 / sp.Symbol('B', positive=True), 1))[0]
check('T20(1) e=sqrt2', b2 == 2 and sp.sqrt((2 + b2) / 2) == sp.sqrt(2))
# (2) b=2: scan the first-quadrant branch x=sqrt2 cosh t, y=2 sinh t for isosceles PA1A2.
a = math.sqrt(2); A1p = (-a, 0.0); A2p = (a, 0.0)
def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])
hits = []
ts20 = [i / 20000 for i in range(1, 80001)]
def iso(t):
    P_ = (a * math.cosh(t), 2 * math.sinh(t))
    d1, d2, d0 = dist(P_, A1p), dist(P_, A2p), 2 * a
    return (d1 - d2, d1 - d0, d2 - d0)
prev = iso(ts20[0])
for t in ts20[1:]:
    cur = iso(t)
    for k in range(3):
        if prev[k] * cur[k] < 0:
            hits.append((k, t))
    prev = cur
check('T20(2) only PA2=A1A2', [k for k, _ in hits] == [2])
tP = hits[0][1]
check('T20(2) P', abs(a * math.cosh(tP) - 5 * math.sqrt(2) / 3) < 1e-3 and abs(2 * math.sinh(tP) - 8 / 3) < 1e-3)
Pex = (5 * sp.sqrt(2) / 3, sp.Rational(8, 3))
check('T20(2) exact', sp.simplify(Pex[0] ** 2 / 2 - Pex[1] ** 2 / 4 - 1) == 0
      and sp.simplify((Pex[0] - sp.sqrt(2)) ** 2 + Pex[1] ** 2 - 8) == 0)
# (3) lines through F2(sqrt6,0) meeting the right branch twice; equilateral F1MN?
c = math.sqrt(6); F1p = (-c, 0.0)
def chord(mm):
    # x = mm*y + c ; (2mm^2-1) y^2 + 4 sqrt6 mm y + 8 = 0
    A_ = 2 * mm * mm - 1; B_ = 4 * c * mm; C_ = 8.0
    if abs(A_) < 1e-12:
        return None
    disc = B_ * B_ - 4 * A_ * C_
    if disc <= 0:
        return None
    ys = [(-B_ + s * math.sqrt(disc)) / (2 * A_) for s in (1, -1)]
    P_ = [(mm * y + c, y) for y in ys]
    if any(p_[0] <= 0 for p_ in P_):
        return None
    return P_
eq = []
for i in range(-7070, 7071):
    mm = i / 10000                                   # right-branch chords need mm^2 < 1/2
    P_ = chord(mm)
    if P_ is None:
        continue
    M_, N_ = P_
    s1, s2, s3 = dist(F1p, M_), dist(F1p, N_), dist(M_, N_)
    eq.append((max(s1, s2, s3) - min(s1, s2, s3), mm))
best = min(eq)
check('T20(3) only x=sqrt6', best[1] == 0 and all(v > 1e-3 for v, mm in eq if abs(mm) > 0.01))
Mv = (c, 2 * math.sqrt(2)); Nv = (c, -2 * math.sqrt(2))
check('T20(3) equilateral', abs(dist(F1p, Mv) - 4 * math.sqrt(2)) < 1e-12 and abs(dist(Mv, Nv) - 4 * math.sqrt(2)) < 1e-12)

bad = [n_ for n_, c_ in ok if not c_]
for n_, c_ in ok:
    print(('PASS ' if c_ else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
