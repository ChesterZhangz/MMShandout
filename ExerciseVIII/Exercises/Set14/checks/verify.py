#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 14.

Run: python3 Exercises/Set14/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
coordinates, numerical search).
"""
from fractions import Fraction as F
import math
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, t = sp.symbols('x t', real=True)

# 1. [1,4] ∪ [2,5].
check('T1 [1,5]', sp.Union(sp.Interval(1, 4), sp.Interval(2, 5)) == sp.Interval(1, 5))

# 2. 2z + conj(z) = 1 + i: solve for real and imaginary parts.
a, b = sp.symbols('a b', real=True)
z = a + sp.I * b
sol = sp.solve([sp.re(sp.expand(2 * z + sp.conjugate(z) - 1 - sp.I)),
                sp.im(sp.expand(2 * z + sp.conjugate(z) - 1 - sp.I))], [a, b], dict=True)
check('T2 z=1/3+i', len(sol) == 1 and sol[0][a] == sp.Rational(1, 3) and sol[0][b] == 1)

# 3. area (Heron's formula, no sine) equal to (a^2+b^2-c^2)/4: for several
#    pairs (a,b) let the angle C run over (0,pi), place the triangle in
#    coordinates to get c, and find every C where the two sides agree.
def heron(p_, q_, r_):
    s_ = (p_ + q_ + r_) / 2
    return math.sqrt(max(s_ * (s_ - p_) * (s_ - q_) * (s_ - r_), 0.0))
def gap3(aa, bb, C):
    c_ = math.dist((aa, 0.0), (bb * math.cos(C), bb * math.sin(C)))
    return heron(aa, bb, c_) - (aa * aa + bb * bb - c_ * c_) / 4
roots3 = []
for aa, bb in [(1, 1), (2, 3), (5, 2), (3, 7)]:
    N3 = 20000
    for i in range(1, N3 - 1):
        u, v = math.pi * i / N3, math.pi * (i + 1) / N3
        if gap3(aa, bb, u) * gap3(aa, bb, v) < 0:
            for _ in range(60):
                w = (u + v) / 2
                u, v = (w, v) if gap3(aa, bb, u) * gap3(aa, bb, w) > 0 else (u, w)
            roots3.append(u)
check('T3 C=pi/4', len(roots3) == 4 and all(math.isclose(r_, math.pi / 4, rel_tol=1e-9) for r_ in roots3))

# 4. slope of x^3-2x at x=1 by a difference quotient; inclination pi/4.
f4 = lambda u: u ** 3 - 2 * u
k4 = (f4(1 + 1e-7) - f4(1 - 1e-7)) / 2e-7
check('T4 pi/4', math.isclose(math.atan(k4), math.pi / 4, rel_tol=1e-6))

# 5. odd f, f(x)=e^{ax} for x<0, f(ln 2)=-4: scan integer a.
cands = [aa for aa in range(-6, 7) if math.isclose(-math.exp(aa * (-math.log(2))), -4)]
check('T5 a=-2', cands == [-2])

# 6. coefficient of x^2 in (x+a)^5 equals 10 (real a).
aa = sp.symbols('aa', real=True)
coef = sp.Poly(sp.expand((x + aa) ** 5), x).coeff_monomial(x ** 2)
check('T6 a=1', sp.solve(sp.Eq(coef, 10), aa) == [1])

# 7. cylinder r=h=10 minus cone (apex at bottom centre, base = top face).
r = h = 10
S7 = 2 * sp.pi * r * h + sp.pi * r ** 2 + sp.pi * r * sp.sqrt(r ** 2 + h ** 2)
check('T7 (300+100sqrt2)pi', sp.simplify(S7 - (300 + 100 * sp.sqrt(2)) * sp.pi) == 0)

# 8. enumerate the 8 hit/miss sequences of 3 independent shots, p = 0.6 = 3/5.
from itertools import product
p8 = F(3, 5)
pass8 = sum(p8 ** sum(seq) * (1 - p8) ** (3 - sum(seq)) for seq in product((0, 1), repeat=3) if sum(seq) >= 2)
check('T8 0.648', pass8 == F(81, 125) and float(pass8) == 0.648)

# 9. geometric, strictly increasing, a1 a10 = a8, S4-S1 = 21/4: search over (a1, q).
q, a1 = sp.symbols('q a1', real=True)
sols = sp.solve([a1 * a1 * q ** 9 - a1 * q ** 7, a1 * q + a1 * q ** 2 + a1 * q ** 3 - sp.Rational(21, 4)], [a1, q], dict=True)
inc = []
for s_ in sols:
    terms = [s_[a1] * s_[q] ** k for k in range(8)]
    if s_[a1] != 0 and all(terms[i] < terms[i + 1] for i in range(7)):
        inc.append(s_[q])
check('T9 q=4', inc == [4])

# 10. regular hexagon side 2; dot product AD.BP over a fine grid inside.
verts = [(2 * math.cos(math.pi * (1 + k / 3)), 2 * math.sin(math.pi * (1 + k / 3))) for k in range(6)]
Av, Bv, Cv, Dv = verts[0], verts[1], verts[2], verts[3]   # A(-2,0), B, C, D(2,0)


def inside(px, py):
    for i in range(6):
        x1, y1 = verts[i]; x2, y2 = verts[(i + 1) % 6]
        if (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1) < -1e-12:
            return False
    return True


vals = []
for i in range(-200, 201):
    for j in range(-200, 201):
        px, py = i / 100, j / 100
        if inside(px, py):
            vals.append((Dv[0] - Av[0]) * (px - Bv[0]) + (Dv[1] - Av[1]) * (py - Bv[1]))
check('T10 hexagon order', math.isclose(Av[0], -2) and math.isclose(Dv[0], 2) and math.isclose(math.hypot(Bv[0] - Av[0], Bv[1] - Av[1]), 2))
check('T10 [-4,12]', math.isclose(min(vals), -4, abs_tol=1e-9) and math.isclose(max(vals), 12, abs_tol=1e-9))

# 11. B=(0,0), A=(0,8), C=(6,0); centre O at distance 13 from A and C, on B's side of AC.
cx, cy = sp.symbols('cx cy', real=True)
cs = sp.solve([cx ** 2 + (cy - 8) ** 2 - 169, (cx - 6) ** 2 + cy ** 2 - 169], [cx, cy], dict=True)
side = lambda X, Y: 8 * X + 6 * Y - 48
Osol = [c for c in cs if side(c[cx], c[cy]) * side(0, 0) > 0]
OB = math.hypot(float(Osol[0][cx]), float(Osol[0][cy]))
check('T11 7.3', len(Osol) == 1 and round(OB, 1) == 7.3)
# the removed part is the minor arc: B and the minor arc lie on opposite sides
mid = (3, 4)   # midpoint of AC; the minor arc is beyond it, away from O
check('T11 minor arc', side(float(Osol[0][cx]), float(Osol[0][cy])) < 0 < side(mid[0] + 1, mid[1] + 1))

# 13. l perpendicular to two parallel lines in alpha (z=0) but lying in alpha.
l_dir = sp.Matrix([0, 1, 0]); m1 = sp.Matrix([1, 0, 0])
check('T13 not sufficient', l_dir.dot(m1) == 0 and l_dir[2] == 0)
check('T13 necessary', all(sp.Matrix([0, 0, 1]).dot(sp.Matrix([u, v, 0])) == 0 for u, v in [(1, 2), (3, -1)]))

# 14. frequency bar chart: expand to 10 values each and compute percentile and variance.
def percentile(data, p):
    d = sorted(data); n = len(d); i = n * p
    if i == int(i):
        i = int(i); return (d[i - 1] + d[i]) / 2
    return d[int(i)]


def var(data):
    m = sum(data) / len(data); return sum((u - m) ** 2 for u in data) / len(data)


for nrep in (10, 20, 40):
    A14 = [3] * (2 * nrep // 10) + [4] * (7 * nrep // 10) + [5] * (1 * nrep // 10)
    B14 = [2] * (1 * nrep // 10) + [3] * (2 * nrep // 10) + [4] * (4 * nrep // 10) + [5] * (3 * nrep // 10)
    check(f'T14 C (n={nrep})', percentile(A14, .75) < percentile(B14, .75) and var(A14) < var(B14))
check('T14 variances', math.isclose(var(A14), 0.29) and math.isclose(var(B14), 0.89))

# 15. options A false, B true, C false, D false.
zA = sp.I
check('T15 A false', sp.simplify(zA ** 2 - sp.Abs(zA) ** 2) != 0)
mx = max(abs(complex(math.cos(th), math.sin(th)) - (1 + 1j)) for th in [k * 2 * math.pi / 20000 for k in range(20000)])
check('T15 B true', math.isclose(mx, math.sqrt(2) + 1, rel_tol=1e-6))
zc = sp.expand((1 - 2 * sp.I) ** 2)
check('T15 C false', sp.re(zc) < 0 and -sp.im(zc) > 0)
pp, qq = sp.symbols('pp qq', real=True)
root = 1 - 3 * sp.I
sd = sp.solve([sp.re(sp.expand(root ** 2 + pp * root + qq)), sp.im(sp.expand(root ** 2 + pp * root + qq))], [pp, qq], dict=True)
check('T15 D false (q=10)', sd[0][qq] == 10)

# 17. correlation coefficients and regression with numpy-free formulas (different arrangement).
X = [2, 4, 5, 6, 8]; Z = [9, 8, 12, 10, 11]; Y = [3, 4, 5, 5, 8]
n = 5


def corr(u, v):
    su, sv = sum(u), sum(v)
    num = n * sum(p * w for p, w in zip(u, v)) - su * sv
    den = math.sqrt((n * sum(p * p for p in u) - su ** 2) * (n * sum(w * w for w in v) - sv ** 2))
    return num / den


r1, r2 = corr(X, Y), corr(Z, Y)
check('T17(1) r1=0.96, r2=0.59', round(r1, 2) == 0.96 and round(r2, 2) == 0.59 and abs(r1) > abs(r2))
check('T17(1) exact', math.isclose(r1, 4 * math.sqrt(70) / 35) and math.isclose(r2, math.sqrt(35) / 10))
bh = (n * sum(p * w for p, w in zip(X, Y)) - sum(X) * sum(Y)) / (n * sum(p * p for p in X) - sum(X) ** 2)
ah = sum(Y) / n - bh * sum(X) / n
check('T17(2) y=0.8x+1', math.isclose(bh, 0.8) and math.isclose(ah, 1))
check('T17(2) prediction 6.6', math.isclose(bh * 7 + ah, 6.6))
# (3) high-yield fields: observed above predicted; enumerate all pairs.
from itertools import combinations as comb2
high = [y_ > bh * x_ + ah + 1e-12 for x_, y_ in zip(X, Y)]
pairs = list(comb2(range(5), 2))
check('T17(3) fields 1 and 5', high == [True, False, False, False, True])
check('T17(3) 3/5', F(sum(1 for c in pairs if high[c[0]] + high[c[1]] == 1), len(pairs)) == F(3, 5))

# 18. regular frustum AB=4, A1B1=2, AA1=sqrt6: coordinates, volume by prismatoid formula,
#     dihedral angle A1-BD-C1 from normals.
hh = sp.symbols('hh', positive=True)
hs = sp.solve(sp.Eq(1 + 1 + hh ** 2, 6), hh)[0]      # A(-2,-2,0), A1(-1,-1,h)
check('T18 h=2', hs == 2)
Am = 16; Atop = 4; Amid = 3 ** 2                         # midsection side 3
V = sp.Rational(1, 6) * hs * (Am + 4 * Amid + Atop)
check('T18(1) 56/3', V == sp.Rational(56, 3))
P = lambda *c: sp.Matrix(c)
B_, D_ = P(2, -2, 0), P(-2, 2, 0)
A1_, C1_ = P(-1, -1, 2), P(1, 1, 2)
n1 = (D_ - B_).cross(A1_ - B_); n2 = (D_ - B_).cross(C1_ - B_)
# dihedral via perpendiculars to BD inside each half-plane
dBD = (D_ - B_) / (D_ - B_).norm()
foot = lambda Q: B_ + dBD * (Q - B_).dot(dBD)
u1, u2 = A1_ - foot(A1_), C1_ - foot(C1_)
cosang = sp.simplify(u1.dot(u2) / (u1.norm() * u2.norm()))
check('T18(2) cos=1/3', cosang == sp.Rational(1, 3) and abs(sp.simplify(n1.dot(n2) / (n1.norm() * n2.norm()))) == sp.Rational(1, 3))

# 19. f(x)=e^x-a(x+1). (1) a=2: tangent at 0 and sign of f' on a grid.
f19 = lambda u, a_: math.exp(u) - a_ * (u + 1)
d19 = lambda u, a_: (f19(u + 1e-6, a_) - f19(u - 1e-6, a_)) / 2e-6
a19 = [a_ for a_ in [k / 100 for k in range(-500, 501)] if math.isclose(d19(0, a_), -1, abs_tol=1e-6)]
check('T19(1) slope -1 gives a=2', a19 == [2.0])
check('T19(1) tangent y=-x-1 not the line x+y=0', math.isclose(f19(0, 2), -1) and f19(0, 2) != 0)
grid19 = [k / 1000 for k in range(-8000, 8001)]
check('T19(1) monotone at ln2', all((d19(u, 2) < 0) == (u < math.log(2)) for u in grid19 if abs(u - math.log(2)) > 1e-3))


def zeros19(a_):
    # count sign changes of f on a fine grid over [-60, 60], plus exact zeros at grid points
    pts = [-60 + k * 0.001 for k in range(120001)]
    cnt, prev = 0, f19(pts[0], a_)
    for u in pts[1:]:
        cur = f19(u, a_)
        if prev == 0 or prev * cur < 0:
            cnt += 1
        prev = cur
    return cnt


cases = {-2: 1, -0.5: 1, 0: 0, 0.3: 0, 0.9: 0, 1.05: 2, 1.5: 2, 3: 2, 10: 2}
check('T19(2) two zeros iff a>1', all(zeros19(a_) == c for a_, c in cases.items()))
check('T19(2) a=1 single zero at 0', f19(0, 1) == 0 and min(f19(u, 1) for u in grid19) >= -1e-12)
check('T19(2) f(4a)>0 bound', all(f19(4 * a_, a_) >= 3 * a_ + 1 for a_ in [1.01, 1.5, 2, 5, 20]))

# 20. (1) e=5/3 through (3sqrt2,4); (2) numeric minimum over the right branch;
#     (3) numeric scan over lines through F(5,0) meeting both branches.
A2, B2 = sp.symbols('A2 B2', positive=True)
s20 = sp.solve([sp.Eq((A2 + B2) / A2, sp.Rational(25, 9)), sp.Eq(18 / A2 - 16 / B2, 1)], [A2, B2], dict=True)
check('T20(1) 9,16', s20 == [{A2: 9, B2: 16}])
best = min(math.hypot(3 * math.cosh(s) - 0, 4 * math.sinh(s) - 4) + math.hypot(3 * math.cosh(s) + 5, 4 * math.sinh(s))
           for s in [k / 20000 for k in range(-60000, 60001)])
check('T20(2) 6+sqrt41', math.isclose(best, 6 + math.sqrt(41), rel_tol=1e-7))
lams = []
for k in range(1, 4000):
    th = math.pi * k / 4000              # direction angle of l
    dx, dy = math.cos(th), math.sin(th)
    # points F + s(dx,dy) on x^2/9 - y^2/16 = 1
    qa = dx * dx / 9 - dy * dy / 16; qb = 2 * 5 * dx / 9; qc = 25 / 9 - 1
    if abs(qa) < 1e-12:
        continue
    disc = qb * qb - 4 * qa * qc
    if disc <= 0:
        continue
    ss = [(-qb + sg * math.sqrt(disc)) / (2 * qa) for sg in (1, -1)]
    pts = [(5 + s_ * dx, s_ * dy, s_) for s_ in ss]
    left = [p for p in pts if p[0] < 0]; right = [p for p in pts if p[0] > 0]
    if len(left) == 1 and len(right) == 1:
        sA, sB = left[0][2], right[0][2]
        lams.append(-sA / sB)          # AF = F - A = -sA d, FB = sB d
check('T20(3) sup = -4', max(lams) < -4 and max(lams) > -4.01 and min(lams) < -1e3)
check('T20(3) x-axis gives -4', math.isclose((5 - (-3)) / (3 - 5), -4))

bad = [n_ for n_, c in ok if not c]
for n_, c in ok:
    print(('PASS ' if c else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
