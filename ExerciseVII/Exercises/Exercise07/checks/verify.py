#!/usr/bin/env python3
"""Exercise 07 (反证、极端原理与抽屉原理): independent checks of exam answers and key claims."""
from fractions import Fraction as F
from itertools import product, combinations
import math

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# E01 (round 3): finite sets of positive numbers closed under products of distinct elements
def closed(A):
    return all(x * y in A for x in A for y in A if x != y)
pool = sorted(set([F(p, q) for p in range(1, 7) for q in range(1, 7)]))
found = []
for r in range(2, 5):
    for S in combinations(pool, r):
        if closed(set(S)):
            found.append(S)
for S in found:
    if len(S) == 2:
        assert 1 in S
    else:
        assert len(S) == 3 and S[1] == 1 and S[0] * S[2] == 1
ok(any(len(S) == 3 for S in found) and all(len(S) <= 3 for S in found),
   f'E01 all {len(found)} closed sets (elements p/q<=6, size<=4) are {{1,t}} or {{1/t,1,t}}')

# E02 (round 3): distinct x_i in 1..9 with sum |x_i-x_{i+1}| = 24 -> minimum m = 5
from itertools import permutations
def reach(m):
    return any(sum(abs(P[i] - P[i + 1]) for i in range(m - 1)) == 24 for P in permutations(range(1, 10), m))
ok(not reach(2) and not reach(3) and not reach(4) and reach(5), 'E02 exhaustive: m=2,3,4 impossible, m=5 possible')
ok(sum(abs(a - b) for a, b in zip([1, 9, 2, 8, 5], [9, 2, 8, 5])) == 24, 'E02 example 1,9,2,8,5 gives 24')

# P01 2015上海T13: minimum m is 8
ext = [k for k in range(0, 13) if 0 <= (2 * k + 1) * math.pi / 2 <= 6 * math.pi]
ok(len(ext) == 6, 'P01 sin x = +-1 at exactly six points of [0,6pi]; m=7 would need seven of them')
ok(12 > 2 * (6 - 1), 'P01 m<=6 impossible since each term <= 2')
pts = [0] + [(2 * k + 1) * math.pi / 2 for k in range(6)] + [6 * math.pi]
total = sum(abs(math.sin(pts[i]) - math.sin(pts[i + 1])) for i in range(7))
ok(len(pts) == 8 and all(pts[i] < pts[i + 1] for i in range(7)) and abs(total - 12) < 1e-12, 'P01 m=8 attained')
# m=7: all six terms equal 2 forces sin(x_i)=+-1 alternately -- need 7 distinct points among 6
ok(len(set(ext)) < 7, 'P01 seven distinct points cannot be chosen from six -> answer 8')
grid = [k * math.pi / 24 for k in range(0, 6 * 24 + 1)]
vals = [math.sin(v) for v in grid]
best = [[-1.0] * 9 for _ in grid]            # best[j][m]: max sum with m points ending at grid[j]
for j in range(len(grid)):
    best[j][1] = 0.0
    for i in range(j):
        for m in range(2, 9):
            if best[i][m - 1] >= 0:
                best[j][m] = max(best[j][m], best[i][m - 1] + abs(vals[i] - vals[j]))
mx = [max(best[j][m] for j in range(len(grid))) for m in range(9)]
ok(mx[7] < 12 - 1e-9 and mx[8] >= 12 - 1e-9, 'P01 on a fine grid: 7 points give at most %.4f < 12, 8 points reach 12' % mx[7])

# P02 2012上海T23(1)(2): property P
def hasP(X):
    Y = [(s, t) for s in X for t in X]
    return all(any(u[0] * v[0] + u[1] * v[1] == 0 for v in Y) for u in Y)
ok(hasP([-1, 1, 2]), 'P02 example {-1,1,2} has P')
cands = sorted(set([F(p, q) for q in range(1, 9) for p in range(2 * q + 1, 25 * q)]))
ok([x for x in cands if hasP([-1, 1, 2, x])] == [4], 'P02(a) among rationals in (2,25) only x=4 works')
from itertools import combinations as comb
pool = sorted(set([F(p, q) for p in range(1, 9) for q in range(1, 9)]))
cnt = 0
for r in range(2, 5):
    for S in comb(pool, r):
        X = [-1] + list(S)
        if hasP(X):
            cnt += 1
            assert 1 in S
            if max(S) > 1:
                assert min(S) == 1
