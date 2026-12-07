#!/usr/bin/env python3
"""Exercise 05 (任意与存在): independent checks of the exam answers and key numerical claims (round 2, 2026-11-10; examples round 3, 2026-11-11)."""
from fractions import Fraction as F
import math

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

grid = [F(k, 8) for k in range(-200, 201)]          # x from -25 to 25, step 1/8
agrid = [F(k, 4) for k in range(-80, 81)]           # a from -20 to 20

# E01 (round 3): forall a exists x in [-1,1] |x^2+ax|>=1 (x=1 if a>=0, x=-1 if a<0);
#      exists x forall a fails: for each x, a=-x gives 0
for a in agrid:
    x = 1 if a >= 0 else -1
    assert abs(x * x + a * x) >= 1
    assert max(abs(x * x + a * x) for x in [F(k, 40) for k in range(-40, 41)]) >= 1
for x in [F(k, 40) for k in range(-40, 41)]:
    assert abs(x * x + (-x) * x) < 1
ok(True, 'E01 (1) true with x=sign-chosen endpoint; (2) false via a=-x')

# E02 (round 3): forall x in [0,2], x^2-2ax+2a>=1  iff  a=1; witnesses x=0 / x=2 / x=a otherwise
xs02 = [F(k, 64) for k in range(0, 129)]
for a in [F(k, 64) for k in range(-200, 300)]:
    holds = all(x * x - 2 * a * x + 2 * a >= 1 for x in xs02 + ([a] if 0 <= a <= 2 else []))
    assert holds == (a == 1), a
    if a != 1:
        w = 0 if a < F(1, 2) else (2 if a > F(3, 2) else a)
        assert 0 <= w <= 2 and w * w - 2 * a * w + 2 * a < 1, a
ok(True, 'E02 only a=1; for a!=1 the special values x=0, x=2, x=a are witnesses')

# P01 2013上海T12: f odd, f(x)=9x+a^2/x+7 (x<0); f(x)>=a+1 for all x>=0  iff  a<=-8/7
def f13(x, a):
    if x == 0:
        return F(0)
    if x > 0:
        return 9 * x + a * a / x - 7      # f(x) = -f(-x)
    return 9 * x + a * a / x + 7
xs13 = [F(k, 64) for k in range(0, 64 * 12 + 1)]
for a in [F(k, 56) for k in range(-200, 120)]:
    pts = xs13 + ([abs(a) / 3] if a != 0 else [])
    holds = all(f13(x, a) >= a + 1 for x in pts)
    assert holds == (a <= F(-8, 7)), a
    if a < 0:
        assert min(f13(x, a) for x in pts if x > 0) == -6 * a - 7   # minimum attained at x=-a/3
ok(True, 'P01 range (-inf,-8/7]; f(0)=0 gives a<=-1; minimum -6a-7 at x=-a/3')

# P02 2021嘉定一模T11: forall n exists k with S_{2k-1}=(2k-1)S_n; a1>0, d<0 -> d=-a1, min(k-3n)=-8
def holds_jd(a1, d, N=40, K=2000):
    S = lambda n: n * a1 + F(n * (n - 1), 2) * d
    for n in range(1, N + 1):
        if not any(S(2 * k - 1) == (2 * k - 1) * S(n) for k in range(1, K + 1)):
            return False
    return True
good = [r for r in [F(-p, q) for q in range(1, 7) for p in range(1, 13)] if holds_jd(F(1), r)]
ok(set(good) == {F(-1)}, 'P02 only d/a1=-1 satisfies the condition (sampled ratios)')
ks = []
for n in range(1, 200):
    k = 1 + (n - 1) * (n - 2) // 2
    assert (2 - k) == F(n * (3 - n), 2)          # a_k = S_n with a1=1, d=-1
    ks.append(k - 3 * n)
ok(min(ks) == -8 and [n for n in range(1, 200) if ks[n - 1] == -8] == [4, 5], 'P02 min(k-3n) = -8 at n=4,5')

# P03 2022浦东二模T16: q = x1+x2-a ; conclusion 1 true, 2 false -> C
f = abs
g = lambda x, a: x * x - a * x
def pq(x1, x2, a):
    return F(f(x1) - f(x2), x1 - x2), F(g(x1, a) - g(x2, a), x1 - x2)
for a in agrid:
    if a > -1:
        x1, x2 = (a + 1) / 4, 3 * (a + 1) / 4
    else:
        x1, x2 = 3 * (a - 1) / 4, (a - 1) / 4
    assert x1 < x2
    p, q = pq(x1, x2, a)
    assert p == q and q == x1 + x2 - a
ok(True, 'P03 conclusion 1: explicit x1<x2 with p=q for every sampled a')
for a in [F(k, 10) for k in range(1, 300)]:
    p, q = pq(a, a + 1, a)
    assert not p > q
