#!/usr/bin/env python3
"""Independent checks for Lesson 12, MMS2 (空间中的角、距离与条件反求).

Solids are rebuilt from the stated conditions; angles are measured by their
definitions (rays perpendicular to the edge, orthogonal projections),
distances by least-squares projection, and inverse answers by scanning the
whole admissible range of the parameter.

    python3 Lessons/Lesson11/checks/verify_mms2.py
"""
import math
import sys

import numpy as np

R2, R3, R5 = math.sqrt(2), math.sqrt(3), math.sqrt(5)
results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def close(a, b, tol=1e-7):
    return abs(a - b) < tol


def V(*a):
    return np.array(a, float)


def unit(v):
    return v / np.linalg.norm(v)


def dihedral(P, Q, X, Y):
    e = unit(Q - P)
    u = (X - P) - np.dot(X - P, e) * e
    v = (Y - P) - np.dot(Y - P, e) * e
    return math.acos(np.clip(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))


def project(X, A, B, C):
    M = np.column_stack([B - A, C - A])
    coef, *_ = np.linalg.lstsq(M, X - A, rcond=None)
    return A + M @ coef


def dist_plane(X, A, B, C):
    return np.linalg.norm(X - project(X, A, B, C))


def line_plane(P, Q, A, B, C):
    p, q = project(P, A, B, C), project(Q, A, B, C)
    return math.acos(np.clip(np.linalg.norm(q - p) / np.linalg.norm(Q - P), -1, 1))


def vol(A, B, C, D):
    return abs(np.linalg.det(np.column_stack([B - A, C - A, D - A]))) / 6


def bisect(f, lo, hi, n=200):
    flo = f(lo)
    for _ in range(n):
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def roots(f, lo, hi, n=4000):
    xs = np.linspace(lo, hi, n + 1)
    out = []
    for a, b in zip(xs, xs[1:]):
        fa, fb = f(a), f(b)
        if fa == 0:
            out.append(a)
        elif fa * fb < 0:
            out.append(bisect(f, a, b))
    return out


def cube(a):
    return {'A': V(a, 0, 0), 'B': V(a, a, 0), 'C': V(0, a, 0), 'D': V(0, 0, 0),
            'A1': V(a, 0, a), 'B1': V(a, a, a), 'C1': V(0, a, a), 'D1': V(0, 0, a)}


# ------------------------------------------------------------------ E01
Q = cube(1)
n = 1201
xs = np.linspace(0, 1, n)
pts = []
for x in xs:                                   # points of the base whose line D1P makes 30deg with CC1
    for y in xs:
        P = V(x, y, 0)
        if x == 0 and y == 0:
            continue
        ang = math.acos(abs(np.dot(unit(P - Q['D1']), unit(Q['C1'] - Q['C']))))
        if abs(math.degrees(ang) - 30) < 0.05:
            pts.append((x, y))
pts = np.array(pts)
r = np.mean(np.hypot(pts[:, 0], pts[:, 1]))
check('E01 locus of P is the circle |DP| = sqrt3/3 inside the base', close(r, 1 / R3, 2e-3), f'r={r:.5f}')
arc = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 2001)]
poly = [(0, 0)] + arc
area = 0.5 * abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1])))
check('E01 swept area pi/12', close(area, math.pi / 12, 2e-3), f'{area:.5f}')

# ------------------------------------------------------------------ E02
Q = cube(2)
E, F = (Q['A'] + Q['B']) / 2, (Q['B'] + Q['C'] + Q['B1'] + Q['C1']) / 4
th = line_plane(E, F, Q['B'], Q['C'], Q['B1'])
check('E02 tan(EF, face BB1C1C) = sqrt2/2', close(math.tan(th), R2 / 2))

