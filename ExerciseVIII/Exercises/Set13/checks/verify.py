#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 13.

Run: python3 Exercises/Set13/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, coordinates).
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, sin, cos, pi, sqrt, exp, isclose
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)

# 1. A={1,2,3,4}, B={x | 2/x>1}: test each element of A.
check('T1 {1}', [a for a in (1, 2, 3, 4) if F(2, a) > 1] == [1])

# 2. min of |x-3|+|5-x| on a fine grid, attained on [3,5].
vals = [(abs(t / 100 - 3) + abs(5 - t / 100), t / 100) for t in range(-500, 1500)]
mn = min(v for v, _ in vals)
check('T2 min 2', isclose(mn, 2) and all(3 - 1e-9 <= t <= 5 + 1e-9 for v, t in vals if isclose(v, 2)))

# 3. sin a = 1/2 in (0, pi).
sol = sp.solveset(sp.Eq(sp.sin(x), sp.Rational(1, 2)), x, sp.Interval.open(0, sp.pi))
check('T3 {pi/6, 5pi/6}', sol == sp.FiniteSet(sp.pi / 6, 5 * sp.pi / 6))

# 4. z1=1+i, z2=i z1: distance of the points.
z1 = 1 + 1j; z2 = 1j * z1
check('T4 |Z1Z2|=2', isclose(abs(z2 - z1), 2))

# 5. domain of lg(3x+1)+sqrt(1-x): test a fine grid of x, compare with (-1/3, 1].
def defined(t):
    return 3 * t + 1 > 0 and 1 - t >= 0
grid5 = [F(i, 600) for i in range(-1200, 1201)]
check('T5 (-1/3,1]', all(defined(t) == (F(-1, 3) < t <= 1) for t in grid5) and defined(F(1)) and not defined(F(-1, 3)))

# 6. expand (1+x)^m+(1+x)^n for all m+n=12 and read the coefficients.
c2 = []
for m in range(1, 12):
    p = sp.Poly(sp.expand((1 + x) ** m + (1 + x) ** (12 - m)), x)
    if p.coeff_monomial(x) == 12:
        c2.append(p.coeff_monomial(x ** 2))
check('T6 min 30', min(c2) == 30)

# 7. x+3y=xy, x,y>0  =>  y=x/(x-3), x>3; minimise x+y numerically.
best = min(t + t / (t - 3) for t in [3 + i / 10000 for i in range(1, 200000)])
check('T7 4+2sqrt3', isclose(best, 4 + 2 * sqrt(3), abs_tol=1e-6))

# 8. play out the remaining games (at most two) of a best-of-three after A won game 1.
winA = F(0)
for g in product('AB', repeat=2):
    score = {'A': 1, 'B': 0}
    for r in g:
        if max(score.values()) == 2:
            break
        score[r] += 1
    if score['A'] == 2:
        winA += F(1, 4)
check('T8 75', 100 * winA == 75)

# 9. list the divisors of 2025 by trial division; test squares with isqrt.
from math import isqrt
divs = [d for d in range(1, 2026) if 2025 % d == 0]
sq = [d for d in divs if isqrt(d) ** 2 == d]
check('T9 2/5', len(divs) == 15 and F(len(sq), len(divs)) == F(2, 5))

# 10. all 0/1 sequences of length 8 with no two adjacent ones.
gap = [q for q in product((0, 1), repeat=8) if all(not (u == 1 and v == 1) for u, v in zip(q, q[1:]))]
check('T10 55', len(gap) == 55)
check('T10 examples', all(all(not (u == 1 and v == 1) for u, v in zip(q, q[1:])) for q in ((1, 0, 1, 0), (0, 0, 1))))

# 11. profit L(q)=pq-C maximised over a grid of q.
L = lambda q: (24200 - q * q / 5) * q - (50000 + 200 * q)
qs = [i / 10 for i in range(1, 6001)]
check('T11 q=200', isclose(max(qs, key=L), 200))

# 13. a+c>b+d versus (a>b and c>d): random search in both directions.
import random
random.seed(13)
nec = suf = True
for _ in range(20000):
    a, b, c, d = (random.randint(-5, 5) for _ in range(4))
    if a > b and c > d and not a + c > b + d:
        nec = False
    if a + c > b + d and not (a > b and c > d):
        suf = False
