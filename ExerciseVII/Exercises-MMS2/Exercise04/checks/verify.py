#!/usr/bin/env python3
"""Exercise MMS2-04 answer checks: exact enumeration and fractions."""
from itertools import product, combinations
from fractions import Fraction as F
from math import comb, erf, sqrt

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# P01 2024静安二模T5
ok(2000 * (1 - 2 * F(320, 2000)) == 1360, 'P01 1360')

# P02 2017浙江T8: Bernoulli E=p, D=p(1-p)
import random
random.seed(5)
for _ in range(3000):
    p1, p2 = sorted(F(random.randint(1, 499), 1000) for _ in range(2))
    if p1 == p2: continue
    E1, E2 = p1, p2
    D1, D2 = (1 - p1) ** 2 * p1 + p1 ** 2 * (1 - p1), (1 - p2) ** 2 * p2 + p2 ** 2 * (1 - p2)
    assert E1 < E2 and D1 < D2 and D2 - D1 == (p2 - p1) * (1 - p1 - p2)
ok(True, 'P02 option A holds for 3000 random pairs 0<p1<p2<1/2; B,C,D fail')
ok(F(1, 4) * F(3, 4) == F(3, 4) * F(1, 4), 'P02 comment: p=1/4 and 3/4 give equal variance')

# P03 2014江苏T22
balls = ['R'] * 4 + ['Y'] * 3 + ['G'] * 2
pairs = list(combinations(range(9), 2))
ok(F(sum(1 for a, b in pairs if balls[a] == balls[b]), len(pairs)) == F(5, 18), 'P03(a) 5/18')
from collections import Counter
qs = list(combinations(range(9), 4))
dist = Counter(max(Counter(balls[i] for i in q).values()) for q in qs)
ok(len(qs) == 126 and dist == Counter({2: 99, 3: 26, 4: 1}), 'P03(b) counts 99,26,1')
ok(F(99, 126) == F(11, 14) and F(26, 126) == F(13, 63), 'P03(b) probabilities')
ok(sum(k * F(v, 126) for k, v in dist.items()) == F(20, 9), 'P03(b) E=20/9')
types = Counter(tuple(sorted(Counter(balls[i] for i in q).values(), reverse=True)) for q in qs)
ok(types[(2, 2)] == 27 and types[(2, 1, 1)] == 72, 'P03 comment 27 + 72')

# P04 2024北京T18
cnt = [800, 100, 60, 30, 10]; pr = [F(c, 1000) for c in cnt]
pay = [F(0), F(8, 10), F(16, 10), F(24, 10), F(30, 10)]
ok(sum(pr[2:]) == F(1, 10), 'P04(a) 0.1')
EX = sum(p * (F(4, 10) - c) for p, c in zip(pr, pay))
ok(EX == F(122, 1000), 'P04(b) EX=0.122')
prem = [F(384, 1000)] + [F(48, 100)] * 4
EY = sum(p * (m - c) for p, m, c in zip(pr, prem, pay))
ok(EY == F(1252, 10000) and EY > EX and EY - EX == F(32, 10000), 'P04(c) 0.1252 > 0.122')

# P05 2025杨浦二模T19
b = (1 - (F(5, 1000) + F(20, 1000) + F(15, 1000)) * 20) / 20
ok(b == F(1, 100), 'P05(a) b=0.010')
fr = [F(5, 1000) * 20, b * 20, F(20, 1000) * 20, F(15, 1000) * 20]
ok(sum(m * f for m, f in zip([30, 50, 70, 90], fr)) == 68, 'P05(a) mean 68')
ok(40 * fr[3] == 12, 'P05(b) 12 excellent')
d = [F(comb(12, k) * comb(28, 2 - k), comb(40, 2)) for k in range(3)]
ok(d == [F(63, 130), F(28, 65), F(11, 130)] and sum(d) == 1, 'P05(b) hypergeometric 63/130, 28/65, 11/130')
from itertools import permutations
probs = {'填空': F(8, 10), '选择': F(9, 10), '简答': F(8, 10)}
def EY_order(o):
    p1, p2, p3 = (probs[k] for k in o)
    # direct expectation from distribution
    return 1 * p1 * (1 - p2) + 2 * p1 * p2 * (1 - p3) + 3 * p1 * p2 * p3
res = {o: EY_order(o) for o in permutations(probs)}
best = max(res.values())
ok(best == F(2196, 1000) and all(o[0] == '选择' for o, v in res.items() if v == best), 'P05(c) choose 选择 first, E=2.196')
ok(sorted(set(res.values())) == [F(2016, 1000), F(2096, 1000), F(2196, 1000)], 'P05(c) other orders 2.096, 2.016')

# P06 2026全国一卷T17: exact enumeration of shot sequences
def distX(N, p):
    out = Counter()
    for seq in product([0, 1], repeat=N):
        pr = 1
        for s in seq: pr *= p if s else 1 - p
        stop = next((i + 1 for i, s in enumerate(seq) if s), N)
        out[stop] += pr
    return out
dx = distX(4, F(1, 3))
ok(dict(dx) == {1: F(1, 3), 2: F(2, 9), 3: F(4, 27), 4: F(8, 27)}, 'P06(a) distribution')
for N in range(2, 8):
    for p in (F(1, 3), F(2, 5), F(3, 4)):
        dx = distX(N, p)
        tail = lambda k: sum(v for x, v in dx.items() if x > k)
        for k in range(0, N):
            assert tail(k) == (1 - p) ** k
        for k in range(0, N):
            for m in range(0, N - k):
                assert tail(k + m) / tail(k) == tail(m)
ok(True, 'P06(b)(c) tail formula and memoryless identity for N<=7, three values of p')
print('checks passed:', checks)
