"""Exercise 12 (MMS2): independent checks of every answer.

Run: python3 checks/verify.py   (prints the number of passed checks)
"""
from fractions import Fraction as Fr
from itertools import combinations, product
from math import comb
import random
import sympy as sp

passed = 0


def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1


# ---------------------------------------------------------------- P01
# geometric sequence, S4 = 2 S2  <=>  q = 1 or q = -1
def S(a1, q, n):
    return sum(a1 * q ** k for k in range(n))


qs = [Fr(i, 8) for i in range(-40, 41) if i != 0]
good = [q for q in qs if S(Fr(3), q, 4) == 2 * S(Fr(3), q, 2)]
ok(good == [Fr(-1), Fr(1)], "P01 q = +-1")
q = sp.symbols('q')
# the closed formula (q != 1) only gives q = -1
ok(set(sp.solve(sp.Eq(1 + q ** 2, 2), q)) == {-1, 1}, "P01 1+q^2=2")
ok(S(5, 1, 4) == 2 * S(5, 1, 2) and S(5, -1, 4) == 2 * S(5, -1, 2), "P01 both values satisfy")

# ---------------------------------------------------------------- P02
# 2024 Jiading yimo T10: 3 red, 3 black, 5 white; draw 4; all three colours -> 6/11
balls = ['r'] * 3 + ['b'] * 3 + ['w'] * 5
fav = sum(1 for c in combinations(range(11), 4) if {balls[i_] for i_ in c} == {'r', 'b', 'w'})
ok(fav == 180 and comb(11, 4) == 330, "P02 counts")
ok(Fr(fav, comb(11, 4)) == Fr(6, 11), "P02 6/11")
ok(comb(3, 2) * 3 * 5 + 3 * comb(3, 2) * 5 + 3 * 3 * comb(5, 2) == 180, "P02 classification sum")
# the double-counting method gives a different (wrong) number
ok(3 * 3 * 5 * 8 != 180, "P02 naive method overcounts")

# ---------------------------------------------------------------- P03
# 2024 Changning yimo T17: d=2, S10=100 -> a_n=2n-1 ; P(three of a1..a6 in AP) = 3/10
a1 = sp.symbols('a1')
ok(sp.solve(sp.Eq(10 * a1 + 45 * 2, 100), a1) == [1], "P03(a) a1=1")
ok([1 + 2 * (n - 1) for n in range(1, 7)] == [2 * n - 1 for n in range(1, 7)], "P03(a) a_n=2n-1")
for start in [1, -7, Fr(5, 2)]:
    vals = [start + 2 * k for k in range(6)]
    good3 = [c for c in combinations(vals, 3) if 2 * sorted(c)[1] == sorted(c)[0] + sorted(c)[2]]
    ok(len(good3) == 6 and comb(6, 3) == 20, "P03(b) 6 of 20 for any a1")
ok(Fr(6, 20) == Fr(3, 10), "P03(b) 3/10")

# ---------------------------------------------------------------- P04
# 2025 Minhang yimo T19
ok(Fr(270 + 180, 600) * 66000 == 49500, "P04(a) 49500")
ok(Fr(5 * 150 + 7 * 270 + 9 * 180, 600) == Fr(71, 10), "P04(b) 7.1")
ok([Fr(x_, 30) for x_ in (150, 270, 180)] == [5, 9, 6], "P04(c) stratified 5,9,6")
people = ['L'] * 5 + ['M'] * 9 + ['H'] * 6
fav = sum(1 for c in combinations(range(20), 4) if {people[i_] for i_ in c} == {'L', 'M', 'H'})
ok(fav == 2295 and comb(20, 4) == 4845, "P04(c) counts")
ok(Fr(fav, comb(20, 4)) == Fr(153, 323), "P04(c) 153/323")

