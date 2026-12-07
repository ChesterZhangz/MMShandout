#!/usr/bin/env python3
"""Exercise MMS2-01 answer checks: brute-force enumeration and exact arithmetic."""
from itertools import permutations, combinations
from fractions import Fraction as F
from math import isqrt

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# P01 2024虹口二模T6: 3 boys (0-2), 3 girls (3-5), girls pairwise non-adjacent.
cnt = 0
for p in permutations(range(6)):
    g = sorted(i for i, v in enumerate(p) if v >= 3)
    if g[1] - g[0] > 1 and g[2] - g[1] > 1:
        cnt += 1
ok(cnt == 144 and 6 * 24 == 144, 'P01 144 (enumeration and gap method)')
ok(F(144, 720) == F(1, 5), 'P01 comment: 1/5 of all arrangements')

# P02 2026全国二卷T6
cnt = sum(1 for A in combinations(range(8), 4)
          if (0 in A) == (1 in A) and (2 in A) != (3 in A))
ok(cnt == 16, 'P02 16 -> C; options 10,12,24 wrong')
ok(cnt // 2 == 8, 'P02 comment: unlabelled groups give 8')

# P03 2011江苏T23
def A(n): return sum(1 for a in range(1, n + 1) for b in range(1, a) if a - b == 3)
def B(n): return sum(1 for a in range(1, n + 1) for b in range(1, a) if (a - b) % 3 == 0)
for n in range(4, 60):
    ok(A(n) == n - 3, f'P03(a) A_{n}=n-3')
    want = n * (n - 3) // 6 if n % 3 == 0 else (n - 1) * (n - 2) // 6
    m = (n - 1) // 3
    ok(B(n) == want == m * n - 3 * m * (m + 1) // 2, f'P03(b) B_{n}')

# P04 2015江苏T23
def f15(n):
    return sum(1 for a in (1, 2, 3) for b in range(1, n + 1) if b % a == 0 or a % b == 0)
ok(f15(6) == 13, 'P04(a) f(6)=13')
for n in range(6, 200):
    r = n % 6
    exp = {0: n + 2 + F(n, 2) + F(n, 3), 1: n + 2 + F(n - 1, 2) + F(n - 1, 3),
           2: n + 2 + F(n, 2) + F(n - 2, 3), 3: n + 2 + F(n - 1, 2) + F(n, 3),
           4: n + 2 + F(n, 2) + F(n - 1, 3), 5: n + 2 + F(n - 1, 2) + F(n - 2, 3)}[r]
    ok(f15(n) == exp == n + 2 + n // 2 + n // 3, f'P04(b) f({n}) piecewise and floor form')
ok(all(f15(n + 6) - f15(n) == 11 for n in range(6, 100)), 'P04 comment: f(n+6)-f(n)=11')

# P05 2018江苏T23
def inv(p): return sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])
def fn(n, k): return sum(1 for p in permutations(range(1, n + 1)) if inv(p) == k)
ok(fn(3, 2) == 2 and fn(4, 2) == 5, 'P05(a) f3(2)=2, f4(2)=5')
ok(fn(3, 1) == 2 and fn(3, 0) == 1, 'P05(a) f3(1)=2, f3(0)=1')
for n in range(3, 9):
    ok(fn(n, 2) == (n * n - n - 2) // 2, f'P05(b) f_{n}(2)=(n^2-n-2)/2')
    ok(fn(n, 1) == n - 1, f'P05(b) f_{n}(1)=n-1')

# P06 2009江苏T23
def T(n): return sum(1 for a in range(1, n + 1) for b in range(1, n + 1) if b <= a * a)
for n in range(2, 9):
    N = n * n
    ok(T(N) == F(6 * n**4 - 4 * n**3 + 3 * n**2 + n, 6), f'P06(a) T_(n^2) n={n}')
    ok(F(T(N), n**4) == 1 - F(2, 3 * n) + F(1, 2 * n * n) + F(1, 6 * n**3), f'P06(a) P_(n^2) n={n}')
for n in range(2, 3000):
    P = F(T(n), n * n) if n < 200 else F(n * n - sum(n - a * a for a in range(1, isqrt(n - 1) + 1)), n * n)
    # P_n > 1 - 1/sqrt(n)  <=>  (1-P_n)^2 * n < 1
    ok((1 - P) ** 2 * n < 1, f'P06(b) inequality n={n}') if n % 97 == 2 or n < 50 else None
print('checks passed:', checks)