# ------------------------------------------------------------------ E03
for a in (1.0, 2.7):                                    # PA = AB = a; the angle must not depend on a
    A, B, C, D, P = V(0, 0, 0), V(a, 0, 0), V(a, a, 0), V(0, a, 0), V(0, 0, a)
    ok1 = close(np.dot(D - B, C - A), 0) and close(np.dot(D - B, P - A), 0)
    th = line_plane(P, C, P, B, D)
    O = (A + C) / 2
    H = project(C, P, B, D)
    on_PO = np.linalg.norm(np.cross(H - P, O - P)) < 1e-9 and np.dot(H - P, O - P) > np.dot(O - P, O - P)
    check(f'E03 (a={a}) BD perp plane PAC; angle(PC, plane PBD) = arcsin(1/3); foot beyond O on ray PO',
          ok1 and close(math.sin(th), 1 / 3) and on_PO)
# ------------------------------------------------------------------ E04
# B(0,0,0), D(0,5,0), C from BD=CD=5... build from AB=5, cos BDC = 9/25, AD = 6, BA=BD=CA=CD.
Bv = V(0, 0, 0); Dv = V(0, 5, 0)
ang = math.acos(9 / 25)
Cv = Dv + 5 * V(math.sin(ang), -math.cos(ang), 0)        # DC = 5 at angle BDC
# A: AB = 5, AD = 6, AC = 5 (BA = CA = 5)
def resA(x):
    X = V(*x)
    return np.array([np.linalg.norm(X - Bv) - 5, np.linalg.norm(X - Dv) - 6, np.linalg.norm(X - Cv) - 5])
x = np.array([1.0, 1.5, 3.0])
for _ in range(100):
    Fv = resA(x)
    J = np.array([(resA(x + dx) - Fv) / 1e-7 for dx in np.eye(3) * 1e-7]).T
    x = x - np.linalg.solve(J, Fv)
Av = V(*x); Ev = (Av + Dv) / 2
check('E04 tetrahedron data', np.linalg.norm(resA(x)) < 1e-10 and close(np.linalg.norm(Cv - Bv), 4 * R2))
check('E04 (1) AD perp plane BEC', close(np.dot(Dv - Av, Bv - Ev), 0) and close(np.dot(Dv - Av, Cv - Ev), 0))
check('E04 (2) sin of dihedral D-BC-E = 3sqrt17/17', close(math.sin(dihedral(Bv, Cv, Dv, Ev)), 3 * math.sqrt(17) / 17))

# ------------------------------------------------------------------ E05
A = V(0, 0, 0); Dv = V(0, 2, 0)
Bv = A + 2 * V(math.sin(math.radians(120)), math.cos(math.radians(120)), 0)   # angle BAD = 120deg, AB = 2
# isosceles trapezoid: C = B + t*(AD direction), CD = AB = 2, t > AD
t = bisect(lambda tt: np.linalg.norm(Bv + V(0, tt, 0) - Dv) - 2, 2.0001, 10)
Cv = Bv + V(0, t, 0); P = V(0, 0, 2)
check('E05 trapezoid: BC = 4, angle BAD = 120deg', close(t, 4) and close(math.degrees(math.acos(np.dot(unit(Bv - A), unit(Dv - A)))), 120))
check('E05 (1) PC perp AB', close(np.dot(Cv - P, Bv - A), 0))
check('E05 (2) tan of dihedral C-BP-A = sqrt6', close(math.tan(dihedral(Bv, P, Cv, A)), math.sqrt(6)))

# ------------------------------------------------------------------ E06
Dv, A, Bv, Cv, P = V(0, 0, 0), V(2, 0, 0), V(2, 4, 0), V(0, 4, 0), V(0, 0, 2)
Ev = Bv + 0.25 * (A - Bv)
check('E06 (1) CE perp BD and CE perp PD', close(np.dot(Ev - Cv, Dv - Bv), 0) and close(np.dot(Ev - Cv, P - Dv), 0))
c1 = math.cos(dihedral(Cv, Ev, P, A)); c2 = math.cos(dihedral(Cv, Ev, P, Bv))
check('E06 (2) cos P-CE-A = 4sqrt21/21, cos P-CE-B = -4sqrt21/21',
      close(c1, 4 * math.sqrt(21) / 21) and close(c2, -4 * math.sqrt(21) / 21))

