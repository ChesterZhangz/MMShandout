"""Exercise 11 (MMS2): independent checks of every answer.

Run: python3 checks/verify.py   (prints the number of passed checks)
"""
from fractions import Fraction as Fr
import math
import random
import sympy as sp

passed = 0


def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1


# ---------------------------------------------------------------- P01
# f(x)=sin^2 x + a cos x, max = 3  <=>  a = 3 or a = -3.
def maxf(a):
    cands = [Fr(-1), Fr(1)]
    v = Fr(a) / 2
    if -1 <= v <= 1:
        cands.append(v)
    return max(-t * t + Fr(a) * t + 1 for t in cands)


ok(maxf(3) == 3 and maxf(-3) == 3, "P01 a=+-3 give max 3")
grid = [Fr(i, 100) for i in range(-1000, 1001)]
ok([a for a in grid if maxf(a) == 3] == [Fr(-3), Fr(3)], "P01 only +-3 on grid")
a = math.sqrt(8)
m = max(math.sin(x) ** 2 + a * math.cos(x) for x in [i * 2 * math.pi / 20000 for i in range(20000)])
ok(abs(m - a) < 1e-6 and abs(m - 3) > 0.1, "P01 a=2sqrt2 gives max 2sqrt2, rejected")
for a in [3, -3]:
    m = max(math.sin(x) ** 2 + a * math.cos(x) for x in [i * 2 * math.pi / 20000 for i in range(20000)])
    ok(abs(m - 3) < 1e-9, "P01 numeric max")

# ---------------------------------------------------------------- P02
# 2023 New Gaokao I T19: f(x)=a(e^x+a)-x
x, a = sp.symbols('x a', real=True)
f = a * (sp.exp(x) + a) - x
ok(sp.simplify(sp.diff(f, x) - (a * sp.exp(x) - 1)) == 0, "P02 derivative")
ap = sp.symbols('ap', positive=True)
fmin = sp.simplify(f.subs(a, ap).subs(x, -sp.log(ap)))
ok(sp.simplify(fmin - (1 + ap ** 2 + sp.log(ap))) == 0, "P02 minimum value")
g = ap ** 2 - sp.log(ap) - sp.Rational(1, 2)
ok(sp.simplify(g.subs(ap, sp.sqrt(2) / 2) - sp.log(2) / 2) == 0, "P02 min of g = ln2/2")
for av in [0.05, 0.3, 0.7071, 1, 2, 5]:
    xs = [i / 50 for i in range(-500, 501)]
    mm = min(av * (math.exp(t) + av) - t for t in xs)
    ok(mm > 2 * math.log(av) + 1.5, "P02 inequality numeric")
for av in [-2, -0.5, 0]:
    ok(all(av * math.exp(t) - 1 < 0 for t in [-5, 0, 3]), "P02 a<=0 decreasing")


# ---------------------------------------------------------------- P03
# 2024 Chongming yimo T21: f = m x + sin x
def strictly_incr(mv):
    xs = [i / 200 for i in range(-2000, 2001)]
    v = [mv * t + math.sin(t) for t in xs]
    return all(v[i] < v[i + 1] for i in range(len(v) - 1))


ok(strictly_incr(1) and strictly_incr(1.5) and strictly_incr(5), "P03(a) m>=1")
ok(not strictly_incr(0.99) and not strictly_incr(-1) and not strictly_incr(0.5), "P03(a) m<1 fails")
b = [2.7 * (2 * n * math.pi) + math.sin(2 * n * math.pi) for n in range(1, 9)]
ok(all(abs((b[i + 1] - b[i]) - 2.7 * 2 * math.pi) < 1e-9 for i in range(7)), "P03(b) b_n arithmetic")
xs = [i / 100 for i in range(-3000, 3001)]
ok(min(t + math.sin(t) - (t - 1) for t in xs) >= -1e-12, "P03(c) f >= x-1")
ok(abs((-math.pi / 2 + math.sin(-math.pi / 2)) - (-math.pi / 2 - 1)) < 1e-12, "P03(c) touching point")
for k, bb in [(0.9, -5), (1.1, -5), (1, -0.9)]:
    ok(min(t + math.sin(t) - (k * t + bb) for t in [i / 10 for i in range(-3000, 3001)]) < 0, "P03(c) other lines fail")
ok(min(t + math.sin(t) - (t - 1.1) for t in xs) > 0, "P03(c) b<-1 has no contact")
for k, bb in [(0.5, 3), (1.5, -3), (0.2, -7)]:
    xt = -(abs(bb) + 2) / (1 - k) if k < 1 else (abs(bb) + 2) / (k - 1)
    ok(xt + math.sin(xt) - (k * xt + bb) < 0, "P03(c) explicit point with g<0")


# ---------------------------------------------------------------- P04
# 2026 national I T19 (1)(2): f(x)=2^x (x<0)
def f1(t):
    return 2 ** t if t < 0 else 1 - t


ds = [i / 1000 for i in range(-5000, 5001)]
D = [d for d in ds if f1(-1 + d) > f1(-1)]
ok(abs(min(D) - 0.001) < 1e-12 and abs(max(D) - 1.499) < 1e-12, "P04(a) D(-1)=(0,3/2)")
ok(all(0 < d < 1.5 for d in D) and len(D) == 1499, "P04(a) interval, no gaps")


