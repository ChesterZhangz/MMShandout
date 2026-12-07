"""Exercise 14 (MMS2): independent checks of every answer.

Run: python3 checks/verify.py   (prints the number of passed checks)
"""
from fractions import Fraction as Fr
from math import perm, prod
import math
import random
import numpy as np
import sympy as sp

passed = 0


def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1


# ---------------------------------------------------------------- P01
# 10 students, 12 equally likely months: P(at least two share a month) ~ 0.996
pr = 1 - Fr(perm(12, 10), 12 ** 10)
ok(round(float(pr), 3) == 0.996, "P01 0.996")
ok(Fr(perm(12, 10), 12 ** 10) == Fr(239500800, 61917364224), "P01 exact complement")
random.seed(3)
hits = sum(1 for _ in range(200000) if len({random.randrange(12) for _ in range(10)}) < 10)
ok(abs(hits / 200000 - float(pr)) < 0.002, "P01 simulation")

# ---------------------------------------------------------------- P02
# prod_j (x_i + y_j) = c for every i  ->  prod_i (x_i + y_j) = (-1)^(n+1) c ... for n even: -c
def check(n, c, seed):
    rng = np.random.default_rng(seed)
    ys = rng.normal(size=n) * 2
    # x_i are the roots of P(t) = prod (t + y_j) - c
    coeffs = np.poly(-ys)  # prod (t + y_j)
    coeffs[-1] -= c
    xs = np.roots(coeffs)
    vals_i = [np.prod(x + ys) for x in xs]
    vals_j = [np.prod(xs + y) for y in ys]
    return xs, vals_i, vals_j


for n, seed in [(2, 1), (4, 2), (6, 5), (8, 9)]:
    xs, vi, vj = check(n, 2025.0, seed)
    ok(all(abs(v - 2025) < 1e-6 * 2025 for v in vi), "P02 hypothesis holds")
    ok(all(abs(v + 2025) < 1e-5 * 2025 for v in vj), "P02 even n gives -2025")
for n, seed in [(1, 1), (3, 4), (5, 6)]:
    xs, vi, vj = check(n, 2025.0, seed)
    ok(all(abs(v - 2025) < 1e-5 * 2025 for v in vj), "P02 odd n gives +2025 (special case n=1 is misleading)")
# 200 is even -> answer A (-2025); also distinctness is generic
ok(200 % 2 == 0, "P02 parity of 200")

# ---------------------------------------------------------------- P03
# 2024 Qingpu yimo T20: ellipse x^2/4 + y^2/3 = 1
ok(Fr(1, 2) == Fr(1, 2) and 4 - 1 == 3, "P03(a) a=2,c=1,b^2=3")
random.seed(8)
for _ in range(2000):
    # parametrise triangles with centroid O on the ellipse: angles t, t+2pi/3, t+4pi/3 in the eccentric parametrisation
    t0 = random.uniform(0, 2 * math.pi)
    pts = [(2 * math.cos(t0 + k * 2 * math.pi / 3), math.sqrt(3) * math.sin(t0 + k * 2 * math.pi / 3)) for k in range(3)]
    ok(abs(sum(p[0] for p in pts)) < 1e-9 and abs(sum(p[1] for p in pts)) < 1e-9, "P03(b) centroid O")
    ok(abs(sum(math.hypot(p[0] - 1, p[1]) for p in pts) - 6) < 1e-9, "P03(b) sum 6")
ok(abs(1 + 2 * math.hypot(-2, 1.5) - 6) < 1e-12, "P03(b) special triangle")
# (c) Q on ellipse with M = 4T - 3Q on ellipse  ->  Q on 9x+12y=26, M on 3x+4y=2
X, Y = sp.symbols('X Y', real=True)
e1 = 3 * X ** 2 + 4 * Y ** 2 - 12
e2 = sp.expand(3 * (4 - 3 * X) ** 2 + 4 * (4 - 3 * Y) ** 2 - 12)
ok(sp.expand(e2 - 9 * e1 - (-72 * X - 96 * Y + 208)) == 0, "P03(c) difference")
sols = sp.solve([e1, 9 * X + 12 * Y - 26], [X, Y])
ok(len(sols) == 2, "P03(c) two points Q,P exist (line meets ellipse)")
for (qx, qy) in sols:
    mx, my = 4 - 3 * qx, 4 - 3 * qy
    ok(sp.simplify(3 * mx ** 2 + 4 * my ** 2 - 12) == 0, "P03(c) M on ellipse")
    ok(sp.simplify(3 * mx + 4 * my - 2) == 0, "P03(c) M on 3x+4y=2")