# ------------------------------------------------------------------ E07
A, B, C, D, P = V(1, -1, 0), V(1, 1, 0), V(-1, 1, 0), V(-1, -1, 0), V(0, 0, 3)
d1, d2 = dist_plane(A, P, B, C), dist_plane(A, P, C, D)
check('E07 distance from A to faces PBC and PCD = 3sqrt10/5', close(d1, 3 * math.sqrt(10) / 5) and close(d2, d1))

# ------------------------------------------------------------------ E08
A, C, B = V(0, 0, 0), V(0, 1, 0), V(R3 / 2, 0.5, 0)
A1, B1, C1 = A + V(0, 0, 1), B + V(0, 0, 1), C + V(0, 0, 1)
def vols(lam):
    P = B + lam * (C - B) + (B1 - B)
    vA = vol(P, A1, A, B) + vol(P, A1, B, B1)         # pyramid P-A1ABB1 split along A1B
    vB = vol(P, A1, A, C) + vol(P, A1, C, C1)         # pyramid P-A1ACC1 split along A1C
    return vA, vB, vol(P, A1, B, C1), vol(P, A1, B, C)
grid = np.array([vols(l_) for l_ in np.linspace(0.01, 0.99, 99)])
spread = grid.max(axis=0) - grid.min(axis=0)
check('E08 only V(P-A1BC) is constant (answer D)', spread[3] < 1e-12 and all(spread[:3] > 1e-3), str(np.round(spread, 6)))

# ------------------------------------------------------------------ E12
A, B, C, D = V(0, 0, 0), V(1, 0, 0), V(1, 1, 0), V(0, 1, 0)
hs = roots(lambda h: dihedral(B, C, V(0, 0, h), A) - math.pi / 4, 1e-4, 10)
check('E12 dihedral P-BC-A = 45deg forces PA = 1', len(hs) == 1 and close(hs[0], 1, 1e-7), str(hs))
P = V(0, 0, hs[0])
check('E12 (1) distance A to plane PBD = sqrt3/3', close(dist_plane(A, P, B, D), R3 / 3))
check('E12 (2) angle(AC, plane PCD) = 30deg', close(math.degrees(line_plane(A, C, P, C, D)), 30))

# ------------------------------------------------------------------ E09
A, B, C, D = V(0, 0, 0), V(2, 0, 0), V(2, 2, 0), V(0, 2, 0)
def resP(x):
    X = V(*x)
    return np.array([np.dot(C - B, X - B), np.dot(C - D, X - D), np.linalg.norm(X - A) - 2])
x = np.array([0.3, -0.2, 1.5])
for _ in range(100):
    Fv = resP(x)
    J = np.array([(resP(x + dx) - Fv) / 1e-7 for dx in np.eye(3) * 1e-7]).T
    x = x - np.linalg.solve(J, Fv)
P = V(*x)
check('E09 (1) CB perp BP, CD perp DP, PA = 2 force PA perp base', np.allclose(P, [0, 0, 2]) or np.allclose(P, [0, 0, -2]), str(np.round(P, 10)))
P = V(0, 0, 2); E, F = (P + B) / 2, (P + D) / 2
Hf = project(P, A, E, F)
check('E09 (2) distance P to plane AEF = 2sqrt3/3; foot outside triangle',
      close(np.linalg.norm(P - Hf), 2 * R3 / 3) and np.allclose(Hf, [2 / 3, 2 / 3, 4 / 3]))

# ------------------------------------------------------------------ E10
A, B, D, C, P = V(0, 0, 0), V(2, 0, 0), V(0, 4, 0), V(2, 4, 0), V(0, 0, 2)
ts = roots(lambda t: math.sin(line_plane(P, B, P, D, V(2, t, 0))) - R3 / 6, 1e-6, 4)
check('E10 unique BE in [0,4] with sin = sqrt3/6: BE = 2', len(ts) == 1 and close(ts[0], 2, 1e-7), str(ts))

