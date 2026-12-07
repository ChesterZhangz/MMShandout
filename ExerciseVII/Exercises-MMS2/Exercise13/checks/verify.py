"""Exercise 13 (MMS2): independent checks of every answer (coordinates, vectors, exact arithmetic).

Coordinate convention of the figures: x toward the lower left, y to the right, z up.
Run: python3 checks/verify.py   (prints the number of passed checks)
"""
import math
import random
import sympy as sp

passed = 0


def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1


V = sp.Matrix


def cross(a, b):
    return a.cross(b)


def dot(a, b):
    return (a.T * b)[0]


def norm(a):
    return sp.sqrt(dot(a, a))


# ---------------------------------------------------------------- P01
# two frustums, lateral developments with equal central angles <=> equal (R-r)/l
l1 = sp.sqrt(8 ** 2 + (15 - 13) ** 2)
ok(l1 == 2 * sp.sqrt(17), "P01 upper slant height")
# central angle of a frustum development: theta = 2*pi*(R-r)/l
th = 2 * sp.pi * (15 - 13) / l1
l2 = 2 * sp.pi * (12 - 9) / th
ok(sp.simplify(l2 - 3 * sp.sqrt(17)) == 0, "P01 lower slant height")
ok(sp.simplify(l1 + l2 - 5 * sp.sqrt(17)) == 0, "P01 sum 5sqrt17")
# derive theta from the complete cone: big cone slant L, 2*pi*R = theta*L, L-l = small slant
L = sp.symbols('L', positive=True)
Lsol = sp.solve(sp.Eq(15 * (L - l1), 13 * L), L)[0]
ok(sp.simplify(2 * sp.pi * 15 / Lsol - th) == 0, "P01 theta formula")

# ---------------------------------------------------------------- P02
# triangle ABC, CD perpendicular AB, A=30deg, B=45deg; fold ACD along CD to A'
# put D origin, CD = 1 : DB = 1, DA = sqrt3. A'D perp CD, BD perp CD -> dihedral = angle A'DB
def faces_right(theta):
    D = V([0, 0, 0]); C = V([0, 0, -1]); B = V([1, 0, 0])
    Ap = V([sp.sqrt(3) * sp.cos(theta), sp.sqrt(3) * sp.sin(theta), 0])
    tri = {'A1DC': (Ap, D, C), 'BDC': (B, D, C), 'A1DB': (Ap, D, B), 'A1BC': (Ap, B, C)}
    res = {}
    for name, (P, Q, R) in tri.items():
        angs = []
        for X, Y, Z in [(P, Q, R), (Q, R, P), (R, P, Q)]:
            angs.append(sp.simplify(dot(Y - X, Z - X)))
        res[name] = any(a_ == 0 for a_ in angs)
    return res


th_ans = sp.acos(sp.sqrt(3) / 3)
ok(all(faces_right(th_ans).values()), "P02 arccos(sqrt3/3) gives a bie-nao")
for wrong in [sp.pi / 3, sp.pi / 2, sp.atan(2)]:
    ok(not all(faces_right(wrong).values()), "P02 other options are not bie-nao")
# uniqueness: angle in (0,pi); A'DB right at B requires cos = 1/sqrt3 ; A'BC right at B same
th = sp.symbols('th', real=True)
ok(sp.simplify(sp.cos(th_ans) - 1 / sp.sqrt(3)) == 0, "P02 cos value")
# A'D = sqrt3 > DB = 1 so the right angle of A'DB cannot be at A'; at D gives pi/2 which fails A'BC
fr = faces_right(sp.pi / 2)
ok(fr['A1DB'] and not fr['A1BC'], "P02 right angle at D fails face A'BC")