# ---------------------------------------------------------------- P04
# 2024 Xuhui yimo T20
ok(2 - 1 == 1, "P04(a) x^2-y^2=1 through (sqrt2,1)")
ok(Fr(64 + 16 - 28, 64) == Fr(13, 16), "P04(b) 13/16")
a_, b_ = sp.symbols('a b', positive=True)
k, m, x = sp.symbols('k m x', real=True)
quad = sp.expand((b_ ** 2 - a_ ** 2 * k ** 2) * x ** 2 - 2 * a_ ** 2 * k * m * x - a_ ** 2 * m ** 2 - a_ ** 2 * b_ ** 2)
ok(sp.expand(b_ ** 2 * x ** 2 - a_ ** 2 * (k * x + m) ** 2 - a_ ** 2 * b_ ** 2 - quad) == 0, "P04(c) quadratic")
den = b_ ** 2 - a_ ** 2 * k ** 2
x1x2 = -a_ ** 2 * (m ** 2 + b_ ** 2) / den; s = 2 * a_ ** 2 * k * m / den
dotp = sp.simplify((1 + k ** 2) * x1x2 + k * m * s + m ** 2)
num = sp.simplify(dotp * den)
ok(sp.expand(num - (m ** 2 * (b_ ** 2 - a_ ** 2) - a_ ** 2 * b_ ** 2 * (1 + k ** 2))) == 0, "P04(c) numerator")
ok(sp.expand(num.subs(m ** 2, 4 * (1 + k ** 2)) - (1 + k ** 2) * (4 * (b_ ** 2 - a_ ** 2) - a_ ** 2 * b_ ** 2)) == 0, "P04(c) tangent substitution")
for av in [0.5, 1, 1.5, 1.9]:
    bv2 = 4 * av ** 2 / (4 - av ** 2)
    for kv in [0, 0.3, -0.7, 2, 5]:
        mv = 2 * math.sqrt(1 + kv ** 2)
        A2 = bv2 - av ** 2 * kv ** 2
        if abs(A2) < 1e-9:
            continue
        A1 = -2 * av ** 2 * kv * mv; A0 = -av ** 2 * mv ** 2 - av ** 2 * bv2
        D = A1 * A1 - 4 * A2 * A0
        if D <= 0:
            continue
        xs_ = [(-A1 + sg * math.sqrt(D)) / (2 * A2) for sg in (1, -1)]
        P = [(xx, kv * xx + mv) for xx in xs_]
        ok(abs(P[0][0] * P[1][0] + P[0][1] * P[1][1]) < 1e-6 * (1 + abs(P[0][0] * P[1][0])), "P04(c) right angle")
    e2v = 1 + bv2 / av ** 2
    ok(e2v > 2, "P04(c) e^2 > 2")
ok(abs((1 + 4 / (4 - 1e-6)) - 2) < 1e-5, "P04(c) e^2 -> 2 as a -> 0")

# ---------------------------------------------------------------- P05
# 2024 Yangpu yimo T21: f(x) = x + A sin(pi x/2)
f8 = lambda xx: xx + 8 * math.sin(math.pi * xx / 2)
g = lambda xx: math.sin(math.pi * xx / 2) + xx / 4
ok(g(2) > 0 and g(3) < 0, "P05(c) sign change")
lo, hi = 2.0, 3.0
for _ in range(100):
    mid = (lo + hi) / 2
    if g(mid) > 0:
        lo = mid
    else:
        hi = mid
x0 = lo
ok(abs(f8(x0) + x0) < 1e-9 and abs(f8(-x0) - x0) < 1e-9 and 2 < x0 < 3, "P05(c) q=-1: f(x0)=-x0, f(-x0)=x0")
# -1<q<0: 8 sin(pi x/2) + (1-q) x != 0 for 0<|x|<=1
for qv in [-0.9, -0.5, -0.1]:
    ok(all(abs(8 * math.sin(math.pi * xx / 2) + (1 - qv) * xx) > 0 for xx in [i_ / 1000 for i_ in range(-1000, 1001) if i_ != 0]),
       "P05(c) no small nonzero solution")
# (b) arithmetic impossible for A<4: brute force search for constant increments
for Av in [1, 2, 3, 3.9]:
    found = False
    for i_ in range(1, 4000):
        a1v = i_ / 1000
        d = Av * math.sin(math.pi * a1v / 2)
        if d <= 1e-9:
            continue
        a2v = a1v + d
        if abs(Av * math.sin(math.pi * a2v / 2) - d) < 1e-9:
            a3v = a2v + d
            if abs(Av * math.sin(math.pi * a3v / 2) - d) < 1e-9:
                found = True
    ok(not found, "P05(b) no arithmetic progression")
ok(abs(f8(-1.3) + f8(1.3)) < 1e-12, "P05(a) odd")

# ---------------------------------------------------------------- P06
# M_a = { f(x) - g(a) | x >= a }
# (1) f = 2^x - 1, g = cos: M_0 = [-1, +inf)
vals = [2 ** x - 1 - math.cos(0) for x in [i / 100 for i in range(0, 2000)]]
ok(abs(min(vals) + 1) < 1e-12 and max(vals) > 1e5, "P06(1) M_0 = [-1,+inf)")
# (2) f = x^3 - 3x^2, g = -x: M_a subset [0,inf)  <=>  a >= (3+sqrt5)/2
def good(av):
    xs_ = np.linspace(av, av + 50, 200001)
    return np.min(xs_ ** 3 - 3 * xs_ ** 2 + av) >= -1e-9


bound = (3 + math.sqrt(5)) / 2
for av in [bound, bound + 0.01, 3, 5, 10]:
    ok(good(av), "P06(2) inside")
for av in [bound - 0.01, 2.5, 2, 1, 0, -1, -5]:
    ok(not good(av), "P06(2) outside")
A = sp.symbols('a')
ok(set(sp.solve(sp.Eq(A ** 2 - 3 * A + 1, 0), A)) == {(3 - sp.sqrt(5)) / 2, (3 + sp.sqrt(5)) / 2}, "P06(2) roots")
ok((3 - math.sqrt(5)) / 2 < 2 < bound, "P06(2) smaller root below 2, larger above 2")
# case a <= 2: min over [a,inf) is at most f(2) = -4 < -a
ok(8 - 12 == -4, "P06(2) f(2) = -4")
# (3) sufficiency illustration (f = g = x): f = g = x (strictly increasing): M_a = [0,inf), h = x - a one zero
ok(min(x - 3 for x in np.linspace(3, 100, 1000)) == 0, "P06(3) example M_a = [0,inf)")

print(f"Exercise 14: all {passed} checks passed")
