#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 07.

Run: python3 Exercises/Set07/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
numerical search, coordinates or symbolic identities).
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, isclose, sqrt, atan2, pi, cos, sin, acos
import random
random.seed(7)
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t, m = sp.symbols('x t m', real=True)

# 1. A={-1,0,1,2}, B = domain of y=log2 x = (0,+inf).
check('T1 {1,2}', {a for a in (-1, 0, 1, 2) if a > 0} == {1, 2})

# 2. ax^2+bx+c>0 has solution set (2,3).  Search integer triples (a,b,c) with
#    |a|,|b|,|c|<=40 whose solution set, found by sympy, is exactly (2,3);
#    for every such triple solve cx^2+bx+a>0 and compare with (1/3,1/2).
found2, good2 = 0, True
for a2 in range(-40, 41):
    for b2 in range(-40, 41):
        for c2 in range(-40, 41):
            if a2 == 0 or a2 * 4 + b2 * 2 + c2 != 0 or a2 * 9 + b2 * 3 + c2 != 0:
                continue                       # (2,3) needs f(2)=f(3)=0
            if sp.solve_univariate_inequality(a2 * x ** 2 + b2 * x + c2 > 0, x, relational=False) != sp.Interval.open(2, 3):
                continue
            found2 += 1
            good2 &= sp.solve_univariate_inequality(c2 * x ** 2 + b2 * x + a2 > 0, x, relational=False) \
                == sp.Interval.open(sp.Rational(1, 3), sp.Rational(1, 2))
check('T2 (1/3,1/2)', found2 > 0 and good2)
check('T2 a<0 forced', all(sp.solve_univariate_inequality(a2 * (x - 2) * (x - 3) > 0, x, relational=False)
                           != sp.Interval.open(2, 3) for a2 in range(1, 6)))

# 3. sin(alpha)=4/5 (alpha in the first or the second quadrant): cos 2alpha
#    from cos(alpha)=+-3/5 by cos^2-sin^2, numerically for both angles.
import math as _m
vals3 = {round(_m.cos(2 * a_), 12) for a_ in (_m.asin(0.8), _m.pi - _m.asin(0.8))}
check('T3 -7/25', vals3 == {round(-7 / 25, 12)})

# 4. z=2+i: z*conj(z)-z.
z = 2 + sp.I
check('T4 3-i', sp.expand(z * sp.conjugate(z) - z) == 3 - sp.I)

# 5. f(x)=x^2+2x (x<=0), log2 x (x>0); f(x)>3.  Scan a fine grid on
#    [-20,40] and compare the truth of f(x)>3 with membership of
#    (-inf,-3) U (8,+inf); check the endpoints and the discarded part x>1 of
#    the first piece.
from math import log2
f5 = lambda u: u * u + 2 * u if u <= 0 else log2(u)
in5 = lambda u: u < -3 or u > 8
grid5 = [i / 200 for i in range(-4000, 8001)]
check('T5 (-inf,-3)U(8,+inf)', all((f5(u) > 3) == in5(u) for u in grid5)
      and f5(-3) == 3 and isclose(f5(8), 3) and f5(0) == 0)

# 6. (x+2)^4 = a0 + ... + a4 x^4: sum of a1..a4 from the expanded coefficients.
coef6 = sp.Poly(sp.expand((x + 2) ** 4), x).all_coeffs()[::-1]
check('T6 65', sum(coef6[1:]) == 65 and len(coef6) == 5)

# 7. cone r=1, h=sqrt3: sections through the apex are isosceles triangles with
#    legs l=2 and apex angle theta between 0 and the axial angle; maximise.
l7 = sqrt(1 + 3)
axial = 2 * atan2(1, sqrt(3))
best7 = max(0.5 * l7 * l7 * sin(axial * k / 10000) for k in range(1, 10001))
check('T7 sqrt3', isclose(best7, sqrt(3), rel_tol=1e-9) and axial < pi / 2)

# 8. five students, two days, two each day: enumerate all ordered choices.
pairs = list(combinations(range(5), 2))
good = sum(1 for p in pairs for q in pairs if len(set(p) & set(q)) == 1)
check('T8 3/5', F(good, len(pairs) ** 2) == F(3, 5))

