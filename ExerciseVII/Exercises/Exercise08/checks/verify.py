#!/usr/bin/env python3
"""Exercise 08 (平方非负与调整法): independent checks of exam answers and key claims."""
from fractions import Fraction as F
from itertools import permutations, product
import random, math
import sympy as sp

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

a, b, c, x, t = sp.symbols('a b c x t', real=True)

# E01 (round 3): partitions of 10 into positive integers, maximum product 36 (3+3+2+2 or 3+3+4)
def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield []
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield [k] + rest
best = max(math.prod(P) for P in partitions(10))
argbest = sorted(sorted(P) for P in partitions(10) if math.prod(P) == best)
ok(best == 36 and argbest == [[2, 2, 3, 3], [3, 3, 4]], 'E01 max product 36, attained by 3+3+2+2 and 3+3+4')
ok(all(2 * (k - 2) > k for k in range(5, 50)) and 2 * 2 == 4 and 2 ** 3 < 3 ** 2, 'E01 adjustment steps: split a>=5, 4=2+2, 2+2+2 -> 3+3')

# E02 (round 3): a+b+c=6. (1) ab+bc+ca=12 -> a=b=c=2; (2) ab+bc+ca=9 -> 0<=a<=4, ends b=c
ok(sp.expand((a - b)**2 + (b - c)**2 + (c - a)**2 - (2 * (a + b + c)**2 - 6 * (a * b + b * c + c * a))) == 0, 'E02(1) identity for the sum of squares')
ok(sp.expand(4 * (a - 3)**2 - (6 - a)**2 - (3 * a - 12) * a) == 0, 'E02(2) 4(a-3)^2-(6-a)^2 = (3a-12)a')
for av in [F(k, 20) for k in range(-40, 121)]:
    s_, p_ = 6 - av, (av - 3) ** 2            # b+c, bc
    real = s_ * s_ - 4 * p_ >= 0
    assert real == (0 <= av <= 4), av
ok((4 + 1 + 1, 4 * 1 + 1 * 1 + 1 * 4) == (6, 9) and (0 + 3 + 3, 0 + 9 + 0) == (6, 9), 'E02(2) b,c real iff 0<=a<=4; a=4 -> b=c=1, a=0 -> b=c=3')

# P01 2009上海T13: lattice point (not a retail point) minimising the total street distance -> (3,3)
shops = [(-2, 2), (3, 1), (3, 4), (-2, 3), (4, 5), (6, 6)]
D = lambda px, py: sum(abs(px - sx) + abs(py - sy) for sx, sy in shops)
lattice = [(px, py) for px in range(-15, 16) for py in range(-15, 16)]
m_all = min(D(*q) for q in lattice)
ok(sorted(q for q in lattice if D(*q) == m_all) == [(3, 3), (3, 4)], 'P01 unrestricted minimisers (3,3),(3,4)')
free = [q for q in lattice if q not in shops]
m_free = min(D(*q) for q in free)
ok([q for q in free if D(*q) == m_free] == [(3, 3)], 'P01 answer (3,3) (unique among non-retail lattice points)')
Fx = lambda px: sum(abs(px - sx) for sx, _ in shops)
ok(all(Fx(px + 1) - Fx(px) < 0 for px in range(-15, 3)) and all(Fx(px + 1) - Fx(px) > 0 for px in range(3, 15)), 'P01 one-step adjustment in x: decreasing up to 3, increasing after')

# P02 2017上海T11: both fractions equal 1; |10pi - a1 - a2| = |43/4 - N| pi, min pi/4
ok(min(abs(F(43, 4) - N) for N in range(-100, 100)) == F(1, 4), 'P02 min over integers N of |43/4-N| is 1/4')
random.seed(5)
mx = max(1 / (2 + math.sin(random.uniform(-10, 10))) + 1 / (2 + math.sin(2 * random.uniform(-10, 10))) for _ in range(20000))
ok(mx <= 2 + 1e-12, 'P02 each fraction <= 1, so the sum 2 forces sin a1 = sin 2a2 = -1')
a1v, a2v = -math.pi / 2 + 2 * 5 * math.pi, -math.pi / 4 + 1 * math.pi
ok(abs(1 / (2 + math.sin(a1v)) + 1 / (2 + math.sin(2 * a2v)) - 2) < 1e-12 and abs(abs(10 * math.pi - a1v - a2v) - math.pi / 4) < 1e-12, 'P02 attained (k=5, m=1, N=11)')

# P03 2021上海T16 -> A
def valid(xs_, ys_):
    vals_ = list(xs_) + list(ys_)
    if len(set(vals_)) < 6: return False
    if not all(p < q for p, q in zip(xs_, ys_)): return False
    if not (xs_[0] + ys_[0] == xs_[1] + ys_[1] == xs_[2] + ys_[2]): return False
    return xs_[0] * ys_[0] + xs_[2] * ys_[2] == 2 * xs_[1] * ys_[1] > 0