check('T13 B (necessary, not sufficient)', nec and not suf)

# 14. y=(x^2-1)e^x: signs used to exclude A, B, D; extreme points; the drawn
#     distractors (coordinates in content.tex) violate them.
y14 = lambda t: (t * t - 1) * exp(t)
dy = sp.diff((x ** 2 - 1) * sp.exp(x), x)
crit = sorted(float(r) for r in sp.solve(sp.simplify(dy / sp.exp(x)), x))
check('T14 critical points', isclose(crit[0], -1 - sqrt(2)) and isclose(crit[1], -1 + sqrt(2)))
check('T14 y>0 for x<-1 and x>1', all(y14(-1 - k / 10) > 0 for k in range(1, 60)) and all(y14(1 + k / 10) > 0 for k in range(1, 30)))
drawnA_right = -0.36          # A at x=2.4
drawnB_left = -2.2            # B at x=-2.25
drawnD_left = -1.7            # D at x=-2.8
check('T14 C (A, B, D excluded)', drawnA_right < 0 and drawnB_left < 0 and drawnD_left < 0 and isclose(y14(crit[0]), 0.4318, abs_tol=1e-3))

# 15. coordinates: C origin, A=(u,0,0), B=(0,v,0), u^2+v^2=4, AA1=2.
def solid(u, v):
    C = sp.Matrix([0, 0, 0]); A = sp.Matrix([u, 0, 0]); B = sp.Matrix([0, v, 0])
    A1 = A + sp.Matrix([0, 0, 2]); C1 = sp.Matrix([0, 0, 2])
    return A, B, C, A1, C1
okA = okB = okD = True
for u in (sp.Rational(1, 2), 1, sp.sqrt(2), sp.Rational(3, 2), sp.Rational(19, 10)):
    v = sp.sqrt(4 - u ** 2)
    A, B, C, A1, C1 = solid(u, v)
    # A: BC perpendicular to plane A1ACC1 (normal along y).
    okA &= (C - B).dot(A - C) == 0 and (C - B).dot(C1 - C) == 0
    # B: four right angles of tetrahedron A1C1CB.
    ang = [(A1 - C1).dot(C - C1), (C1 - C).dot(B - C), (A1 - C).dot(B - C), (A1 - C1).dot(B - C1)]
    okB &= all(sp.simplify(a) == 0 for a in ang)
    # D: feet E on A1B and F on A1C from A; A1B perpendicular to AE and to AF.
    def foot(P, Q, R):   # foot from P to line QR
        d = R - Q; s = (P - Q).dot(d) / d.dot(d); return Q + s * d
    E = foot(A, A1, B); Fp = foot(A, A1, C)
    okD &= sp.simplify((B - A1).dot(E - A)) == 0 and sp.simplify((B - A1).dot(Fp - A)) == 0
check('T15 A, B, D true', okA and okB and okD)
uu = sp.symbols('u', positive=True)
Vol = sp.Rational(1, 3) * 2 * uu * sp.sqrt(4 - uu ** 2) * 1
vmax = max(float(Vol.subs(uu, k / 1000)) for k in range(1, 2000))
check('T15 C false: max 4/3', isclose(vmax, 4 / 3, abs_tol=1e-5))

# 17. (1) frequencies; (2) mean and variance from the 20 raw values.
a17, b17, c17 = 1 - F(2, 10) - F(45, 100) - F(3, 20) - F(2, 20), F(3, 20), F(2, 20)
check('T17(1)', (a17, b17, c17) == (F(1, 10), F(15, 100), F(1, 10)))
counts = {1: a17 * 20, 2: F(2, 10) * 20, 3: F(45, 100) * 20, 4: b17 * 20, 5: c17 * 20}
raw = [g for g, n in counts.items() for _ in range(int(n))]
mean = F(sum(raw), len(raw))
var = sum((F(r) - mean) ** 2 for r in raw) / len(raw)
check('T17(2) mean 2.95, variance 1.1475', len(raw) == 20 and mean == F(295, 100) and var == F(11475, 10000))
# (3) simulate the two plans item by item over the 20 sample items (sample
#     frequencies as probabilities): plan 1 inspects (0.5 each) and prices by
#     grade, plan 2 sells every item at 5.
price1 = {1: 2, 2: 2, 3: 5, 4: 10, 5: 10}
plan1 = F(sum(price1[g] for g in raw) - F(1, 2) * len(raw), len(raw))
plan2 = F(5)
check('T17(3) E1=4.85 < 5: plan 2', plan1 == F(485, 100) and plan2 > plan1)