# ------------------------------------------------------------------ E11
A, D, B, C, P = V(0, 0, 0), V(3, 0, 0), V(0, 2, 0), V(3, 2, 0), V(0, 0, 2)
E, F = (P + B) / 2, (C + D) / 2
check('E11 (1) EF parallel to plane PAD', close(np.dot(F - E, np.cross(D - A, P - A)), 0))
ts = roots(lambda t: line_plane(P, V(t, 2, 0), P, A, D) - math.pi / 6, 0, 3)
check('E11 (2) unique G on BC with angle 30deg, BG = 2sqrt2', len(ts) == 1 and close(ts[0], 2 * R2, 1e-7), str(ts))

# ------------------------------------------------------------------ E13
A, B, C, D = V(0, 0, 0), V(2, 0, 0), V(2, 2, 0), V(0, 4, 0)
check('E13 (1) CD perp plane PAC (CD perp AC and PA)', close(np.dot(D - C, C - A), 0) and close(np.dot(D - C, V(0, 0, 1)), 0))
ang = lambda h: math.acos(abs(np.dot(unit(V(0, 0, h) - B), unit(D - C))))
hs = roots(lambda h: ang(h) - math.pi / 3, 1e-6, 50)
check('E13 (2) angle(PB, CD) = pi/3 forces PA = 2', len(hs) == 1 and close(hs[0], 2, 1e-7), str(hs))
P = V(0, 0, hs[0])
check('E13 (2) distance B to plane PCD = sqrt6/3', close(dist_plane(B, P, C, D), math.sqrt(6) / 3))
# ------------------------------------------------------------------ E14
# AD perp plane ABC (from the perpendicular planes), AB perp BC; scale AC = 1, A origin, C=(0,1,0),
# B on the circle with diameter AC: B = (sin(p)cos(p), sin(p)^2, 0) for p in (0, pi); D=(0,0,d).
def angles(p, d):
    Bp = V(math.sin(p) * math.cos(p), math.sin(p) ** 2, 0)
    A_, C_, D_ = V(0, 0, 0), V(0, 1, 0), V(0, 0, d)
    return line_plane(C_, D_, A_, Bp, C_), line_plane(C_, D_, A_, Bp, D_), Bp
ds = roots(lambda d: angles(1.0, d)[0] - math.pi / 4, 1e-4, 10)
d0 = ds[0]
ps = roots(lambda p: angles(p, d0)[1] - math.pi / 6, 1e-4, math.pi - 1e-4)
ok = len(ds) == 1 and close(d0, 1)
dih = []
for p in ps:
    Bp = angles(p, d0)[2]
    dih.append(math.degrees(dihedral(V(0, 0, 0), V(0, 0, d0), Bp, V(0, 1, 0))))
check('E14 shape forced: AD = AC, dihedral B-AD-C = 45deg', ok and len(ps) >= 1 and all(close(x, 45, 1e-6) for x in dih), str(np.round(dih, 8)))

# ------------------------------------------------------------------ E15
ok = True
for ED in (1.0, 2.0, 3.7):
    E, B, D = V(0, 0, 0), V(1, 0, 0), V(0, ED, 0)
    C = B + V(0, ED / 2, 0)
    P = V(0, math.cos(2 * math.pi / 3), math.sin(2 * math.pi / 3))   # PE = 1, PE perp BE, angle PED = 120deg
    ok = ok and close(dihedral(B, E, P, C), 2 * math.pi / 3)
    F = (P + D) / 2
    ok = ok and close(math.sin(line_plane(F, C, B, C, D)), math.sqrt(15) / 10)
    ok = ok and close(np.dot(C - F, np.cross(B - E, P - E)), 0)                 # (1) FC parallel plane PBE
check('E15 sin(FC, plane BCDE) = sqrt15/10 for every ED; FC parallel plane PBE', ok)