# ---------------------------------------------------------------- P03
# right prism ABC-A1B1C1, angle ACB = 90, AC = BC = a, CC1 = 2; D mid AB, E mid AC1
a = sp.symbols('a', positive=True)
C = V([0, 0, 0]); A = V([a, 0, 0]); B = V([0, a, 0])
C1 = V([0, 0, 2]); A1 = V([a, 0, 2]); B1 = V([0, a, 2])
Dm = (A + B) / 2; E = (A + C1) / 2
DE = E - Dm
ok(sp.simplify(DE - (C1 - B) / 2) == V([0, 0, 0]), "P03 DE = BC1/2 (parallel)")
# plane BCC1B1 is x = 0; DE has x-component 0 -> parallel (D not in plane)
ok(DE[0] == 0 and Dm[0] != 0, "P03(1) DE parallel to plane BCC1B1")
# plane ACC1A1 is y = 0, normal (0,1,0); sin(angle) = |DE_y|/|DE| = sqrt2/2
sin_ang = sp.simplify(abs(DE[1]) / norm(DE))
asol = sp.solve(sp.Eq(sin_ang, sp.sqrt(2) / 2), a)
ok(asol == [2], "P03(2) AC = BC = 2")
dist = Dm.subs(a, 2)[0]  # distance from D to plane x = 0
ok(dist == 1, "P03(2) distance 1")

# ---------------------------------------------------------------- P04
# 2025 national II T17: fold EFDA along EF, dihedral 60 deg (AD = 1)
E = V([0, 0, 0]); B = V([0, 2, 0]); C = V([-1, 1, 0]); F = V([-1, 0, 0])
A0 = V([0, -1, 0]); D0 = V([-1, -1, 0])
ok(norm(B - A0) == 3 and norm(C - D0) == 2 and norm(F - (C + D0) / 2) == 0, "P04 planar data AB=3AD, CD=2AD, F mid CD")
Ap = V([0, sp.Rational(1, 2), sp.sqrt(3) / 2]); Dp = Ap + (F - E)
ok(norm(Ap - E) == 1 and dot(Ap - E, F - E) == 0, "P04 A' after folding keeps AE=1, AE perp EF")
ang = sp.acos(dot(Ap - E, B - E) / (norm(Ap - E) * norm(B - E)))
ok(sp.simplify(ang - sp.pi / 3) == 0, "P04 dihedral 60")
# (1) A'B parallel to plane CD'F
nCDF = cross(Dp - F, C - F)
ok(sp.simplify(dot(Ap - B, nCDF)) == 0 and sp.simplify(dot(Ap - F, nCDF)) != 0, "P04(1) parallel, A' not in plane")
n1 = cross(C - B, Dp - B); n2 = cross(F - E, Ap - E)
c = sp.simplify(abs(dot(n1, n2)) / (norm(n1) * norm(n2)))
ok(sp.simplify(c - 1 / sp.sqrt(7)) == 0, "P04(2) cos = 1/sqrt7")
ok(sp.simplify(sp.sqrt(1 - c ** 2) - sp.sqrt(42) / 7) == 0, "P04(2) sin = sqrt42/7")
ok(sp.simplify(n1.cross(V([-sp.sqrt(3), sp.sqrt(3), 1]))) == V([0, 0, 0]), "P04(2) normal as written")

# ---------------------------------------------------------------- P05
# cube edge 4, D origin, A(4,0,0), C(0,4,0), D1(0,0,4)
D = V([0, 0, 0]); A = V([4, 0, 0]); B = V([4, 4, 0]); C = V([0, 4, 0])
A1 = V([4, 0, 4]); B1 = V([4, 4, 4]); C1 = V([0, 4, 4]); D1 = V([0, 0, 4])
E = (A1 + D1) / 2; F = (B1 + C1) / 2
G = C + sp.Rational(3, 4) * (C1 - C)
ok(norm(G - C) == 3 * norm(C1 - G), "P05 CG = 3 GC1")
GF = F - G
ok(dot(GF, F - E) == 0 and dot(GF, F - B) == 0, "P05(1) GF perp EF, BF")
ok(cross(F - E, F - B) != V([0, 0, 0]), "P05(1) EF, BF intersect (not parallel)")
n1 = GF
n2 = cross(B - E, G - E)
cosv = sp.simplify(abs(dot(n1, n2)) / (norm(n1) * norm(n2)))
ok(cosv == sp.Rational(4, 5), "P05(2) cos = 4/5")
vol = sp.Abs(dot(E - D, cross(B - D, F - D))) / 6
ok(vol == sp.Rational(32, 3), "P05(3) V = 32/3")
area = norm(cross(B - E, F - E)) / 2
h = sp.Abs(dot(D - F, n1)) / norm(n1)
ok(sp.simplify(area - 4 * sp.sqrt(5)) == 0 and sp.simplify(h - 8 / sp.sqrt(5)) == 0, "P05(3) area & height")
ok(sp.simplify(area * h / 3 - vol) == 0, "P05(3) equal-volume form")