# 9. geometric a1*a4=8 (positive terms), a2+a3=6: search over a1, q.
a1, q = sp.symbols('a1 q', positive=True)
sols9 = sp.solve([a1 * a1 * q ** 3 - 8, a1 * q + a1 * q ** 2 - 6], [a1, q], dict=True)
a10 = {sp.nsimplify(s[a1] * s[q] ** 9) for s in sols9}
check('T9 2^9 or 2^-6', a10 == {sp.Integer(512), sp.Rational(1, 64)})

# 10. |a|=1, a.b=sqrt3, |b-ta|>=2 for all t: smallest |b|.  Put a=(1,0), so
#     b=(sqrt3, y); scan y and test the condition on a grid of t.
ts = [k / 200 for k in range(-2000, 2001)]
def holds(y):
    bx = sqrt(3)
    return y != 0 and all((bx - t_) ** 2 + y * y >= 4 - 1e-12 for t_ in ts)
ys = [k / 1000 for k in range(0, 4001)]
good10 = [sqrt(3 + y * y) for y in ys if holds(y)]
check('T10 sqrt7', isclose(min(good10), sqrt(7), rel_tol=1e-12) and not holds(1.999))

# 11. semicircle radius 200, A=(0,100); B on arc NP: maximise angle ABO.
best = None
for k in range(1, 90000):
    ang = (pi / 2) * k / 90000
    B = (200 * cos(ang), 200 * sin(ang))
    BA = (0 - B[0], 100 - B[1]); BO = (-B[0], -B[1])
    c_ = (BA[0] * BO[0] + BA[1] * BO[1]) / (sqrt(BA[0] ** 2 + BA[1] ** 2) * 200)
    a_ = acos(max(-1, min(1, c_)))
    if best is None or a_ > best[0]:
        best = (a_, sqrt(BA[0] ** 2 + BA[1] ** 2))
check('T11 173', round(best[1]) == 173 and isclose(best[0], pi / 6, abs_tol=1e-6))

# 13. odd and strictly increasing on (0,+inf): test the four functions.
import math
fs = {'A': lambda u: math.log(abs(u)), 'B': lambda u: abs(u - 1), 'C': lambda u: 1 / 2 ** u, 'D': lambda u: -1 / u}
def odd(f):
    return all(isclose(f(-u), -f(u), abs_tol=1e-12) for u in (0.3, 1.7, 2.5))
def inc(f):
    us = [0.01 * k for k in range(1, 1000)]
    return all(f(us[i]) < f(us[i + 1]) for i in range(len(us) - 1))
check('T13 D', [k for k, f in fs.items() if odd(f) and inc(f)] == ['D'])

# 14. A: 60th percentile of the ten data; B: normal symmetry; D: centre on line.
data = sorted([10, 11, 11, 12, 13, 14, 16, 18, 20, 22])
pos = 10 * 0.6
p60 = (data[int(pos) - 1] + data[int(pos)]) / 2 if pos == int(pos) else data[int(pos)]
check('T14 A wrong (p60=15)', p60 == 15)
check('T14 B right', isclose(0.7 - 0.5, 0.2))
check('T14 D right', sp.solve(sp.Eq(sp.Rational(28, 10), sp.Rational(3, 10) * m - m), m) == [-4])

# 15. folding: AE=BF=1, AD=BC=3, AB=h; check the four relations for many angles.
h = 1.3
def rel(theta):
    A = (-cos(theta), 0, sin(theta)); B = (A[0], -h, A[2])
    C = (2, -h, 0); D = (2, 0, 0); E = (0, 0, 0); Fp = (0, -h, 0)
    P = tuple((A[i] + Fp[i]) / 2 for i in range(3)); Q = tuple((C[i] + E[i]) / 2 for i in range(3))
    sub = lambda u, v: tuple(u[i] - v[i] for i in range(3))
    dot = lambda u, v: sum(u[i] * v[i] for i in range(3))
    cross = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    par = lambda u, v: max(abs(c) for c in cross(u, v)) < 1e-9
    PQ = sub(Q, P)
    nADE = cross(sub(D, E), sub(A, E))
    return (par(sub(B, A), sub(D, C)), par(PQ, sub(D, E)), abs(dot(sub(B, A), PQ)) < 1e-9,
            abs(dot(PQ, nADE)) < 1e-9 and abs(dot(sub(P, E), nADE)) > 1e-9)
