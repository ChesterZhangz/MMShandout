#!/usr/bin/env python3
"""Exercise MMS2-03 answer checks: exact enumeration of sample spaces and Markov chains."""
from itertools import permutations, combinations, product
from fractions import Fraction as F
import sympy as sp

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# P01 2025嘉定二模T9
nums = [int(''.join(map(str, p))) for p in permutations(range(1, 6), 4)]
ok(F(sum(1 for v in nums if v % 3 == 0), len(nums)) == F(1, 5), 'P01 1/5')

# P02 2025上海春考T15: edges AB,BC,CD,DA kept with prob 1/2 each
good = 0
for keep in product([0, 1], repeat=4):  # AB, BC, CD, DA
    if (keep[0] and keep[1]) or (keep[3] and keep[2]):
        good += 1
ok(F(good, 16) == F(7, 16), 'P02 7/16 -> B')
ok(F(1, 2) != F(7, 16) and F(1, 4) != F(7, 16) and F(3, 16) != F(7, 16), 'P02 options A,C,D wrong')
ok(1 - (1 - F(1, 4)) ** 2 == F(7, 16), 'P02 complement check')

# P03 2024虹口二模T19
xbar = F(54 * 5 + 57 * 21 + 60 * 46 + 63 * 25 + 66 * 3, 100)
ok(xbar == 60 and 5 + 21 + 46 + 25 + 3 == 100, 'P03(a) mean 60')
ok((F(6827, 10000) + F(9545, 10000)) / 2 == F(8186, 10000), 'P03(a) P(56<X<68)=0.8186 from reference data')
from math import erf, sqrt
Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
ok(abs((Phi(2) - Phi(-1)) - 0.8186) < 1e-3, 'P03(a) normal cdf cross-check')
PA = F(3, 4) * F(16, 1000) + F(1, 4) * F(12, 1000)
ok(PA == F(15, 1000), 'P03(b) 0.015')
ok(F(3, 4) * F(16, 1000) / PA == F(4, 5), 'P03(c) 0.8')

# P04 2019江苏T23
def M(n):
    return [(i, 0) for i in range(n + 1)] + [(0, 1), (n, 1)] + [(i, 2) for i in range(n + 1)]
def d2(p, q): return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
pairs = list(combinations(M(1), 2))
from collections import Counter
c = Counter(d2(p, q) for p, q in pairs)
ok(len(pairs) == 15 and c == Counter({1: 7, 2: 4, 4: 2, 5: 2}), 'P04(a) distribution 7,4,2,2 over 15')
for n in range(3, 40):
    pr = list(combinations(M(n), 2))
    good = sum(1 for p, q in pr if d2(p, q) <= n * n)
    ok(F(good, len(pr)) == 1 - F(6, (n + 2) * (2 * n + 3)) and len(pr) == (n + 2) * (2 * n + 3), f'P04(b) n={n}')
pr = list(combinations(M(2), 2))
ok(F(sum(1 for p, q in pr if d2(p, q) <= 4), len(pr)) != 1 - F(6, 4 * 7), 'P04(b) formula fails at n=2 (needs n>=3)')

# P05 2024新高考Ⅱ卷T18
p, q = F(2, 5), F(1, 2)
ok((1 - (1 - p) ** 3) * (1 - (1 - q) ** 3) == F(686, 1000), 'P05(a) 0.686')
import random
random.seed(1)
for _ in range(2000):
    a, b = sorted(F(random.randint(1, 999), 1000) for _ in range(2))
    if a == b: continue
    P1 = (1 - (1 - a) ** 3) * b ** 3; P2 = (1 - (1 - b) ** 3) * a ** 3
    E1 = (1 - (1 - a) ** 3) * 15 * b; E2 = (1 - (1 - b) ** 3) * 15 * a
    assert P1 > P2 and E1 > E2
ok(True, 'P05(b)(c) 甲 first maximises both, 2000 random rational pairs p<q')
t = sp.symbols('t', positive=True)
ok(sp.simplify((1 - (1 - t) ** 3) / t ** 3 - (3 / t ** 2 - 3 / t + 1)) == 0, 'P05 g(t) identity')
ok(sp.simplify((1 - (1 - t) ** 3) / t - (t ** 2 - 3 * t + 3)) == 0, 'P05 h(t) identity')

# P06 2020江苏T23: exact Markov chain on black count in 甲
def step(dist):
    new = {0: F(0), 1: F(0), 2: F(0), 3: F(0)}
    for k, pr in dist.items():
        if pr == 0: continue
        a_black, a_white = k, 3 - k          # 甲 has 3 balls
        b_black, b_white = 2 - k, 1 + k      # 乙 has 3 balls, total black 2
        for ga, pa in ((1, F(a_black, 3)), (0, F(a_white, 3))):
            for gb, pb in ((1, F(b_black, 3)), (0, F(b_white, 3))):
                if pa == 0 or pb == 0: continue
                new[k - ga + gb] += pr * pa * pb
    return new
dist = {2: F(1)}
E = []
for n in range(1, 30):
    dist = step(dist)
    if n == 1: ok(dist[2] == F(1, 3) and dist[1] == F(2, 3), 'P06(a) p1=1/3, q1=2/3')
    if n == 2: ok(dist[2] == F(7, 27) and dist[1] == F(16, 27), 'P06(a) p2=7/27, q2=16/27')
    E.append(2 * dist[2] + dist[1])
    ok(E[-1] == 1 + F(1, 3 ** n), f'P06(b) E(X_{n})=1+(1/3)^n')
    if n >= 2:
        ok(E[-1] == E[-2] / 3 + F(2, 3), f'P06(b) recurrence n={n}')
print('checks passed:', checks)
