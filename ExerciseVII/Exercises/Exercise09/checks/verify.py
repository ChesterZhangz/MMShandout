#!/usr/bin/env python3
"""Exercise 09 (双量词与下确界): independent checks of exam answers and key numerical claims."""
from fractions import Fraction as F
import math

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# E01 (round 3): f=x^2-2x+a on [0,3], g=x+1/x on [1/2,2]; forall x1 exists x2 f(x1)<=g(x2)  iff  a<=-1/2
gx = [F(1, 2) + F(3, 2) * F(k, 600) for k in range(601)]
gv = [x + 1 / x for x in gx]
ok(min(gv) == 2 and max(gv) == F(5, 2), 'E01 g has maximum 5/2 (x=1/2,2) and minimum 2 (x=1) on [1/2,2]')
fx = [F(3 * k, 600) for k in range(601)]
for a in [F(k, 8) for k in range(-40, 20)]:
    fv = [x * x - 2 * x + a for x in fx]
    assert max(fv) == a + 3
    c1 = all(any(v <= w for w in gv) for v in fv)          # forall x1 exists x2
    c2 = all(all(v <= w for w in gv) for v in fv)          # (contrast in the analysis) forall x1 forall x2
    assert c1 == (a <= F(-1, 2)) and c2 == (a <= -1), a
ok(True, 'E01 a<=-1/2; misreading the inner exists as the minimum of g would give the smaller range a<=-1')

# E02 (round 3): u=2l^2/(l^2+1) ranges over [0,2), 2 not attained; x^2 on [0,t) has range [0,t^2)
for c in [F(k, 50) for k in range(0, 100)]:
    lam2 = c / (2 - c)
    assert 2 * lam2 / (lam2 + 1) == c
ok(all(2 * l * l / (l * l + 1) < 2 for l in [F(k, 3) for k in range(-300, 301)]), 'E02 every c in [0,2) attained, 2 never attained')
r2 = math.sqrt(2)
for k in range(1, 400):
    t = k / 100
    # (1) forall c in [0,2) exists x in [0,t) with x^2=c  <=>  [0,2) subset [0,t^2)  <=>  t>=sqrt2
    if t < r2:
        cbad = (t * t + 2) / 2
        assert 0 <= cbad < 2 and cbad >= t * t
    # (2) exists x in [0,t) with x^2>=2  <=>  t>sqrt2
    xs = [t * j / 400 for j in range(400)]
    assert any(x * x >= 2 for x in xs) == (t > r2 and any(x >= r2 for x in xs)) and (any(x * x >= 2 for x in xs) <= (t > r2))
ok(True, 'E02 (1) minimum t = sqrt2 (t=sqrt2 works since 2 is not attained); (2) t > sqrt2')

# P01 2023金山二模T11: a in (2-sqrt2, 3)
xs1 = [1 + (math.sqrt(2) - 1) * k / 2000 for k in range(2001)]
xs2 = [-3 + 3 * k / 3000 for k in range(3001)]
fmax = max(math.sqrt(max(0.0, -x * x - 4 * x)) for x in xs2)
ok(abs(fmax - 2) < 1e-12, 'P01 max of f on [-3,0] is 2')
def cond(a):
    return all(x * abs(x * x - a) < fmax - 1e-12 for x in xs1)
lo, hi = 2 - math.sqrt(2), 3
for a in [k / 1000 for k in range(0, 4001)]:
    if abs(a - lo) < 2e-3 or abs(a - hi) < 2e-3:
        continue
    assert cond(a) == (lo < a < hi), a
ok(not cond(lo) and not cond(hi), 'P01 endpoints excluded; range (2-sqrt2, 3)')

# P02 2022闵行一模T12: a_{n+1}=a_n-1; for all lambda>0 need a1 in (10,t), k with a_k = 1/(1+lambda) -> min t = 11
import sympy as sp
A, B = sp.symbols('A B')
ok(sp.expand(A**2 + B**2 - (2 * (A + 1) * (B - 1) + 1) - (A - B + 1)**2) == 0, 'P02 recurrence is (a_{n+1}-a_n+1)^2=0')
def works(tv, lam):
    u = F(1) / (1 + lam)
    return any(10 < u + j < tv for j in range(0, 40))