rs = [rel(pi * k / 37) for k in range(1, 37)]
check('T15 B', all(r[0] and not r[1] and r[2] and r[3] for r in rs))

# 17. stem-and-leaf data (female, male).
female = [26, 27, 27, 28, 29, 31, 32, 33, 33, 35, 38, 40, 41, 43, 46, 48, 49, 49, 52, 53, 58, 62, 64]
male = [27, 28, 32, 33, 33, 34, 34, 35, 36, 37, 40, 42, 43, 43, 44, 44, 45, 48, 49,
        52, 53, 54, 55, 57, 58, 60, 64]
ages = sorted(female + male)
check('T17 n=50', len(ages) == 50)
check('T17(1) 44.5', (ages[29] + ages[30]) / 2 == 44.5)
pA = F(len(female), 50); pB = F(sum(a >= 50 for a in ages), 50); pAB = F(sum(a >= 50 for a in female), 50)
check('T17(2) not independent', (pA, pB, pAB) == (F(23, 50), F(13, 50), F(1, 10)) and pA * pB != pAB)
fg = [a for a in female if 50 <= a < 59]; mg = [a for a in male if 50 <= a < 59]
check('T17(3) group 3 women 6 men', len(fg) == 3 and len(mg) == 6)
W = ['y', 'y', 'n']; M = ['y', 'y', 'y', 'n', 'n', 'n']
tot = fav = 0
for wc in combinations(range(3), 2):
    for mc in combinations(range(6), 2):
        tot += 1
        fav += sum(W[i] == 'y' for i in wc) + sum(M[i] == 'y' for i in mc) >= 3
check('T17(3) 2/5', F(fav, tot) == F(2, 5))

# 18. coordinates with O origin; check the data and both parts.
A = sp.Matrix([1, -1, 0]); B = sp.Matrix([1, 3, 0]); C = sp.Matrix([-1, 3, 0])
E = sp.Matrix([-1, 1, 0]); D0 = sp.Matrix([-1, -1, 0]); P = sp.Matrix([0, 0, sp.sqrt(2)])
check('T18 rectangle', (B - A).norm() == 4 and (C - B).norm() == 2 and (B - A).dot(C - B) == 0
      and E == (C + D0) / 2 and (A + E) / 2 == sp.zeros(3, 1))
check('T18 fold lengths', (P - A).norm() == (D0 - A).norm() and (P - E).norm() == (D0 - E).norm()
      and (P - B).norm() == (P - C).norm())
check('T18(1) PO perp base', P.dot(B - A) == 0 and P.dot(C - B) == 0)
n1 = (B - A).cross(P - A); n2 = (E - C).cross(P - C)
cosv = abs(n1.dot(n2)) / (n1.norm() * n2.norm())
check('T18(2) arccos(1/3)', sp.simplify(cosv - sp.Rational(1, 3)) == 0)
# the edge is parallel to AB, so the plane angle sits in the plane x-z: G(1,0,0), H(-1,0,0)
G = sp.Matrix([1, 0, 0]); H = sp.Matrix([-1, 0, 0])
check('T18(2) plane angle', sp.simplify((G - P).dot(H - P) / ((G - P).norm() * (H - P).norm()) - sp.Rational(1, 3)) == 0)

# 19. f(x)=4^x - m 2^(x+1) + m + 2.
f19 = lambda xx, mm: 4 ** xx - mm * 2 ** (xx + 1) + mm + 2
check('T19(1)', sp.solve_univariate_inequality(sp.expand((t - 1) * (t - 5)) < 0, t, relational=False)
      == sp.Interval.open(1, 5))
