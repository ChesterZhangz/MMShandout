#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 05.

Run: python3 Exercises/Set05/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
sampling, numerical optimisation, symbolic identities).
"""
from fractions import Fraction as F
from itertools import permutations
from math import sqrt, asin, acos, degrees, isclose, pi, cos, sin, radians
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t = sp.symbols('x t', real=True)
random.seed(5)

# 1. A={x | 2x+1<=0}, B={-2,-1,0}.
check('T1 {-2,-1}', {b for b in (-2, -1, 0) if 2 * b + 1 <= 0} == {-2, -1})

# 2. 2^(x^2-2x-3) < (1/2)^(3(x-1)): test a fine grid of x, compare with (-3,2).
grid2 = [i / 1000 for i in range(-8000, 8001)]
ok2 = all((2.0 ** (v * v - 2 * v - 3) < 0.5 ** (3 * (v - 1))) == (-3 < v < 2) for v in grid2 if abs(v + 3) > 1e-9 and abs(v - 2) > 1e-9)
check('T2 (-3,2)', ok2 and not (2.0 ** 3 < 0.5 ** 3) and sp.solve_univariate_inequality(
    x ** 2 - 2 * x - 3 < -3 * (x - 1), x, relational=False) == sp.Interval.open(-3, 2))

# 3. random arithmetic sequences with a4+a13=1: S16 is always 8.
vals = set()
for _ in range(20):
    d = F(random.randint(-50, 50), random.randint(1, 9))
    a1 = (1 - 15 * d) / 2                      # a4+a13 = 2a1+15d = 1
    vals.add(sum(a1 + i * d for i in range(16)))
check('T3 S16=8', vals == {8})

# 4. (a-2)+(2a-1)i purely imaginary: search rational a.
pure = [a_ for a_ in [F(i, 4) for i in range(-40, 41)] if a_ - 2 == 0 and 2 * a_ - 1 != 0]
check('T4 a=2', pure == [2])

# 5. log2(3)=a, 2^b=5: compute a and b numerically (b from 2^b=5 by bisection,
#    not by a logarithm) and compare log2(45) with 2a+b and with the near
#    misses a+b, 2a+2b, a^2+b; exact check with sympy.
lo5, hi5 = 0.0, 4.0
for _ in range(200):
    mid5 = (lo5 + hi5) / 2
    lo5, hi5 = (mid5, hi5) if 2 ** mid5 < 5 else (lo5, mid5)
a5, b5 = sp.log(3, 2).evalf(30), sp.Float(lo5, 30)
v45 = sp.log(45, 2).evalf(30)
check('T5 2a+b numerically', abs(v45 - (2 * a5 + b5)) < 1e-12
      and all(abs(v45 - w) > 0.1 for w in (a5 + b5, 2 * a5 + 2 * b5, a5 ** 2 + b5)))
check('T5 2a+b exactly', sp.simplify(sp.expand_log(sp.log(45, 2) - 2 * sp.log(3, 2) - sp.log(5, 2), force=True)) == 0)

# 6. coefficient of x^2 in (x+2/x)^6.
check('T6 60', sp.Poly(sp.expand((x + 2 / x) ** 6 * x ** 6), x).coeff_monomial(x ** 8) == 60)

# 7. right triangle ABC (right angle B), AC=4, BC=2; quarter disc centred at
#    B tangent to AC; shaded part = triangle minus quarter disc, rotated about
#    AB.  Volume by Pappus-free slicing: at height y the section of the solid
#    is an annulus between the disc radius (inside the quarter disc) and the
#    triangle's width.
AB = sqrt(16 - 4)
rq = AB * 2 / 4                                  # distance from B to AC
foot_ok = isclose(rq, sqrt(3))
Nn = 200000
vol7 = 0.0
for i in range(Nn):
    y = (i + 0.5) * AB / Nn
    outer = 2 * (1 - y / AB)                     # triangle width at height y
    inner = sqrt(max(rq * rq - y * y, 0.0))      # quarter disc width
    if outer > inner:
        vol7 += pi * (outer ** 2 - inner ** 2) * AB / Nn
check('T7 2sqrt3 pi/3', foot_ok and isclose(vol7, 2 * sqrt(3) * pi / 3, rel_tol=1e-5))

# 8. two independent shots, P(hit)=7/10 and 8/10: add the probabilities of
#    the outcomes with at least one hit over the whole sample space (no
#    complement), exact fractions; also a seeded simulation.
pA8, pB8 = F(7, 10), F(8, 10)
p8 = sum((pA8 if a else 1 - pA8) * (pB8 if b else 1 - pB8)
         for a in (0, 1) for b in (0, 1) if a or b)
sim8 = sum(1 for _ in range(200000) if random.random() < 0.7 or random.random() < 0.8) / 200000
check('T8 0.94', p8 == F(94, 100) and abs(sim8 - 0.94) < 0.005)

# 9. enumerate 3-day rosters from 10 teachers (teacher 0 is Jia).
cnt = sum(1 for r in permutations(range(10), 3) if 0 in r and r[0] != 0)
check('T9 144', cnt == 144)

# 10. min over the angle of the projection of 2a+b on a, |a|=3, |b|=4.
proj = min((2 * 9 + 3 * 4 * cos(radians(th / 10))) / 3 for th in range(3601))
check('T10 2', isclose(proj, 2, abs_tol=1e-9))

# 11. orbit: perigee altitude R, e=3/5; viewing angle at the apoapsis.
Rr = 1.0
a_ = 2 * Rr / (1 - 0.6); c_ = 0.6 * a_
dmax = max(sqrt((a_ * cos(u) - c_) ** 2 + ((a_ ** 2 - c_ ** 2) ** 0.5 * sin(u)) ** 2)
           for u in [i * 2 * pi / 20000 for i in range(20000)])
ang = 2 * degrees(asin(Rr / dmax))
check('T11 14.4', round(ang, 1) == 14.4 and isclose(dmax, 8, rel_tol=1e-6))

# 13. geometric iff middle^2 = product; test many angles off the axes.
def geo(u, v, w):
    return abs(v * v - u * w) < 1e-9


angles = [radians(d_) for d_ in range(1, 360) if d_ % 90]
opts = {
    'A': lambda a: (sin(a), cos(a), sin(a) / cos(a)),
    'B': lambda a: (sin(a), sin(a) / cos(a), cos(a)),
    'C': lambda a: (cos(a) ** 2, sin(a), (sin(a) / cos(a)) ** 2),
    'D': lambda a: (sin(a) ** 2, cos(a), (sin(a) / cos(a)) ** 2),
}
always = [k_ for k_, f in opts.items() if all(geo(*f(a)) for a in angles)]
check('T13 C', always == ['C'])

# 14. B is false (counterexample), A has an example.
data = [1, 2, 2, 3, 4]
med = sorted(data)[2]
check('T14 B false', sum(v > med for v in data) != sum(v < med for v in data))
check('T14 A possible', sum([1, 2, 3]) / 3 == sorted([1, 2, 3])[1])

# 15. cube [0,2]^3 with A origin, B(2,0,0), D(0,2,0); G(2,t,0).
O_ = sp.Matrix([1, 1, 1]); D_ = sp.Matrix([0, 2, 0]); A_ = sp.Matrix([0, 0, 0])
E_ = sp.Matrix([1, 0, 0]); F_ = sp.Matrix([2, 2, 1]); G_ = sp.Matrix([2, t, 0])
nrm = (F_ - E_).cross(G_ - E_)
ts = sp.solve(list((D_ - O_).cross(nrm)), t, dict=True)
claim1 = any(0 <= s_[t] <= 2 for s_ in ts)
claim2 = all((A_ - O_).dot(nrm.subs(t, tv)) == 0 for tv in [sp.Rational(i, 4) for i in range(9)])
u_ = (F_ - E_) / (F_ - E_).norm()
foot = E_ + u_ * (O_ - E_).dot(u_)
dist = (O_ - foot).norm()
claim3 = sp.simplify(2 * sp.sqrt(1 - dist ** 2) - sp.sqrt(2)) == 0
# 4: planes through EF; normal n ⊥ EF, parametrised by an angle; min radius.
w1 = (F_ - E_).cross(sp.Matrix([0, 0, 1])); w1 = w1 / w1.norm()
w2 = u_.cross(w1)
oe1 = float((O_ - E_).dot(w1)); oe2 = float((O_ - E_).dot(w2))
rmin = min(sqrt(1 - (oe1 * cos(phi) + oe2 * sin(phi)) ** 2) for phi in [i * pi / 3600 for i in range(3600)])
claim4 = isclose(pi * rmin ** 2, pi / 2, rel_tol=1e-4)
check('T15 claims', (claim1, claim2, claim3, claim4) == (True, False, True, True))
check('T15 D (three true)', sum((claim1, claim2, claim3, claim4)) == 3)

# 17. regression data; expected profit over integer x in [4,20].
xs = [4, 6, 8, 10]; ys = [12, 20, 28, 84]
mx = F(sum(xs), 4); my = F(sum(ys), 4)
sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
sxx = sum((a - mx) ** 2 for a in xs); syy = sum((b - my) ** 2 for b in ys)
r = float(sxy) / sqrt(float(sxx * syy))
ah = sxy / sxx; bh = my - ah * mx
check('T17(1) r=0.89', round(r, 2) == 0.89 and isclose(r, 7 * sqrt(10) / 25))
check('T17(1) y=11.2x-42.4', ah == F(56, 5) and bh == F(-212, 5))
pred12 = ah * 12 + bh
check('T17(2) prediction 92', pred12 == 92)
# (3) x=12: simulate the expectation by exact enumeration of q.
dist17 = {}
for q, pq in [(100 - 12, F(1, 4)), (90 - 12, F(1, 2)), (80 - 12, F(1, 4))]:
    dist17[12 * q - pred12] = dist17.get(12 * q - pred12, 0) + pq
check('T17(3) distribution', dist17 == {964: F(1, 4), 844: F(1, 2), 724: F(1, 4)})
check('T17(3) E=844', sum(v * pv for v, pv in dist17.items()) == 844)

# 18. cone r=sqrt2 (from AB=sqrt2), h=sqrt14; E with angle DCE=30 deg.
rr = sqrt(2); hh = sqrt(14)
check('T18(1) S=4sqrt2 pi', isclose(pi * rr * sqrt(rr ** 2 + hh ** 2), 4 * sqrt(2) * pi))
Pp = (0, 0, hh); Dp = (-rr, 0, 0); Cp = (rr, 0, 0)
Ep = (rr * cos(radians(240)), rr * sin(radians(240)), 0)   # angle DOE = 60 deg
vCD = [Dp[i] - Cp[i] for i in range(3)]; vCE = [Ep[i] - Cp[i] for i in range(3)]
angC = degrees(acos(sum(a * b for a, b in zip(vCD, vCE)) /
                    (sqrt(sum(a * a for a in vCD)) * sqrt(sum(a * a for a in vCE)))))
Ap = tuple((Pp[i] + Dp[i]) / 2 for i in range(3)); Bp = tuple((Pp[i] + Cp[i]) / 2 for i in range(3))
check('T18 data', isclose(angC, 30) and isclose(sqrt(sum((Ap[i] - Bp[i]) ** 2 for i in range(3))), sqrt(2)))
AE = [Ep[i] - Ap[i] for i in range(3)]
nPCD = (0, 1, 0)                                            # plane PCD is y=0
sin_t = abs(sum(a * b for a, b in zip(AE, nPCD))) / sqrt(sum(a * a for a in AE))
check('T18(2) arcsin(sqrt30/10)', isclose(sin_t, sqrt(30) / 10))

# 19. f(x)=x^2+ax+2ln x.
a = sp.symbols('a', real=True)
f = x ** 2 + a * x + 2 * sp.log(x)
fp = sp.diff(f, x)
a1 = sp.solve(fp.subs(x, 1), a)
check('T19(1) a=-4', a1 == [-4])
check('T19(1) increasing on (0,inf)', all(fp.subs({a: -4, x: sp.Rational(i, 7)}) >= 0 for i in range(1, 80)))


def strictly_decreasing(av):
    # f itself on a fine grid of [1/2, 2]: every step must go down
    xs_ = [0.5 + 1.5 * k_ / 6000 for k_ in range(6001)]
    fv = [v * v + av * v + 2 * __import__('math').log(v) for v in xs_]
    return all(u > w for u, w in zip(fv, fv[1:]))


check('T19(2) a<=-5', all(strictly_decreasing(v) for v in (-5, -5.01, -6, -50))
      and not any(strictly_decreasing(v) for v in (-4.99, -4.9, -4, 0)))
check('T19(2) a=-5 factorisation', sp.simplify(fp.subs(a, -5) - (2 * x - 1) * (x - 2) / x) == 0)

# 20. Gamma: x^2 - y^2/3 = 1, F1(-2,0), F2(2,0).
# (1) find P on Gamma with PF1 ⊥ PF2 numerically (on the circle x^2+y^2=4).
xp = sqrt(7 / 4); yp = sqrt(9 / 4)
check('T20(1) P on both', isclose(xp ** 2 - yp ** 2 / 3, 1) and isclose(xp ** 2 + yp ** 2, 4))
check('T20(1) area 3', isclose(0.5 * 4 * yp, 3))


def chord(theta):
    """intersections of the line through F2 with direction angle theta."""
    dx, dy = cos(theta), sin(theta)
    # (2+u dx)^2 - (u dy)^2/3 = 1
    A_ = dx * dx - dy * dy / 3; B_ = 4 * dx; C_ = 3
    if abs(A_) < 1e-12:
        return None
    D_ = B_ * B_ - 4 * A_ * C_
    if D_ <= 0:
        return None
    u1 = (-B_ + sqrt(D_)) / (2 * A_); u2 = (-B_ - sqrt(D_)) / (2 * A_)
    return (2 + u1 * dx, u1 * dy), (2 + u2 * dx, u2 * dy)


# (2) scan directions; |AB| = 6 exactly for x=2 and slopes ±1.
sols = []
for i in range(1, 180000):
    th = i * pi / 180000
    c_ = chord(th)
    if c_:
        (x1, y1), (x2, y2) = c_
        sols.append((abs(sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2) - 6), th))
hits = sorted(round(degrees(th)) for d_, th in sols if d_ < 1e-3)
check('T20(2) x=2, y=±(x-2)', sorted(set(hits)) == [45, 90, 135])
check('T20(2) lengths', all(isclose(sqrt((p[0][0] - p[1][0]) ** 2 + (p[0][1] - p[1][1]) ** 2), 6)
                            for p in [chord(pi / 2), chord(pi / 4), chord(3 * pi / 4)]))


# (3) for M(m,0): does some line through F2 meeting the right branch twice give MA ⊥ MB?
def exists_perp(mm):
    vals = []
    for i in range(1, 20000):
        th = pi / 3 + i * (pi / 3) / 20000      # slopes steeper than sqrt3, and vertical
        c_ = chord(th)
        if not c_ or c_[0][0] <= 0 or c_[1][0] <= 0:
            continue
        (x1, y1), (x2, y2) = c_
        vals.append((x1 - mm) * (x2 - mm) + y1 * y2)
    return any(v == 0 for v in vals) or any(a * b < 0 for a, b in zip(vals, vals[1:])) or min(abs(v) for v in vals) < 1e-9


check('T20(3) right-branch lines exist', chord(pi / 2)[0][0] > 0)
check('T20(3) m=-1 works for every line', all(abs((p[0][0] + 1) * (p[1][0] + 1) + p[0][1] * p[1][1]) < 1e-9
                                             for p in [chord(pi / 2), chord(1.2), chord(1.9)]))
check('T20(3) {-1} ∪ [5,∞)', all(exists_perp(v) for v in (5, 5.5, 8, 30)) and
      not any(exists_perp(v) for v in (-3, -1.5, -0.5, 0, 1, 2, 3, 4, 4.9)))
t_, s_ = sp.symbols('t_ s_')
check('T20(3) factorisation', sp.expand(9 * (1 + t_ ** 2) - 12 * t_ ** 2 * s_ + s_ ** 2 * (3 * t_ ** 2 - 1)
                                       - (3 * t_ ** 2 * (s_ - 1) * (s_ - 3) - (s_ - 3) * (s_ + 3))) == 0)

bad_ = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad_)}/{len(ok)} passed')
raise SystemExit(1 if bad_ else 0)
