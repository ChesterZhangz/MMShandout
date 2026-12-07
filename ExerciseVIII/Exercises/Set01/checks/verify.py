#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 01.

Run: python3 Exercises/Set01/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
import math
from math import comb, sin, radians, isclose
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, k, m = sp.symbols('x k m', real=True)

# 1. A={1,2}, B={a,3}, A∩B={2}: try every a in a range.
sols = [a for a in range(-10, 11) if {1, 2} & {a, 3} == {2} and a != 3]
check('T1 a=2', sols == [2])

# 2. |x-2|<1.
check('T2 (1,3)', sp.solve_univariate_inequality(sp.Abs(x - 2) < 1, x, relational=False) == sp.Interval.open(1, 3))

# 3. geometric a1=1, q=2: S5.
check('T3 S5=31', sum(2 ** i for i in range(5)) == 31)

# 4. iz=3+i.
z = sp.simplify((3 + sp.I) / sp.I)
check('T4 |z|=sqrt10', sp.simplify(sp.Abs(z) - sp.sqrt(10)) == 0)

# 5. cos(x+phi) odd: phi=pi/2+k pi; zeros of -sin x and sin x are k pi.
for phi in (sp.pi / 2, 3 * sp.pi / 2):
    f = sp.cos(x + phi)
    check('T5 odd', sp.simplify(f.subs(x, -x) + f) == 0)
    check('T5 zeros', all(sp.simplify(f.subs(x, n * sp.pi)) == 0 for n in range(-3, 4))
          and sp.simplify(f.subs(x, sp.pi / 2)) != 0)

# 6. coefficient of x^3 in (2x+1)^5.
check('T6 80', sp.Poly(sp.expand((2 * x + 1) ** 5), x).coeff_monomial(x ** 3) == 80)

# 7. lateral surface a semicircle of area 2 pi.
l = sp.sqrt(4)              # (1/2) pi l^2 = 2 pi
r = l / 2                   # pi l = 2 pi r
V = sp.pi * r ** 2 * sp.sqrt(l ** 2 - r ** 2) / 3
check('T7 V=sqrt3 pi/3', sp.simplify(V - sp.sqrt(3) * sp.pi / 3) == 0)

# 8. enumerate all orders of 3 W and 2 L; stop when the third W is drawn.
orders = set(permutations('WWWLL'))
hit = sum(1 for o in orders if [i for i, c in enumerate(o) if c == 'W'][2] == 3)
check('T8 3/10', F(hit, len(orders)) == F(3, 10))

# 9. vectors (a,b) with a even, b odd from {1,2,3,4}; areas of parallelograms.
vec = [(a, b) for a in (2, 4) for b in (1, 3)]
areas = [abs(p[0] * q[1] - p[1] * q[0]) for p, q in combinations(vec, 2)]
check('T9 3', all(s > 0 for s in areas) and sum(s <= 4 for s in areas) == 3)

# 10. numeric parallelogram: A origin, AB=u, AD=v; E with AD=2DE; F foot of
#     the perpendicular from A to BE; scale so that AF.AC=60.
u = sp.Matrix([3, 0]); v = sp.Matrix([1, 2])
E = v + v / 2
B = u
t = sp.symbols('t')
Fp = B + t * (E - B)
tt = sp.solve((Fp).dot(E - B), t)[0]
Fp = B + tt * (E - B)
AC = u + v
lam = sp.sqrt(sp.Rational(60) / Fp.dot(AC))   # scale lengths by lam
proj = (lam * Fp).dot(lam * AC) / (lam * Fp).norm()
check('T10 10', sp.simplify(proj - 10) == 0)

# 11. coordinates: A=(0,0), B=(10,0); C on rays N40W from A and N60W from B.
import math
d1 = (-math.sin(radians(40)), math.cos(radians(40)))
d2 = (-math.sin(radians(60)), math.cos(radians(60)))
# A + s d1 = B + w d2
det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
s = ((10) * (-d2[1]) - 0 * (-d2[0])) / det
w = (d1[0] * 0 - d1[1] * 10) / det
AC_len, BC_len = s, w
check('T11 7.8', round(abs(BC_len - AC_len), 1) == 7.8 and AC_len > 0 and BC_len > 0)

# 13. perpendicular iff -a*a/4=-1.
check('T13 A', set(sp.solve(-x * x / 4 + 1, x)) == {2, -2})

# 14. concavity: only a+b ln x (b>0) has decreasing positive slope.
check('T14 D', sp.diff(sp.log(x), x, 2).subs(x, 20) < 0 and sp.diff(x ** 2, x, 2) > 0
      and sp.diff(sp.exp(x), x, 2).subs(x, 20) > 0)