cnt = 0; seenC = seenD = False
for (d1, d2, d3) in [(1, 5, 7), (7, 5, 1), (7, 13, 17), (17, 13, 7), (1, 29, 41), (41, 29, 1), (23, 37, 47), (47, 37, 23)]:
    assert d1 * d1 + d3 * d3 == 2 * d2 * d2
    for cc in range(-60, 61):
        xs_ = (cc - d1, cc - d2, cc - d3); ys_ = (cc + d1, cc + d2, cc + d3)
        if not valid(xs_, ys_): continue
        cnt += 1
        assert 2 * xs_[1] < xs_[0] + xs_[2]                   # A
        seenC |= not (xs_[1] ** 2 < xs_[0] * xs_[2])
        seenD |= not (xs_[1] ** 2 > xs_[0] * xs_[2])
ok(cnt > 100 and seenC and seenD, f'P03 A holds in all {cnt} integer instances; B fails; C and D each fail somewhere')
ok(valid((9, 5, 3), (11, 15, 17)) and 5 ** 2 < 9 * 3 and valid((-11, -15, -17), (-9, -5, -3)) and 15 ** 2 > 11 * 17, 'P03 explicit counterexamples for D and C')
random.seed(7)
for _ in range(20000):
    cc = random.uniform(-10, 10); d1 = random.uniform(0.01, 5); d3 = random.uniform(0.01, 5)
    d2 = math.sqrt((d1 * d1 + d3 * d3) / 2)
    if cc * cc - d2 * d2 <= 0 or abs(d1 - d3) < 1e-6: continue
    assert 2 * (cc - d2) < (cc - d1) + (cc - d3)
ok(True, 'P03 A holds for random real instances')

# P04 (Cauchy, restored 2026-11-11): random check of B^2<=AC; (c) min of x^2+y^2+z^2 with x+2y+2z=6 is 4 at (2/3,4/3,4/3)
random.seed(2)
for _ in range(2000):
    n = random.randint(1, 5)
    A_ = [F(random.randint(-9, 9), random.randint(1, 5)) for _ in range(n)]
    B_ = [F(random.randint(-9, 9), random.randint(1, 5)) for _ in range(n)]
    assert sum(p * q for p, q in zip(A_, B_)) ** 2 <= sum(p * p for p in A_) * sum(q * q for q in B_)
    lam = F(random.randint(-5, 5), 3)
    C_ = [lam * p for p in A_]
    assert sum(p * q for p, q in zip(A_, C_)) ** 2 == sum(p * p for p in A_) * sum(q * q for q in C_)
ok(True, 'P04(a)(b) Cauchy inequality (random rationals) and equality for proportional vectors')
P = (F(2, 3), F(4, 3), F(4, 3))
ok(P[0] + 2 * P[1] + 2 * P[2] == 6 and sum(v * v for v in P) == 4, 'P04(c) (2/3,4/3,4/3) satisfies the constraint with sum of squares 4')
random.seed(11)
for _ in range(5000):
    yv, zv = random.uniform(-5, 5), random.uniform(-5, 5)
    xv = 6 - 2 * yv - 2 * zv
    assert xv * xv + yv * yv + zv * zv >= 4 - 1e-12
ok(True, 'P04(c) minimum 4 (random feasible points)')

# P05 rearrangement (exhaustive small cases) and adjacent swap
for n in range(1, 6):
    for _ in range(200):
        A = sorted(random.randint(-5, 5) for _ in range(n)); B = sorted(random.randint(-5, 5) for _ in range(n))
        best = sum(p * q for p, q in zip(A, B))
        assert all(sum(p * q for p, q in zip(A, perm)) <= best for perm in permutations(B))
ok(True, 'P05 rearrangement inequality, n<=5 exhaustive over permutations')

# P06 AM-GM adjustment and box maximum
for _ in range(2000):
    n = random.randint(2, 6)
    vals = [F(random.randint(1, 30), random.randint(1, 6)) for _ in range(n)]
    Am = sum(vals) / n
    if len(set(vals)) == 1: continue
    i = min(range(n), key=lambda k: vals[k]); j = max(range(n), key=lambda k: vals[k])
    new = vals[:]; new[i] = Am; new[j] = vals[i] + vals[j] - Am
    assert sum(new) == sum(vals) and min(new) > 0 and math.prod(new) > math.prod(vals)
    assert sum(1 for w in new if w == Am) > sum(1 for w in vals if w == Am)
ok(True, 'P06(a) one adjustment step')
V = x * (c - 2 * x)**2
ok(sp.simplify(V.subs(x, c / 6) - 2 * c**3 / 27) == 0, 'P06(c) V(c/6)=2c^3/27')
ok(max(float(V.subs({c: 1, x: k / 1000})) for k in range(1, 500)) <= 2 / 27 + 1e-12, 'P06(c) maximum 2c^3/27 for c=1')


# Round 5 (2026-11-12) guided parts
import itertools
# P04(a): sum (a_i t - b_i)^2 = A t^2 - 2 B t + C  (exact, random rationals)
rnd = random.Random(8)
for _ in range(200):
    n = rnd.randint(1, 5)
    a = [F(rnd.randint(-9, 9), rnd.randint(1, 3)) for _ in range(n)]
    b = [F(rnd.randint(-9, 9), rnd.randint(1, 3)) for _ in range(n)]
    A = sum(x * x for x in a); B = sum(x * y for x, y in zip(a, b)); C = sum(y * y for y in b)
    for t in [F(k, 3) for k in range(-6, 7)]:
        assert sum((x * t - y) ** 2 for x, y in zip(a, b)) == A * t * t - 2 * B * t + C
    assert B * B <= A * C