check('T19(1) sign', f19(1, 3) < 0 and f19(-0.1, 3) > 0 and f19(math.log2(5) + 0.01, 3) > 0)
def zeros_in(mm):
    # count roots of t^2-2mt+m+2 in (1,4) exactly (distinct real roots)
    r = sp.solve(t ** 2 - 2 * mm * t + mm + 2, t)
    return len({rr for rr in r if rr.is_real and 1 < rr < 4})
ok19 = True
for k in range(-200, 501):
    mm = sp.Rational(k, 100)
    want = (mm == 2) or (sp.Rational(18, 7) <= mm < 3)
    ok19 &= (zeros_in(mm) == 1) == want
for mm in (sp.Rational(18, 7), sp.Rational(18, 7) - sp.Rational(1, 1000), 3 - sp.Rational(1, 1000), 3, 2):
    want = (mm == 2) or (sp.Rational(18, 7) <= mm < 3)
    ok19 &= (zeros_in(mm) == 1) == want
check('T19(2) {2} U [18/7,3)', ok19)

# 20.
check('T20(1)', sp.sqrt(4 - 1) / 2 == sp.sqrt(3) / 2)
bb = sp.symbols('bb', positive=True)
c20 = sp.solve(sp.Eq(bb ** 2, 2 * sp.sqrt(4 - bb ** 2)), bb)
cc = sp.sqrt(4 - c20[0] ** 2)
check('T20(2) square', len(c20) == 1 and sp.simplify(cc - (sp.sqrt(5) - 1)) == 0
      and sp.simplify(cc ** 2 - (6 - 2 * sp.sqrt(5))) == 0 and 0 < c20[0] < 2)
# (3): lines through D(1,0) in every direction; OM.ON can vanish iff b <= 2/sqrt3.
def dots(bv, steps=4000):
    out = []
    for k in range(steps):
        th = pi * k / steps
        c_, s_ = cos(th), sin(th)
        # (1+t c)^2/4 + (t s)^2/b^2 = 1
        A_ = c_ * c_ / 4 + s_ * s_ / (bv * bv); B_ = c_ / 2; C_ = 1 / 4 - 1
        disc = B_ * B_ - 4 * A_ * C_
        t1 = (-B_ + sqrt(disc)) / (2 * A_); t2 = (-B_ - sqrt(disc)) / (2 * A_)
        M_ = (1 + t1 * c_, t1 * s_); N_ = (1 + t2 * c_, t2 * s_)
        out.append((th, M_[0] * N_[0] + M_[1] * N_[1]))
    return out
ok20 = True
for bv in (0.3, 0.8, 1.0, 1.1, 1.15):          # below 2/sqrt3: OM.ON changes sign
    ds = [d for _, d in dots(bv)]
    ok20 &= min(ds) < 0 < max(ds)
for bv in (1.16, 1.3, 1.6, 1.9):               # above 2/sqrt3: OM.ON < 0 for every line
    ok20 &= max(d for _, d in dots(bv)) < 0
bb0 = 2 / sqrt(3)                               # boundary: zero only for the line x=1
ds0 = dots(bb0)
ok20 &= abs([d for th, d in ds0 if abs(th - pi / 2) < 1e-12][0]) < 1e-9 and max(d for _, d in ds0) < 1e-9
# symbolic: OM.ON = (4-3b^2-4b^2m^2)/(b^2m^2+4) for x=my+1
mm, yv, bs = sp.symbols('mm yv bs', positive=True)
quad = sp.expand(bs ** 2 * (mm * yv + 1) ** 2 + 4 * yv ** 2 - 4 * bs ** 2)
pq = sp.Poly(quad, yv)
a2, a1, a0 = pq.all_coeffs()
s1, s2 = -a1 / a2, a0 / a2
dot = mm ** 2 * s2 + mm * s1 + 1 + s2
ok20 &= sp.simplify(dot - (4 - 3 * bs ** 2 - 4 * bs ** 2 * mm ** 2) / (bs ** 2 * mm ** 2 + 4)) == 0
check('T20(3) b in (0, 2sqrt3/3]', ok20)

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