def fo(t):
    if t < 0:
        return 2 ** t
    if t == 0:
        return 0.0
    return -2 ** (-t)


def Dset(x0, gr):
    return {d for d in gr if fo(x0 + d) > fo(x0)}


gr = [i / 8 for i in range(-80, 81)]
for x0 in [-3, -1.5, -0.25]:
    ok(Dset(x0, gr) == {d for d in gr if 0 < d < -x0}, "P04(b) D for x0<0")
for x0 in [0.25, 1, 2.5]:
    ok(Dset(x0, gr) == {d for d in gr if d <= -x0 or d > 0}, "P04(b) D for x0>0")
pts = [-3, -2, -1.5, -1, -0.5, -0.25, 0.25, 0.5, 1, 1.5, 2, 3]
for x1 in pts:
    for x2 in pts:
        if fo(x1) <= fo(x2):
            ok(Dset(x2, gr) <= Dset(x1, gr), "P04(b) inclusion")
ok(all(fo(x1) > fo(x2) for x1 in pts if x1 < 0 for x2 in pts if x2 > 0), "P04(b) impossible case")

# ---------------------------------------------------------------- P05
# 2025 Putuo ermo T21
xv = 2 / math.sqrt(5)
ok(abs(xv ** 2 + (1 / xv - 3 * xv / 4) ** 2 - 1) < 1e-12, "P05(a) boundary points")
inside = [t for t in [i / 20000 for i in range(-60000, 60001)] if t != 0
          and t * t + (1 / t - 3 * t / 4) ** 2 <= 1 + 1e-9]
ok(all(abs(abs(t) - xv) < 1e-3 for t in inside), "P05(a) only x=+-2/sqrt5")
ok(25 * xv ** 2 / 16 * 1 / xv ** 2 * xv ** 2 > 0 and abs(25 * xv ** 2 / 16 - 1 / xv ** 2) < 1e-12, "P05(a) equality case")


def pts_b(k):
    xs_ = [-k + i * (3 + k) / 300000 for i in range(300001)]
    return [t for t in xs_ if (t - 0.5) ** 2 + (t + k) <= 1 + 1e-12]


ok(len(pts_b(0.5)) > 1000 and len(pts_b(0.9)) == 0 and len(pts_b(0.1)) > 1000, "P05(b) k != 3/4")
ok((0 - 0.5) ** 2 + 0.75 == 1, "P05(b) k=3/4 point (0, sqrt3/2) on circle")
ok(abs(1 / (2 * math.sqrt(0.75)) - math.sqrt(3) / 3) < 1e-12, "P05(b) slope")
ok(abs(2 * 0 - 2 * math.sqrt(3) * (math.sqrt(3) / 2) + 3) < 1e-12, "P05(b) tangent passes P")
phi = lambda t: math.exp(t) - math.log(t) / t - 1 / t
mn = min(phi(i / 100000) for i in range(1, 300000))
ok(abs(mn - 1) < 1e-6 and mn >= 1 - 1e-12, "P05(c) min 1")
ok(min(phi(i / 1000) for i in range(1, 5000)) + 1e-3 > 1, "P05(c) m=1e-3 works")
ok(min(phi(i / 1000) for i in range(1, 5000)) <= 1 + 1e-6, "P05(c) m=0 fails (value 1 attained)")
ok((1 / math.e + math.log(1 / math.e)) < 0 < 1 + math.log(1), "P05(c) x+ln x has a zero")

# ---------------------------------------------------------------- P06
# 2024 Jiading ermo T21: f = ln x + m/x
ok(min(math.log(i / 1000) + 1000 / i for i in range(1, 20000)) > 1 - 1e-9, "P06(a) min >= 1")
ok(abs(math.log(1) + 1 - 1) < 1e-12, "P06(a) min 1 at x=1")
ok(abs(2 * math.log(2) - (math.log(1) + math.log(4))) < 1e-12, "P06(b) m=0 example")
random.seed(2)
for _ in range(300):
    x1 = random.uniform(0.1, 5); r = random.uniform(1.01, 3); mv = random.choice([-2, -0.5, 0.3, 1, 4])
    x2, x3 = x1 * r, x1 * r * r
    F = lambda t: math.log(t) + mv / t
    ok(abs(2 * F(x2) - F(x1) - F(x3)) > 1e-9, "P06(b) m != 0 never arithmetic")


def cond(mv, x1, x2):
    F = lambda t: math.log(t) + mv / t
    Fp = lambda t: 1 / t - mv / t ** 2
    return (Fp(x1) + Fp(x2)) / 2 > (F(x1) - F(x2)) / (x1 - x2)


for _ in range(2000):
    x1 = random.uniform(0.05, 10); x2 = x1 + random.uniform(0.01, 10)
    for mv in [0, -0.3, -5]:
        ok(cond(mv, x1, x2), "P06(c) sufficiency")
for mv in [0.1, 1, 3]:
    ok(not cond(mv, 0.5 * mv, 2.5 * mv), "P06(c) necessity counterexample in (0,3m)")
X, M = sp.symbols('X M', positive=True)
F3 = sp.diff(sp.log(X) + M / X, X, 3)
ok(sp.simplify(F3 - 2 * (X - 3 * M) / X ** 4) == 0, "P06(c) third derivative")

print(f"Exercise 11: all {passed} checks passed")
