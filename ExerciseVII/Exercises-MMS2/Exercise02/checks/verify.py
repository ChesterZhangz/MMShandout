#!/usr/bin/env python3
"""Exercise MMS2-02 answer checks: sympy expansion and exact arithmetic."""
from math import comb
from fractions import Fraction as F
import sympy as sp

x = sp.symbols('x')
checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

def coeff(expr, k):
    return sp.Poly(sp.expand(expr * x ** 40), x).coeff_monomial(x ** (k + 40))

# P01 2024松江一模T7
ok([n for n in range(2, 60) if coeff((3 + x) ** n, 2) == 5 * coeff((3 + x) ** n, 0)] == [10], 'P01 n=10 unique')

# P02 2024奉贤一模T15
vals = {m: coeff((x - 2 / x ** 2) ** m + (x + 1 / x) ** m, 0) for m in range(2, 11)}
ok((vals[3], vals[4], vals[5], vals[6]) == (-6, 6, 0, 80), 'P02 constants -6,6,none,80 -> C')
ok(all((vals[m] != 0) == (m % 2 == 0 or m % 3 == 0) for m in range(2, 11)), 'P02 rule for 2..10')

# P03 2019江苏T22
ok([n for n in range(4, 200) if comb(n, 3) ** 2 == 2 * comb(n, 2) * comb(n, 4)] == [5], 'P03(a) n=5 unique')
r3 = sp.sqrt(3)
e = sp.expand((1 + r3) ** 5)
ok(e == 76 + 44 * r3, 'P03(b) (1+sqrt3)^5 = 76+44sqrt3')
ok(76 ** 2 - 3 * 44 ** 2 == -32 and sp.expand((1 - r3) ** 5) == 76 - 44 * r3, 'P03(b) a^2-3b^2=-32, conjugate')
for n in range(1, 15):
    en = sp.expand((1 + r3) ** n); a = en.subs(r3, 0) if False else None
    a_, b_ = sp.expand((1 + r3) ** n).as_coefficients_dict()[1], sp.expand((1 + r3) ** n).as_coefficients_dict()[r3]
    ok(a_ ** 2 - 3 * b_ ** 2 == (-2) ** n, f'P03 comment a^2-3b^2=(-2)^n n={n}')

# P04 2016江苏T23
ok(7 * comb(6, 3) - 4 * comb(7, 4) == 0, 'P04(a) value 0')
for m in range(1, 12):
    for n in range(m, 20):
        lhs = sum((k + 1) * comb(k, m) for k in range(m, n + 1))
        ok(lhs == (m + 1) * comb(n + 2, m + 2), f'P04(b) identity m={m}, n={n}') if (m + n) % 3 == 0 else None
        assert lhs == (m + 1) * comb(n + 2, m + 2)
for k in range(1, 15):
    for m in range(0, k + 1):
        assert (k + 1) * comb(k, m) == (m + 1) * comb(k + 1, m + 1)
ok(True, 'P04(b) key step (k+1)C_k^m=(m+1)C_(k+1)^(m+1) on all k<15')

# P05 original
found = [(n, k) for n in range(2, 300) for k in range(0, n - 1)
         if comb(n, k + 1) == 2 * comb(n, k) and 2 * comb(n, k + 2) == 3 * comb(n, k + 1)]
ok(found == [(14, 4)], 'P05(a) unique n=14, k=4')
ok([comb(14, 4), comb(14, 5), comb(14, 6)] == [1001, 2002, 3003], 'P05(a) three terms')
ok(not any(comb(n, k + 1) == 2 * comb(n, k) and 2 * comb(n, k + 2) == 3 * comb(n, k + 1) and 3 * comb(n, k + 3) == 4 * comb(n, k + 2)
           for n in range(3, 500) for k in range(0, n - 2)), 'P05(b) no 1:2:3:4 (n<500)')
ok(F(comb(14, 7), comb(14, 6)) == F(8, 7), 'P05(b) ratio 8/7')
c = [comb(14, r) * 2 ** r for r in range(15)]
ok([r for r in range(15) if c[r] == max(c)] == [9, 10] and max(c) == 1025024, 'P05(c) max at r=9,10: 1025024')

# P06 2008江苏T23
for n in range(2, 12):
    ok(sp.expand(n * ((1 + x) ** (n - 1) - 1) - sum(k * comb(n, k) * x ** (k - 1) for k in range(2, n + 1))) == 0, f'P06(a) n={n}')
for n in range(3, 25):
    assert sum((-1) ** k * k * comb(n, k) for k in range(1, n + 1)) == 0
    assert sum((-1) ** k * k * k * comb(n, k) for k in range(1, n + 1)) == 0
    assert sum(F(comb(n, k), k + 1) for k in range(n + 1)) == F(2 ** (n + 1) - 1, n + 1)
ok(True, 'P06(b)(c)(d) identities for n=3..24')
ok(sum((-1) ** k * k * k * comb(2, k) for k in range(1, 3)) != 0, 'P06(c) fails at n=2, so n>=3 is needed')
print('checks passed:', checks)