# 18. coordinates with C at the origin; dihedral angle B1-CD-C1 via a
#     perpendicular dropped inside each face to the edge CD.
C = sp.Matrix([0, 0, 0]); A = sp.Matrix([2, 0, 0]); B = sp.Matrix([0, 2, 0])
C1 = sp.Matrix([0, 0, 2]); B1 = sp.Matrix([0, 2, 2]); A1 = A + sp.Matrix([0, 0, 2]); D = (A + A1) / 2
check('T18(1)', (B - C).dot(A - C) == 0 and (B - C).dot(C1 - C) == 0)
d = D - C
def perp(P):   # component of CP perpendicular to the edge CD
    w = P - C; return w - w.dot(d) / d.dot(d) * d
u1, u2 = perp(B1), perp(C1)
cosang = u1.dot(u2) / (u1.norm() * u2.norm())
check('T18(2) angle arccos(2/3) (acute)', sp.simplify(cosang - sp.Rational(2, 3)) == 0)

# 19. (1) monotonicity of sin x - x/2 on [0,pi] by sampling; (2) the largest a
#     with sin x >= a x on [0,pi/2] is min sin x / x = 2/pi; check both sides.
f1 = lambda t: sin(t) - t / 2
xs = [pi * i / 4000 for i in range(4001)]
peak = max(xs, key=f1)
check('T19(1) max at pi/3', isclose(peak, pi / 3, abs_tol=1e-3) and isclose(f1(peak), sqrt(3) / 2 - pi / 6, abs_tol=1e-6))
check('T19(1) monotone', all(f1(s) < f1(t) for s, t in zip(xs, xs[1:]) if t <= pi / 3) and all(f1(s) > f1(t) for s, t in zip(xs, xs[1:]) if s >= pi / 3))
grid = [pi / 2 * i / 20000 for i in range(1, 20001)]
amax = min(sin(t) / t for t in grid)
check('T19(2) a<=2/pi', isclose(amax, 2 / pi, abs_tol=1e-9)
      and all(sin(t) - (2 / pi) * t >= -1e-12 for t in grid)
      and any(sin(t) - (2 / pi + 1e-4) * t < 0 for t in grid))

# 20. (1) ellipse; (2) sample T; (3) intersect y=x/2+t numerically, test the angle.
a20, c20 = 2, sqrt(3)
check('T20(1)', isclose(c20 / a20, sqrt(3) / 2) and isclose(a20 ** 2 - c20 ** 2, 1))
vals20 = []
for k in range(0, 3600):
    th = k * pi / 1800; tx, ty = 2 * cos(th), sin(th)
    for t in (-3, 0.5, 2):
        PT = (tx, ty - t); v = ((-c20 - tx) - (c20 - tx), 0)
        vals20.append(PT[0] * v[0] + PT[1] * v[1])
check('T20(2) [-4sqrt3,4sqrt3]', isclose(min(vals20), -4 * sqrt(3)) and isclose(max(vals20), 4 * sqrt(3)))
def acute(t):
    # x^2/4+(x/2+t)^2=1  <=>  x^2/2 + t x + t^2 - 1 = 0
    A2, B2, C2 = .5, t, t * t - 1
    disc = B2 * B2 - 4 * A2 * C2
    if disc <= 0:
        return False
    r = sqrt(disc)
    P = [((-B2 + s * r) / (2 * A2)) for s in (1, -1)]
    Q = [(p, p / 2 + t) for p in P]
    dot = Q[0][0] * Q[1][0] + Q[0][1] * Q[1][1]
    cross = Q[0][0] * Q[1][1] - Q[0][1] * Q[1][0]
    return dot > 0 and abs(cross) > 1e-12
ts = [i / 1000 for i in range(-2000, 2001)]
pred = lambda t: 1 < t * t < 2
check('T20(3) (-sqrt2,-1)U(1,sqrt2)', all(acute(t) == pred(t) for t in ts if abs(abs(t) - 1) > 1e-9 and abs(abs(t) - sqrt(2)) > 1e-6))

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