# ---------------------------------------------------------------- P06
# ellipse x^2/2 + y^2 = 1, F1(-1,0), F2(1,0)
# (1) PF2 perp F1F2 -> |PF1| = 3sqrt2/2 (the paper's printed key sqrt2 is wrong)
P = (1, sp.sqrt(sp.Rational(1, 2)))
ok(sp.simplify(P[0] ** 2 / 2 + P[1] ** 2 - 1) == 0, "P06(1) P on ellipse")
PF1 = sp.sqrt((P[0] + 1) ** 2 + P[1] ** 2)
ok(sp.simplify(PF1 - 3 * sp.sqrt(2) / 2) == 0, "P06(1) |PF1| = 3sqrt2/2")
ok(sp.simplify(PF1 - sp.sqrt(2)) != 0, "P06(1) printed key sqrt2 rejected")
# (2) |ST| minimal exactly at S = A(sqrt2,0)  <=>  t >= sqrt2/2
xx = sp.symbols('x', real=True)


def minimiser_is_A(tv, n=4001):
    xs_ = [-math.sqrt(2) + 2 * math.sqrt(2) * i / (n - 1) for i in range(n)]
    vals = [(x_ - tv) ** 2 + 1 - x_ ** 2 / 2 for x_ in xs_]
    m = min(vals)
    # the minimum value is attained at x = sqrt2 (and the minimiser is that point)
    return abs(vals[-1] - m) < 1e-12


for tv in [math.sqrt(2) / 2, 0.8, 1, 2, 10]:
    ok(minimiser_is_A(tv), "P06(2) t >= sqrt2/2 works")
for tv in [math.sqrt(2) / 2 - 0.01, 0.5, 0, -1]:
    ok(not minimiser_is_A(tv), "P06(2) t < sqrt2/2 fails")
# (3) line x = m y + 1 ; R = lam M + mu N on ellipse -> lam*mu <= (m^2+2)/4
m, y = sp.symbols('m y', real=True)
qy = sp.expand((m * y + 1) ** 2 / 2 + y ** 2 - 1) * 2
ok(sp.simplify(qy - ((m ** 2 + 2) * y ** 2 + 2 * m * y - 1)) == 0, "P06(3) quadratic")
y1y2 = -1 / (m ** 2 + 2); s = -2 * m / (m ** 2 + 2)
x1x2 = m ** 2 * y1y2 + m * s + 1
K = sp.simplify(x1x2 / 2 + y1y2)
ok(sp.simplify(K + m ** 2 / (m ** 2 + 2)) == 0, "P06(3) x1x2/2 + y1y2")
ok(sp.simplify(1 + K - 2 / (m ** 2 + 2)) == 0, "P06(3) 1+K")
random.seed(7)
for mv in [0, 0.5, -1.3, 2, 3.7]:
    poly = [mv ** 2 + 2, 2 * mv, -1]
    disc = poly[1] ** 2 - 4 * poly[0] * poly[2]
    ys = [(-poly[1] + sg * math.sqrt(disc)) / (2 * poly[0]) for sg in (1, -1)]
    Mp = (mv * ys[0] + 1, ys[0]); Np = (mv * ys[1] + 1, ys[1])
    bound = (mv ** 2 + 2) / 4
    lam = math.sqrt(bound)
    R = (lam * Mp[0] + lam * Np[0], lam * Mp[1] + lam * Np[1])
    ok(abs(R[0] ** 2 / 2 + R[1] ** 2 - 1) < 1e-9, "P06(3) equality lam=mu attained on ellipse")
    best = -1e9
    for _ in range(20000):
        phi = random.uniform(0, 2 * math.pi)
        # solve lam^2+mu^2+2K lam mu = 1 along direction (cos, sin)
        c_, s_ = math.cos(phi), math.sin(phi)
        Kv = -mv ** 2 / (mv ** 2 + 2)
        r2 = 1 / (c_ * c_ + s_ * s_ + 2 * Kv * c_ * s_)
        best = max(best, r2 * c_ * s_)
    ok(best <= bound + 1e-9 and best > bound - 1e-3, "P06(3) max lam*mu = (m^2+2)/4")

print(f"Exercise 13: all {passed} checks passed")