# ------------------------------------------------------------------ second methods and solution figures (2026-11-05 restructuring)
# E03 equal-volume method: d(A, PBD) = sqrt3/3 = d(C, PBD), sin = d/PC = 1/3 (PA = AB = 1).
A, B, C, D, P = V(0, 0, 0), V(1, 0, 0), V(1, 1, 0), V(0, 1, 0), V(0, 0, 1)
d3 = 3 * (1 / 6) / (R3 / 2)
check('E03 equal-volume method: d = sqrt3/3, sin = 1/3', close(d3, R3 / 3) and close(dist_plane(C, P, B, D), d3)
      and close(d3 / np.linalg.norm(C - P), 1 / 3))
# E03 figure: H(2sqrt2/3,-1/3) is the foot of C(sqrt2,0) on line PO, P(0,1), O(sqrt2/2,0); CH = sqrt3/3.
Pq, Oq, Cq, Hq = np.array([0, 1.]), np.array([R2 / 2, 0]), np.array([R2, 0]), np.array([2 * R2 / 3, -1 / 3])
check('E03 figure: H on line PO beyond O, CH perp PO, CH = sqrt3/3',
      close((Hq - Pq)[0] * (Oq - Pq)[1] - (Hq - Pq)[1] * (Oq - Pq)[0], 0) and close((Cq - Hq) @ (Oq - Pq), 0)
      and close(np.linalg.norm(Cq - Hq), R3 / 3) and Hq[1] < 0)
# E05 vector method: A origin, AB, AC, AP axes; n2 = (sqrt3,1,sqrt3) normal to PBC; cos = 1/sqrt7, tan = sqrt6.
A5, B5, C5, P5 = V(0, 0, 0), V(2, 0, 0), V(0, 2 * R3, 0), V(0, 0, 2)
n2 = V(R3, 1, R3); n1 = V(0, 1, 0)
c5 = (n1 @ n2) / np.linalg.norm(n2)
check('E05 vector method: n2 normal to PBC, n2 outward, n1 inward, cos = 1/sqrt7 (tan sqrt6)',
      close(n2 @ (P5 - B5), 0) and close(n2 @ (C5 - B5), 0) and n2 @ (A5 - B5) < 0 and n1 @ (C5 - B5) > 0
      and close(c5, 1 / math.sqrt(7)) and close(math.tan(math.acos(c5)), math.sqrt(6))
      and close(math.cos(dihedral(B5, P5, C5, A5)), c5))
# E07 equal-volume method: V(P-ABC) = 2, S(PBC) = sqrt10, d = 3V/S = 3sqrt10/5.
check('E07 equal-volume method: 3*2/sqrt10 = 3sqrt10/5', close(6 / math.sqrt(10), 3 * math.sqrt(10) / 5))
# E13 vector method: P(0,0,2), n = (1,1,2) normal to PCD, d(B) = sqrt6/3; cos(PB,CD) = 1/2 at h = 2.
A13, B13, C13, D13, P13 = V(0, 0, 0), V(2, 0, 0), V(2, 2, 0), V(0, 4, 0), V(0, 0, 2)
n13 = V(1, 1, 2)
check('E13 vector method: cos(PB,CD) = 1/2 at h = 2, n normal to PCD, d = sqrt6/3',
      close(abs((B13 - P13) @ (D13 - C13)) / np.linalg.norm(B13 - P13) / np.linalg.norm(D13 - C13), 0.5)
      and close(n13 @ (C13 - P13), 0) and close(n13 @ (D13 - C13), 0) and close(abs((B13 - P13) @ n13) / np.linalg.norm(n13), math.sqrt(6) / 3))
# E15 vector method: FC = (1, 1/4, -sqrt3/4) for every ED = 2c.
ok = True
for c in (0.5, 1.0, 1.85):
    P15, D15, C15 = V(0, -0.5, R3 / 2), V(0, 2 * c, 0), V(1, c, 0)
    ok = ok and np.allclose(C15 - (P15 + D15) / 2, V(1, 0.25, -R3 / 4))
check('E15 vector method: FC = (1,1/4,-sqrt3/4) independent of ED', ok)

fails = [n for n, ok in results if not ok]
print(f'\n{len(results)} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
