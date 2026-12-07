#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 17.

Run: python3 Exercises/Set17/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem by a route
different from the written solution (enumeration, sampling, coordinates,
numerical search) wherever one is available.
"""
from fractions import Fraction as F
from itertools import combinations, product
import math
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x = sp.symbols('x', real=True)
random.seed(17)

# 1. A-B = {x in A and x not in B}: sample points and compare with (1,2].
A = lambda t: 0 <= t <= 2
B = lambda t: t - 1 <= 0
pts = [F(k, 100) for k in range(-300, 301)]
diff = [t for t in pts if A(t) and not B(t)]
check('T1 (1,2]', min(diff) == F(101, 100) and max(diff) == 2
      and all(F(1) < t <= 2 for t in diff) and len(diff) == 100)
check('T1 sympy', sp.Interval(0, 2) - sp.Interval(-sp.oo, 1) == sp.Interval.Lopen(1, 2))

# 2. f(n)=i^(n+1)+...+i^(n+5); count distinct non-real values of f(n1)+f(n2).
I = sp.I
vals = {sp.expand(sum(I ** (n + j) for j in range(1, 6))) for n in range(1, 13)}
sums = {sp.expand(u + v) for u in vals for v in vals}
check('T2 6', len([s for s in sums if sp.im(s) != 0]) == 6)

# 3. arithmetic sequence with a1=-6, a3=0: list the partial sums and take
#    the least one (and check the original S8 = 36 of the exam key).
d3 = F(0 - (-6), 2)
terms = [-6 + k * d3 for k in range(60)]
part = [sum(terms[:n]) for n in range(1, 61)]
check('T3 min -9 at n=2,3', min(part) == -9 and [n + 1 for n, v in enumerate(part) if v == -9] == [2, 3])
check('T3 original S8=36', part[7] == 36)

# 4. l1:(m-2)x-3y-1=0, l2: mx+(m+2)y+1=0 parallel and distinct.
good = []
for m in [F(k, 4) for k in range(-80, 81)]:
    if (m - 2) * (m + 2) - (-3) * m != 0:
        continue
    # distinct: the coefficient vectors (a,b,c) are not proportional
    v1, v2 = (m - 2, F(-3), F(-1)), (m, m + 2, F(1))
    prop = all(v1[i] * v2[j] == v1[j] * v2[i] for i in range(3) for j in range(3))
    if not prop:
        good.append(m)
check('T4 m=-4', good == [-4])

# 5. y=log_{1/2}(x^2-4x+3): sample the derivative sign on the domain.
y5 = sp.log(x ** 2 - 4 * x + 3, sp.Rational(1, 2))
dy = sp.lambdify(x, sp.diff(y5, x))
inc_left = all(dy(t) > 0 for t in [-50 + k * 0.05 for k in range(1000)] if t < 1)
dec_right = all(dy(t) < 0 for t in [3.001 + k * 0.05 for k in range(1000)])
check('T5 (-oo,1)', inc_left and dec_right
      and sp.solve_univariate_inequality(x ** 2 - 4 * x + 3 > 0, x, relational=False)
      == sp.Union(sp.Interval.open(-sp.oo, 1), sp.Interval.open(3, sp.oo)))

# 6. angle of (1,2) and (m,4) acute: compute the angle for sample m.
def acute(m):
    c = (m + 8) / math.hypot(1, 2) / math.hypot(m, 4)
    c = max(-1.0, min(1.0, c))
    ang = math.acos(c)
    return 1e-9 < ang < math.pi / 2 - 1e-12
ms = [k / 8 for k in range(-200, 201)]
check('T6 (-8,2)u(2,oo)', all(acute(m) == (-8 < m < 2 or m > 2) for m in ms))

# 7. right prism, all edges a, volume 18; circumscribed sphere volume.
a = sp.symbols('a', positive=True)
aa = sp.solve(sp.sqrt(3) / 4 * a ** 3 - 18, a)[0]
P = [sp.Matrix([0, 0, 0]), sp.Matrix([aa, 0, 0]), sp.Matrix([aa / 2, aa * sp.sqrt(3) / 2, 0])]
P += [p + sp.Matrix([0, 0, aa]) for p in P]
cen = sum(P, sp.zeros(3, 1)) / 6
R2 = [sp.simplify((p - cen).dot(p - cen)) for p in P]
check('T7 equidistant', len(set(R2)) == 1)
V7 = sp.Rational(4, 3) * sp.pi * sp.sqrt(R2[0]) ** 3
check('T7 28sqrt7pi/3', sp.simplify(V7 - 28 * sp.sqrt(7) * sp.pi / 3) == 0)

# 8. ellipse a=3, b=2 (e=sqrt5/3): search P on the ellipse such that the
#    midpoint M of PF1 lies on x^2+y^2=b^2 and OM is perpendicular to PF1;
#    and check that other eccentricities fail.
def tangent_mid_exists(aa_, bb_):
    c_ = math.sqrt(aa_ * aa_ - bb_ * bb_)
    best = 1e9
    for k in range(200000):
        t = 2 * math.pi * k / 200000
        px, py = aa_ * math.cos(t), bb_ * math.sin(t)
        mx, my = (px - c_) / 2, py / 2
        dx, dy_ = px + c_, py
        err = abs(mx * mx + my * my - bb_ * bb_) + abs(mx * dx + my * dy_) / math.hypot(dx, dy_)
        best = min(best, err)
    return best
check('T8 sqrt5/3 works', tangent_mid_exists(3, 2) < 1e-4)
check('T8 other e fails', tangent_mid_exists(3, 2.3) > 1e-2 and tangent_mid_exists(3, 1.6) > 1e-2)

# 9. iterate the recurrence exactly.
an = [F(1)]
for _ in range(11):
    an.append(an[-1] / (2 * an[-1] + 1))
check('T9 10/21', sum(an[k] * an[k + 1] for k in range(10)) == F(10, 21))

# 10. sin(wx-pi/3) has no extremum on (0,pi): a critical point
#     wx-pi/3 = pi/2+k pi lies strictly inside (0,pi).
def no_extremum(w):
    for k in range(-5, 50):
        t = (math.pi / 2 + k * math.pi + math.pi / 3) / w
        if 0 < t < math.pi - 1e-12:
            return False
    return True
ws = [k / 600 for k in range(1, 1200)]
check('T10 (0,5/6]', all(no_extremum(w) == (w <= 5 / 6 + 1e-12) for w in ws) and no_extremum(5 / 6))

# 11. AB=1: maximise L(t)=2 sqrt(1/4-t^2)+pi t over OC=t in (0,1/2).
Lmax = max(2 * math.sqrt(0.25 - t * t) + math.pi * t for t in [k / 10 ** 6 * 0.5 for k in range(1, 10 ** 6)])
check('T11 sqrt(pi^2+4)/2', abs(Lmax - math.sqrt(math.pi ** 2 + 4) / 2) < 1e-9)

# 13. which inequality is equivalent to m>n for positive m,n,a != 1.
def sample():
    while True:
        v = [random.choice([random.uniform(0.05, 0.95), random.uniform(1.05, 9)]) for _ in range(3)]
        if v[0] != v[1]:
            return v
opts = {'A': lambda m, n, a_: a_ ** m > a_ ** n,
        'B': lambda m, n, a_: math.log(m, a_) > math.log(n, a_),
        'C': lambda m, n, a_: m ** a_ > n ** a_,
        'D': lambda m, n, a_: math.log(a_, m) > math.log(a_, n)}
eq = {k: all(f(*s) == (s[0] > s[1]) for s in [sample() for _ in range(3000)]) for k, f in opts.items()}
check('T13 C only', eq == {'A': False, 'B': False, 'C': True, 'D': False})

# 14. number of triangles for each option (SSA by solving c from the law
#     of cosines a^2=b^2+c^2-2bc cosA; AAA has infinitely many).
def ssa_count(a_, b_, A_):
    c = sp.symbols('c', positive=True)
    sols = sp.solve(sp.Eq(a_ ** 2, b_ ** 2 + c ** 2 - 2 * b_ * c * sp.cos(A_)), c)
    return len([s for s in sols if s.is_real and s > 0])
cnt = {'A': ssa_count(3, 4, sp.pi / 4), 'B': ssa_count(2, 4, sp.pi / 3), 'D': ssa_count(2 * sp.sqrt(3), 4, sp.pi / 3)}
check('T14 D only', cnt == {'A': 2, 'B': 0, 'D': 1})

# 15. "quasi-odd": for every x there is t with f(t)=-f(x); test on samples
#     by searching t on a fine grid of the domain.
def quasi_odd(f, dom, xs):
    grid = [dom(k) for k in range(1, 40000)]
    vals_ = [f(t) for t in grid if t is not None]
    for x0 in xs:
        target = -f(x0)
        if min(abs(v - target) for v in vals_) > 1e-2:
            return False
    return True
check('T15 x^2 no', not quasi_odd(lambda t: t * t, lambda k: -20 + k * 0.001, [0.5, 1, 2]))
check('T15 ln yes', quasi_odd(math.log, lambda k: k * 0.0025, [0.3, 2, 7]))
check('T15 x+1/x yes', quasi_odd(lambda t: t + 1 / t, lambda k: (-50 + k * 0.0025) if abs(-50 + k * 0.0025) > 1e-9 else None, [0.3, 2, -4]))
check('T15 cos yes', quasi_odd(math.cos, lambda k: -10 + k * 0.0005, [0.3, 2, 5]))

# 17. data: range, median, probability, regression.
wx = [89, 88, 66, 59, 93, 73, 82, 77, 100, 67]
fy = [28, 27, 24, 23, 29, 25, 29, 25, 30, 23]
sy = sorted(fy)
med = F(sy[4] + sy[5], 2)
check('T17(1) range 7, median 26', max(fy) - min(fy) == 7 and med == 26)
pairs = list(combinations(range(10), 2))
hit = sum(1 for i, j in pairs if (fy[i] > med) != (fy[j] > med))
check('T17(2) 5/9', F(hit, len(pairs)) == F(5, 9))
xb, yb = F(sum(wx), 10), F(sum(fy), 10)
Sxx = sum((F(u) - xb) ** 2 for u in wx)
Sxy = sum((F(u) - xb) * (F(v) - yb) for u, v in zip(wx, fy))
check('T17 reference data', (xb, yb, Sxx, Sxy) == (F(794, 10), F(263, 10), F(15784, 10), F(2928, 10)))
bh = Sxy / Sxx
ah = yb - bh * xb
check('T17(3) b=0.186, a=11.571', round(float(bh), 3) == 0.186 and round(float(ah), 3) == 11.571)
# least squares by sympy as a different route
bb, cc = sp.symbols('bb cc')
Q = sum((v - bb * u - cc) ** 2 for u, v in zip(wx, fy))
ls = sp.solve([sp.diff(Q, bb), sp.diff(Q, cc)], [bb, cc])
check('T17(3) least squares', abs(float(ls[bb]) - float(bh)) < 1e-12 and abs(float(ls[cc]) - float(ah)) < 1e-12)
check('T17(3) predict 24.6', round(0.186 * 70 + 11.571, 1) == 24.6 and round(float(bh * 70 + ah), 1) == 24.6
      and round(0.186 * 70 + float(yb) - 0.186 * float(xb), 1) == 24.6)

# 18. regular prism AB=AA1=2 in coordinates (A origin, B on the x-axis).
Ap = sp.Matrix([0, 0, 0]); Bp = sp.Matrix([2, 0, 0]); Cp = sp.Matrix([1, sp.sqrt(3), 0])
A1 = Ap + sp.Matrix([0, 0, 2]); B1 = Bp + sp.Matrix([0, 0, 2])
Ep = (Bp + B1) / 2; Fp = (Ap + Cp) / 2
nrm = (Ep - A1).cross(Cp - A1)
check('T18(1) BF parallel to plane', nrm.dot(Fp - Bp) == 0 and nrm.dot(Bp - A1) != 0)
cosang = abs(nrm.dot(sp.Matrix([0, 0, 1]))) / nrm.norm()
check('T18(2) pi/4', sp.simplify(cosang - sp.sqrt(2) / 2) == 0)
# the edge: P=2B-A lies on line A1E and in the base; AC is perpendicular to CP
Pp = 2 * Bp - Ap
check('T18(2) P on A1E, AC perp CP', (Pp - A1).cross(Ep - A1) == sp.zeros(3, 1) and (Cp - Ap).dot(Pp - Cp) == 0)
# the solution's coordinates (AC on the y-axis): normal (0,1,1)
A1s, Cs, Es = sp.Matrix([0, 0, 2]), sp.Matrix([0, 2, 0]), sp.Matrix([sp.sqrt(3), 1, 1])
ns = sp.Matrix([0, 1, 1])
check('T18(2) solution normal', ns.dot(Cs - A1s) == 0 and ns.dot(Es - A1s) == 0
      and (Es - sp.Matrix([sp.sqrt(3), 1, 0])).norm() == 1 and (sp.Matrix([sp.sqrt(3), 1, 0])).norm() == 2)

# 19. f(x)=(3^x-1)/(3^x+1): odd, f'>0; boundary of a on a grid.
f19 = (3 ** x - 1) / (3 ** x + 1)
check('T19(1) odd', sp.simplify(f19.subs(x, -x) + f19) == 0)
fp = sp.lambdify(x, sp.diff(f19, x))
check('T19(1) f\'>0', all(fp(t) > 0 for t in [-30 + k * 0.01 for k in range(6001)]))
ff = sp.lambdify(x, f19)
xs19 = [k / 200 for k in range(1, 2001)]
def holds(aa_):
    return all(ff(aa_ + math.log(t)) + ff(-t) <= 1e-15 for t in xs19)
check('T19(2) a<=1', holds(1.0) and holds(0.5) and not holds(1.01) and not holds(1.2))

# 20. (1) distance from F2 to the asymptote; (2) area; (3) m range.
b20 = sp.sqrt(2); c20 = sp.sqrt(1 + b20 ** 2)
check('T20(1) e=sqrt3', sp.simplify(abs(b20 * c20) / sp.sqrt(b20 ** 2 + 1) - sp.sqrt(2)) == 0 and c20 == sp.sqrt(3))
# (2): find P on the right branch with angle F1PF2 = pi/3 numerically
best = None
for k in range(1, 400000):
    t = k * 1e-5
    px, py = math.cosh(t), math.sqrt(2) * math.sinh(t)
    u1 = (px + math.sqrt(3), py); u2 = (px - math.sqrt(3), py)
    ang = math.acos((u1[0] * u2[0] + u1[1] * u2[1]) / math.hypot(*u1) / math.hypot(*u2))
    if best is None or abs(ang - math.pi / 3) < best[0]:
        best = (abs(ang - math.pi / 3), px, py)
check('T20(2) area 2sqrt3', best[0] < 1e-4 and abs(math.sqrt(3) * best[2] - 2 * math.sqrt(3)) < 1e-3)
# (3): for sample m, search k with two intersections and OA.OB=0
def admissible(m):
    for j in range(-40000, 40001):
        kk = j * 1e-4
        A2 = 2 - kk * kk
        if abs(A2) < 1e-9:
            continue
        disc = 4 * kk * kk * m * m + 4 * A2 * (m * m + 2)
        if disc <= 0:
            continue
        s1 = 2 * kk * m / A2; p1 = -(m * m + 2) / A2
        dot = p1 + kk * kk * p1 + kk * m * s1 + m * m
        if abs(dot) < 2e-3:
            return True
    return False
check('T20(3) m=sqrt2 ok', admissible(math.sqrt(2)) and admissible(-math.sqrt(2)))
check('T20(3) |m|<sqrt2 fails', not admissible(1.3) and not admissible(0.5) and not admissible(0.0))
check('T20(3) |m|>sqrt2 ok', admissible(2.0) and admissible(3.0) and admissible(-5.0))
# m^2=6 forces k^2=2 (parallel to an asymptote): exactly one intersection
k6 = sp.sqrt(2); m6 = sp.sqrt(6)
check('T20(3) m^2=6 excluded', sp.simplify(m6 ** 2 - 2 * k6 ** 2 - 2) == 0
      and len(sp.solve(sp.Eq(2 * x ** 2 - (k6 * x + m6) ** 2, 2), x)) == 1)

bad = [n for n, v in ok if not v]
for n, v in ok:
    print(('PASS ' if v else 'FAIL ') + n)
print(f'{len(ok) - len(bad)}/{len(ok)} checks passed')
raise SystemExit(1 if bad else 0)