ok(True, 'P04(a) expansion identity and B^2<=AC')
# P05(b)(c): no inversions <=> sorted; I adjacent swaps reach the sorted order and never decrease S
def inversions(c):
    return sum(1 for i in range(len(c)) for j in range(i + 1, len(c)) if c[i] > c[j])
for n in range(1, 6):
    bs = sorted(rnd.randint(0, 3) for _ in range(n)); As = sorted(rnd.randint(-3, 3) for _ in range(n))
    for c in set(itertools.permutations(bs)):
        c = list(c); I = inversions(c)
        assert (I == 0) == (c == bs)
        S = sum(x * y for x, y in zip(As, c))
        for _ in range(I):
            i = next(i for i in range(n - 1) if c[i] > c[i + 1])
            c[i], c[i + 1] = c[i + 1], c[i]
            S2 = sum(x * y for x, y in zip(As, c)); assert S2 >= S; S = S2
        assert c == bs and inversions(c) == 0
ok(True, 'P05(b)(c) inversion-free iff sorted; I swaps reach b with non-decreasing sums')
# P06(a)(b): the identity A(ai+aj-A)-ai aj=(A-ai)(aj-A); at most n-1 adjustments make all terms equal A
for _ in range(300):
    n = rnd.randint(2, 7)
    xs_ = [F(rnd.randint(1, 30), rnd.randint(1, 4)) for _ in range(n)]
    Am = sum(xs_) / n
    steps = 0
    while any(v != Am for v in xs_):
        i = next(k for k in range(n) if xs_[k] < Am); j = next(k for k in range(n) if xs_[k] > Am)
        assert Am * (xs_[i] + xs_[j] - Am) - xs_[i] * xs_[j] == (Am - xs_[i]) * (xs_[j] - Am) > 0
        xs_[i], xs_[j] = Am, xs_[i] + xs_[j] - Am
        steps += 1
    assert steps <= n - 1
ok(True, 'P06(a)(b) adjustment identity; at most n-1 adjustments')

# Round 6 (2026-11-12): P05 restated with a one-to-one correspondence sigma of {1,...,n}
# (b_i may repeat); inversions are ordered pairs (i,j), i<j, sigma(i)>sigma(j).
def inv_pairs(sig):
    n = len(sig)
    return {(i, j) for i in range(n) for j in range(i + 1, n) if sig[i] > sig[j]}
rnd6 = random.Random(6)
for n in range(1, 7):
    As = sorted(rnd6.randint(-4, 4) for _ in range(n)); Bs = sorted(rnd6.randint(-2, 2) for _ in range(n))
    ident = tuple(range(n))
    top = sum(As[k] * Bs[k] for k in range(n))
    for sig in itertools.permutations(range(n)):
        S = sum(As[k] * Bs[sig[k]] for k in range(n))
        assert S <= top                                            # theorem
        I = len(inv_pairs(sig))
        assert (I == 0) == (sig == ident)                          # (b) second claim
        assert (I > 0) == any(sig[k] > sig[k + 1] for k in range(n - 1))   # (b) first claim
        for i in range(n - 1):                                     # (a) every adjacent descent
            if sig[i] > sig[i + 1]:
                tau = list(sig); tau[i], tau[i + 1] = tau[i + 1], tau[i]
                assert sorted(tau) == list(range(n))               # tau is one-to-one
                St = sum(As[k] * Bs[tau[k]] for k in range(n))
                assert St - S == (As[i + 1] - As[i]) * (Bs[sig[i]] - Bs[sig[i + 1]]) >= 0
                assert len(inv_pairs(tau)) == I - 1
        cur, steps = list(sig), 0                                  # (c) I swaps reach the identity
        while any(cur[k] > cur[k + 1] for k in range(n - 1)):
            i = next(k for k in range(n - 1) if cur[k] > cur[k + 1]); cur[i], cur[i + 1] = cur[i + 1], cur[i]; steps += 1
        assert steps == I and tuple(cur) == ident
ok(True, 'P05 (round 6): sigma-form theorem, swap identity, I(tau)=I(sigma)-1, I=0 iff identity, I swaps reach identity (n<=6, repeated b)')
ok(all(a3 ** 3 + b3 ** 3 >= a3 * a3 * b3 + a3 * b3 * b3 for a3 in range(0, 8) for b3 in range(a3, 9))
   and (-2) ** 3 + 1 < (-2) ** 2 * 1 + (-2) * 1, 'P05 comment: a^3+b^3>=a^2b+ab^2 for 0<=a<=b; fails for a=-2,b=1 (condition needed)')
ok(all(3 * p + 2 * q != 10 for q in (0, 1) for p in range(0, 4)) and 3 * 2 + 2 * 2 == 10, 'E01: 3p+2q=10 with q<=2 forces q=2, p=2')

print(f'all {checks} checks passed')