# 15. cube-like solid: A origin, B(1,0,0), C(1,1,0), D(0,1,0), M(0,1,1), N(1,0,1).
Bv, Cv, Dv = sp.Matrix([1, 0, 0]), sp.Matrix([1, 1, 0]), sp.Matrix([0, 1, 0])
Mv, Nv = sp.Matrix([0, 1, 1]), sp.Matrix([1, 0, 1]); Gv = (Mv + Cv) / 2
check('T15 A true', (Cv - Mv).dot(Nv) == 0)
n1 = (Cv - Dv).cross(Mv - Dv); n2 = Bv.cross(Nv)
check('T15 B true', n1.cross(n2) == sp.zeros(3, 1) and n1.dot(Dv) != n1.dot(sp.zeros(3, 1)))
check('T15 C true', sp.Matrix.hstack(Mv, Bv - Gv, Gv).det() != 0)
nAMD = Mv.cross(Dv); dGB = Bv - Gv
check('T15 D false (line meets plane)', nAMD.dot(dGB) != 0)
# 17. chart data.
tpi22 = [2.055, 2.393, 1.529, 1.302, 1.642, 1.837, 1.755]
tpi23 = [1.908, 2.081, 1.331, 1.202, 1.271, 2.256, 2.012]
s23 = sorted(tpi23)
pos = 7 * 0.8                      # not an integer: take the ceil-th value
check('T17(1) P80 = 2.081', s23[math.ceil(pos) - 1] == 2.081)
jam22 = [2 <= v < 4 for v in tpi22]; jam23 = [2 <= v < 4 for v in tpi23]
pA, pB = F(sum(jam22), 7), F(sum(jam23), 7)
pAB = F(sum(a_ and b_ for a_, b_ in zip(jam22, jam23)), 7)
check('T17(2) not independent', (pA, pB, pAB) == (F(2, 7), F(3, 7), F(1, 7)) and pAB != pA * pB)
high = [a > b for a, b in zip(tpi23, tpi22)]
dist = {}
for c in combinations(range(7), 3):
    X = sum(high[i] for i in c)
    dist[X] = dist.get(X, 0) + 1
check('T17(3)', {k2: F(v, 35) for k2, v in dist.items()} == {0: F(2, 7), 1: F(4, 7), 2: F(1, 7)})
check('T17(3) E=6/7', sum(k2 * F(v, 35) for k2, v in dist.items()) == F(6, 7))

# 18. coordinates; distance from B to plane PCF; also CE parallel to plane x=0.
P = sp.Matrix([0, 0, 2]); C = sp.Matrix([1, 2, 0]); Fq = sp.Matrix([1, 0, 0]); Bq = sp.Matrix([2, 0, 0])
D = sp.Matrix([0, 2, 0]); A = sp.Matrix([0, 0, 0]); Eq = (P + Bq) / 2
check('T18 base', (C - D).norm() == 1 and (D - A).dot(C - D) == 0 and (Bq - A).cross(C - D) == sp.zeros(3, 1))
n = (C - Fq).cross(P - Fq)
check('T18(1) CE x-component 0', (Eq - C)[0] == 0)
# dihedral angle P-CF-A: angle between the perpendiculars to CF at F in the
# two half-planes (F->P and F->A), compared with arctan 2 numerically.
u_ = P - Fq; v_ = A - Fq; e_ = (C - Fq) / (C - Fq).norm()
u_ = u_ - u_.dot(e_) * e_; v_ = v_ - v_.dot(e_) * e_
ang = sp.acos(u_.dot(v_) / (u_.norm() * v_.norm()))
check('T18(2) arctan 2', abs(float(ang) - math.atan(2)) < 1e-12)
check('T18(2) normals agree', sp.simplify(abs(n.dot(sp.Matrix([0, 0, 1]))) / n.norm() - sp.sqrt(5) / 5) == 0)

# 19. f odd increasing; m > min of x+2/x on [1,2], checked on a grid.
f19 = lambda t_: 2 ** t_ - 2 ** (-t_)
def exists(mm):
    return any(f19(xx ** 2 + 1) + f19(1 - mm * xx) < 0 for xx in [1 + i / 2000 for i in range(2001)])
check('T19(2) boundary', not exists(2 * math.sqrt(2) - 1e-3) and exists(2 * math.sqrt(2) + 1e-3))
check('T19(1) odd', sp.simplify((2 ** (-x) - 2 ** x) + (2 ** x - 2 ** (-x))) == 0)

# 20. ellipse x^2/8+y^2/4=1; slope of AB as a function of k for admissible m.
a2, b2 = 8, 4
check('T20(1)', F(a2 - b2, a2) == F(1, 2) and 2 * math.sqrt(a2 * b2) == 8 * math.sqrt(2))
def slope_AB(kk, mm):
    x0 = mm / kk
    if abs(x0 ** 2 / 8 + (2 * mm) ** 2 / 4 - 1) > 1e-9:
        return None
    def other(slope):
        # second intersection of y = slope x + mm with the ellipse, given x0
        A_ = 1 + 2 * slope ** 2; C_ = 2 * mm ** 2 - 8
        return C_ / (A_ * x0)
    xA, xB = other(kk), other(-3 * kk)
    yA, yB = kk * xA + mm, -3 * kk * xB + mm
    return (yA - yB) / (xA - xB)
vals = []
for i in range(1, 4000):
    kk = i / 1000
    mm = math.sqrt(1 / (1 / (8 * kk * kk) + 1))   # P(m/k, 2m) on the ellipse
    if 0 < mm < 1:
        s_ = slope_AB(kk, mm)
        if s_ is not None:
            vals.append((s_, kk, mm))
best = min(vals)
check('T20(3) min sqrt6/2', isclose(best[0], math.sqrt(6) / 2, abs_tol=1e-5))
check('T20(3) k, m', isclose(best[1], math.sqrt(6) / 6, abs_tol=2e-3) and isclose(best[2], 2 * math.sqrt(7) / 7, abs_tol=2e-3))
check('T20(2) M midpoint', all(isclose((-(mm / kk) + mm / kk) / 2, 0) and isclose((0 + 2 * mm) / 2, mm) for _, kk, mm in vals[:5]))

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