ok(True, 'P03 conclusion 2 fails for every sampled a>0 (x1=a, x2=a+1) -> answer C')

# P04(c): x+4/x on (0,inf) min 4 at 2; on [1,4] max 5 at 1 (and 4)
xs = [F(k, 100) for k in range(1, 2001)]
ok(min(x + 4 / x for x in xs) == 4, 'P04 min of x+4/x is 4')
xs14 = [F(k, 100) for k in range(100, 401)]
ok(max(x + 4 / x for x in xs14) == 5, 'P04 max of x+4/x on [1,4] is 5')
for a in agrid:
    assert all(a * x < x * x + 4 for x in xs) == (a < 4)
    assert any(a * x <= x * x + 4 for x in xs14) == (a <= 5)
ok(True, 'P04 ranges (-inf,4) and (-inf,5]')

# P05(a)(b) (round 6 numbering): for a in (0,1), N > 1/h works; for each N, a=1-1/(2N) has a^N >= 1/2
for a in [F(k, 50) for k in range(1, 50)]:
    h = 1 / a - 1
    N = math.floor(1 / h) + 1
    assert all(a ** n < F(1, 2) for n in range(N, N + 40))
for N in range(1, 200):
    a = 1 - F(1, 2 * N)
    assert a ** N >= F(1, 2)
ok(True, 'P05 original statement true, swapped statement false')

# P06: forall x in (-1,2], ax < x^2+1  iff  a in [-2,2)
xs6 = [F(k, 1000) for k in range(-999, 2001)]
for a in [F(k, 20) for k in range(-80, 81)]:
    holds = all(a * x < x * x + 1 for x in xs6)
    if a < -2:   # the failing x=-u1 may lie between grid points: use the exact root
        u1 = (-a - math.sqrt(float(a * a - 4))) / 2
        assert 0 < u1 < 1 and abs(float(a) * (-u1) - (u1 * u1 + 1)) < 1e-9
        holds = False
    assert holds == (-2 <= a < 2), a
ok(True, 'P06(c) range [-2,2); the existence statement is the complement (-inf,-2)U[2,+inf)')


# Round 5 (2026-11-12) guided parts
# P04(a): with a minimum point x0, forall g>=a iff m>=a, exists g<=a iff m<=a (and strict forms), sampled finite sets
import random
random.seed(5)
for _ in range(300):
    vals = [F(random.randint(-20, 20), random.randint(1, 4)) for _ in range(random.randint(1, 6))]
    m = min(vals)
    for a in [F(k, 4) for k in range(-90, 91)]:
        assert all(v >= a for v in vals) == (m >= a) and any(v <= a for v in vals) == (m <= a)
        assert all(v > a for v in vals) == (m > a) and any(v < a for v in vals) == (m < a)
        M = max(vals)   # (b): -g has minimum -M
        assert min(-v for v in vals) == -M
        assert all(v <= a for v in vals) == (M <= a) and any(v >= a for v in vals) == (M >= a)
ok(True, 'P04(a)(b) extremum criterion and its strict form on sampled finite sets; -g has minimum -M')
# P05(a) (round 6 numbering): (1+h)^n >= 1+nh by the binomial expansion (all other terms nonnegative)
for h in [F(k, 7) for k in range(1, 60)]:
    for n in range(1, 25):
        assert (1 + h) ** n == sum(math.comb(n, k) * h ** k for k in range(n + 1)) >= 1 + n * h
ok(True, 'P05(a) (1+h)^n >= 1+nh from the binomial theorem')
# P06(a): on (0,2] the inequality holds for all x iff a<2 ; (b): on (-1,0) iff a>=-2, root u1 in (0,1) when a<-2
xs02 = [F(k, 500) for k in range(1, 1001)]
xsm = [F(-k, 500) for k in range(1, 500)]
for a in [F(k, 20) for k in range(-80, 81)]:
    assert all(a * x < x * x + 1 for x in xs02) == (a < 2), a
    if a >= -2:
        assert all(a * x < x * x + 1 for x in xsm), a
    else:
        u1 = (-a - math.sqrt(float(a * a - 4))) / 2
        assert 0 < u1 < 1 and abs(u1 * u1 + float(a) * u1 + 1) < 1e-9
ok(True, 'P06(a) a<2 on (0,2]; P06(b) a>=-2 on (-1,0), else root u1 in (0,1) gives a counterexample')

# The same N must work for the entire tail, including its first index.
for a in (F(1, 4), F(7, 8), F(15, 16)):
    h = 1 / a - 1
    for epsilon in (F(3), F(1), F(1, 10)):
        N = int(1 / (h * epsilon)) + 1
        ok(all(a**n <= 1 / (1 + n*h) < epsilon for n in (N, N+1, 2*N)),
           "P05(c) strict bound at and beyond the chosen N")

print(f'all {checks} checks passed')