ok(cnt > 0, f'P02(b) all {cnt} sets with P (positive parts from p/q<=8, size<=4) contain 1, and x1=1 when xn>1')

# P03: 30031 = 59*509, Euclid numbers
ok(2 * 3 * 5 * 7 * 11 * 13 + 1 == 30031 == 59 * 509, 'P03 30031 = 59*509')

# P04: any n+1 numbers from 1..2n contain a divisor pair; n numbers n+1..2n do not
for n in range(1, 8):
    U = range(1, 2 * n + 1)
    assert all(any(b % a == 0 for a, b in combinations(sorted(S), 2)) for S in combinations(U, n + 1))
    assert not any(b % a == 0 for a, b in combinations(range(n + 1, 2 * n + 1), 2))
ok(True, 'P04(c) divisibility pairs, n<=7 exhaustive; n+1..2n is a counterexample')

# P05: sqrt n irrational for non-squares (descent step), and sqrt2,sqrt3,sqrt5 not in one AP
for n in range(2, 200):
    k = math.isqrt(n)
    if k * k == n: continue
    assert k * k < n < (k + 1) ** 2
    for q in range(1, 300):
        p = round(q * math.sqrt(n))
        assert p * p != n * q * q
ok(True, 'P05(b) no p/q with q<300 equals sqrt n (n<200 non-square)')
import sympy as sp
lam = sp.symbols('lam')
eq = sp.expand((lam * sp.sqrt(3) + (1 - lam) * sp.sqrt(2)) ** 2 - 5)
ok(sp.simplify(eq - (3 * lam**2 + 2 * (1 - lam) ** 2 - 5 + 2 * lam * (1 - lam) * sp.sqrt(6))) == 0, 'P05(c) squared identity')


# Round 5 (2026-11-12) guided parts
# P03(a): a composite m>1 has a factorisation m=ab with 1<a<m, 1<b<m
for m in range(2, 3000):
    divs = [a for a in range(2, m) if m % a == 0]
    if divs:
        a = divs[0]; b = m // a
        assert 1 < a < m and 1 < b < m and a * b == m
ok(True, 'P03(a) composites split into two smaller factors')
# P04(b): the least t with x=2^j t is odd; equal odd parts and x<y give x | y
def odd_part(x):
    ts = [x // 2 ** j for j in range(0, x.bit_length() + 1) if x % 2 ** j == 0]
    return min(ts)
for x in range(1, 2000):
    t = odd_part(x)
    assert t % 2 == 1
for x in range(1, 300):
    for y in range(x + 1, 300):
        if odd_part(x) == odd_part(y):
            assert y % x == 0
ok(True, 'P04(b) least t is odd; same odd part implies divisibility')
# P05(a): least j with j^2>n gives k=j-1 with k<sqrt n<k+1 for non-squares
for n in range(2, 5000):
    if math.isqrt(n) ** 2 == n:
        continue
    j = next(j for j in range(1, n + 2) if j * j > n)
    k = j - 1
    assert k >= 1 and k * k < n < (k + 1) ** 2
ok(True, 'P05(a) k=j-1 satisfies k^2<n<(k+1)^2')

# Round 6 (2026-11-12): lemmas written out in the teacher answers
ok(all(a <= m for m in range(1, 400) for a in range(1, m + 1) if m % a == 0), 'P03(a) a positive divisor a of m>0 satisfies a<=m')
ok(all((math.prod(ps) + 1) % p != 0 for ps in [[2], [2, 3], [2, 3, 5], [2, 3, 5, 7], [2, 3, 5, 7, 11, 13]] for p in ps),
   'P03(c) no listed prime divides p1...pk+1 (difference 1)')
def odd_part(x):
    while x % 2 == 0:
        x //= 2
    return x
ok(all(odd_part(x) <= x and odd_part(x) % 2 == 1 for x in range(1, 500)), 'P04(c) odd part t is odd and t<=x')

# Enumerate the component using the two allowed operations, independently of the classification.
for start in range(1, 65):
    seen, pending = {start}, [start]
    while pending:
        current = pending.pop()
        neighbors = [2 * current] if 2 * current <= 64 else []
        if current % 2 == 0:
            neighbors.append(current // 2)
        for other in neighbors:
            if other not in seen:
                seen.add(other)
                pending.append(other)
    assert seen == {x for x in range(1, 65) if odd_part(x) == odd_part(start)}
ok(True, "P04(b) reachable positive integers have exactly the same odd part")

print(f'all {checks} checks passed')