# ---------------------------------------------------------------- P05
# C: x^2/4 + y^2/2 = 1. (1) line x=1 through T(1,0): area OPQ = sqrt6/2
y1 = sp.sqrt(sp.Rational(3, 2))
ok(sp.simplify(sp.Rational(1, 2) * 1 * 2 * y1 - sp.sqrt(6) / 2) == 0, "P05(1) area")
ok(sp.simplify(1 / sp.Integer(4) + y1 ** 2 / 2 - 1) == 0, "P05(1) point on C")
# (2) tangents from M on x^2+y^2=6 are perpendicular
x0, y0, k = sp.symbols('x0 y0 k', real=True)
# line y - y0 = k(x - x0) tangent to ellipse  <=>  (y0-kx0)^2 = 4k^2 + 2
quad = sp.expand((y0 - k * x0) ** 2 - 4 * k ** 2 - 2)
A2 = quad.coeff(k, 2)
A0 = quad.coeff(k, 0)
ok(sp.simplify(A2 - (x0 ** 2 - 4)) == 0 and sp.simplify(A0 - (y0 ** 2 - 2)) == 0, "P05(2) quadratic in k")
# product of slopes = (y0^2-2)/(x0^2-4) = -1 on the circle
ok(sp.simplify(((y0 ** 2 - 2) / (x0 ** 2 - 4)).subs(y0 ** 2, 6 - x0 ** 2) + 1) == 0, "P05(2) k1k2=-1")
# tangency condition check numerically: line tangent to ellipse iff discriminant zero
X = sp.symbols('X')
random.seed(1)
for _ in range(6):
    th = random.uniform(0, 6.283)
    import math
    mx, my = math.sqrt(6) * math.cos(th), math.sqrt(6) * math.sin(th)
    if abs(abs(mx) - 2) < 1e-3:
        continue
    ks = sp.Poly((my - k * mx) ** 2 - 4 * k ** 2 - 2, k).nroots()
    ok(abs(ks[0] * ks[1] + 1) < 1e-9, "P05(2) numeric perpendicular")
    for kk in ks:
        # substitute line into ellipse: discriminant ~ 0
        e = sp.expand(X ** 2 / 4 + (kk * (X - mx) + my) ** 2 / 2 - 1)
        disc = e.coeff(X, 1) ** 2 - 4 * e.coeff(X, 2) * e.coeff(X, 0)
        ok(abs(disc) < 1e-8, "P05(2) tangent")
# vertical tangent case M(2, sqrt2): x=2 and y=sqrt2 are tangents
ok(4 / sp.Integer(4) == 1 and sp.Integer(0) ** 2 / 2 + 4 / sp.Integer(4) == 1, "P05(2) x=2 tangent at (2,0)")
ok(sp.simplify((sp.sqrt(2)) ** 2 / 2 - 1) == 0 and 2 ** 2 + 2 == 6, "P05(2) y=sqrt2 tangent at (0,sqrt2), M on circle")

# ---------------------------------------------------------------- P06
p = sp.symbols('p', positive=True)
qq = 1 - p


def pk(k, sgn=1):
    """P(jia - yi >= 2) after k balls (sgn=1), or P(yi - jia >= 2) (sgn=-1)."""
    tot = 0
    for w in range(k + 1):
        d = w - (k - w)
        if sgn * d >= 2:
            tot += comb(k, w) * p ** w * qq ** (k - w)
    return sp.expand(tot)


ok(sp.simplify(pk(3) - p ** 3) == 0, "P06(1) p3")
ok(sp.simplify(pk(4) - (p ** 4 + 4 * p ** 3 * qq)) == 0, "P06(1) p4")
ok(sp.simplify((pk(4) - pk(3)) - 3 * p ** 3 * qq) == 0, "P06(2) p4-p3")
ok(sp.simplify((pk(4, -1) - pk(3, -1)) - 3 * qq ** 3 * p) == 0, "P06(2) q4-q3")
ratio = sp.simplify((pk(4) - pk(3)) / (pk(4, -1) - pk(3, -1)))
sol = [s for s in sp.solve(sp.Eq(ratio, 4), p) if s.is_real and sp.Rational(1, 2) < s < 1]
ok(sol == [sp.Rational(2, 3)], "P06(2) p=2/3")
# (3) recursions and inequalities
for m in range(1, 7):
    D_odd_even = sp.simplify((pk(2 * m + 1) - pk(2 * m + 1, -1)) - (pk(2 * m) - pk(2 * m, -1)))
    ok(sp.simplify(D_odd_even - comb(2 * m, m + 1) * p ** m * qq ** m * (qq - p)) == 0, "P06(3) first difference")
    D2 = sp.simplify((pk(2 * m + 2) - pk(2 * m + 2, -1)) - (pk(2 * m) - pk(2 * m, -1)))
    ok(sp.simplify(D2 - p ** m * qq ** m * (p - qq) * (comb(2 * m + 1, m + 1) - comb(2 * m, m + 1))) == 0,
       "P06(3) second difference")
    for pv in [sp.Rational(51, 100), sp.Rational(2, 3), sp.Rational(9, 10), sp.Rational(99, 100)]:
        a_ = (pk(2 * m + 1) - pk(2 * m + 1, -1)).subs(p, pv)
        b_ = (pk(2 * m) - pk(2 * m, -1)).subs(p, pv)
        c_ = (pk(2 * m + 2) - pk(2 * m + 2, -1)).subs(p, pv)
        ok(a_ < b_ < c_, "P06(3) chain")
    # parity: after an odd number of balls the difference is odd
    ok(sp.simplify(pk(2 * m + 1) - sum(comb(2 * m + 1, w) * p ** w * qq ** (2 * m + 1 - w)
                                       for w in range(2 * m + 2) if 2 * w - (2 * m + 1) >= 3)) == 0, "P06(3) parity")

print(f"Exercise 12: all {passed} checks passed")