lams = [F(p, q) for p in range(1, 60) for q in range(1, 60)]
ok(all(works(F(11), lam) for lam in lams), 'P02 t=11 works for sampled lambda (j=10)')
for tv in [F(10) + F(k, 50) for k in range(1, 50)]:
    u = (tv - 9) / 2; lam = 1 / u - 1
    assert lam > 0 and not works(tv, lam)
ok(True, 'P02 every t in (10,11) fails at lambda = 2/(t-9) - 1 -> min t = 11')

# P03 2016上海T22(3): a>0; max-min of log2(1/x+a) on [t,t+1] <= 1 for all t in [1/2,1]  iff  a >= 2/3
def cond22(av):
    for i in range(0, 201):
        tv = 0.5 + 0.5 * i / 200
        vals_ = [math.log2(1 / (tv + j / 400) + av) for j in range(401)]
        if max(vals_) - min(vals_) > 1 + 1e-12:
            return False
    return True
for av in [k / 300 for k in range(1, 600)]:
    if abs(av - 2 / 3) < 2e-3: continue
    assert cond22(av) == (av >= 2 / 3), av
ok(cond22(2 / 3), 'P03 range [2/3,+inf) (a=2/3 included)')
hs = [(1 - tv) / (tv * (tv + 1)) for tv in [F(1, 2) + F(k, 400) for k in range(201)]]
ok(max(hs) == F(2, 3) and hs[0] == F(2, 3), 'P03 h(t)=(1-t)/(t(t+1)) has maximum 2/3 at t=1/2')

# P04: f=x+4/x+a on [1,4] (min a+4 at 2); g on (0,2] has range (1,4], no minimum. (b) a>-3 ; (c) a<=-3
xs = [F(k, 100) for k in range(100, 401)]
h = [x + 4 / x for x in xs]
gvals = [2 ** (k / 100) for k in range(0, 201)]
ok(min(h) == 4 and h[100] == 4, 'P04 x+4/x on [1,4] has minimum 4 at x=2')
def part_a(a):   # forall x1 exists x2 in (0,2]: f(x1) >= 2^x2  <=> f(x1) > 1 for all x1
    return all(float(v) + a > 1 for v in h)
def part_b(a):   # exists x1 forall x2: f(x1) <= 2^x2 <=> exists x1 with f(x1) <= 1
    return any(float(v) + a <= 1 for v in h)
ok(not part_a(-3) and part_a(-2.999) and part_b(-3) and not part_b(-2.999), 'P04 a=-3 fails (b), satisfies (c)')

# P05: infimum facts: inf of (1,4] is 1 and not attained
ok(all(v > 1 for v in gvals[1:]) and min(gvals[1:]) - 1 < 0.01, 'P05 infimum 1 of g((0,2]) not attained (sampled)')


# Round 5 (2026-11-12) guided parts
# P04(a): every s in (1,4] exceeds (1+s)/2 in (1,4] (no minimum); P05(a): s=min(1+eps/2,4) in (1,4] and s<1+eps
for s_ in [F(k, 100) for k in range(101, 401)]:
    w = (1 + s_) / 2
    assert 1 < w <= 4 and w < s_
for eps in [F(k, 10) for k in range(1, 200)]:
    s_ = min(1 + eps / 2, F(4))
    assert 1 < s_ <= 4 and s_ < 1 + eps
ok(True, 'P04(a) (1,4] has no minimum; P05(a) 1 is its infimum (eps-witness)')

# Round 6 (2026-11-12): inclusions written out in E02 and the monotonicity in P01
ok(all(0 <= F(2 * l * l, l * l + 1) < 2 for l in [F(k, 7) for k in range(-200, 201)]), 'E02 every value 2l^2/(l^2+1) lies in [0,2)')
xs9 = [1 + k * (math.sqrt(2) - 1) / 400 for k in range(401)]
ok(all(xs9[k] ** 2 - 2 / xs9[k] < xs9[k + 1] ** 2 - 2 / xs9[k + 1] for k in range(400)), 'P01 x^2-2/x strictly increasing on [1,sqrt2]')

print(f'all {checks} checks passed')
