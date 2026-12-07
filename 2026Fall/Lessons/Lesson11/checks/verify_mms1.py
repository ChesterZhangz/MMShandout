#!/usr/bin/env python3
"""Independent checks for Lesson 12, MMS1 (空间中的角、距离与条件反求).

Every solid is rebuilt from the conditions of the problem (not from the
answer); angles are measured by their definitions (dihedral angles from the
two rays perpendicular to the edge, line-plane angles from the orthogonal
projection), distances by least-squares projection, and every inverse or
existence answer by scanning the whole parameter range.

    python3 Lessons/Lesson11/checks/verify_mms1.py
"""
import math
import sys

import numpy as np

R2, R3, R5, R6 = math.sqrt(2), math.sqrt(3), math.sqrt(5), math.sqrt(6)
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
    """Plane angle of the dihedral X-PQ-Y by its definition (radians)."""
    e = unit(Q - P)
    u = (X - P) - np.dot(X - P, e) * e
    v = (Y - P) - np.dot(Y - P, e) * e
    return math.acos(np.clip(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))


def project(X, A, B, C):
    """Orthogonal projection of X onto plane ABC by least squares."""
    M = np.column_stack([B - A, C - A])
    coef, *_ = np.linalg.lstsq(M, X - A, rcond=None)
    return A + M @ coef


def dist_plane(X, A, B, C):
    return np.linalg.norm(X - project(X, A, B, C))


def line_plane(P, Q, A, B, C):
    """Angle between line PQ and plane ABC from the projection of PQ."""
    p, q = project(P, A, B, C), project(Q, A, B, C)
    d = np.linalg.norm(Q - P)
    return math.acos(np.clip(np.linalg.norm(q - p) / d, -1, 1))


def vol(A, B, C, D):
    return abs(np.linalg.det(np.column_stack([B - A, C - A, D - A]))) / 6


def rot(X, P, Q, ang):
    """Rotate X about the line PQ by the angle ang (Rodrigues)."""
    k = unit(Q - P); v = X - P
    return P + v * math.cos(ang) + np.cross(k, v) * math.sin(ang) + k * np.dot(k, v) * (1 - math.cos(ang))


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


# ------------------------------------------------------------------ E01
def line_plane_angle_for(theta):
    # beta: half-plane x>=0 of z=0, edge l = y-axis, alpha direction (cos th, 0, sin th)
    w = V(math.cos(theta), 0, math.sin(theta))
    m = math.cos(math.pi / 4) * V(0, 1, 0) + math.sin(math.pi / 4) * w
    return math.asin(abs(m[2]) / np.linalg.norm(m))


sols = roots(lambda t: line_plane_angle_for(t) - math.pi / 6, 1e-6, math.pi - 1e-6)
check('E01 theta in (0,pi) with line-plane angle pi/6: {pi/4, 3pi/4}',
      len(sols) == 2 and close(sols[0], math.pi / 4, 1e-7) and close(sols[1], 3 * math.pi / 4, 1e-7),
      str([round(math.degrees(s), 6) for s in sols]))

# ------------------------------------------------------------------ E02
# A on the circle of radius 2 centred at M (BC = 4), sphere radius 2sqrt2.
M = V(0, 0, 0); B = V(-2, 0, 0); C = V(2, 0, 0); A = V(0, 2, 0)
check('E02 AB=AC=2sqrt2, angle A = 90deg', close(np.linalg.norm(A - B), 2 * R2) and close(np.dot(B - A, C - A), 0))
for O in (V(0, 0, 2), V(0, 0, -2)):           # both possible centres
    ok = all(close(np.linalg.norm(O - X), 2 * R2) for X in (A, B, C))
    check('E02 centre equidistant, V(O-ABC)=8/3', ok and close(vol(O, A, B, C), 8 / 3), f'O={O}')
O = V(0, 0, 2); Rs = 2 * R2
total = 0.0
ex = V(1, 0, 0)
for sgn in (1, -1):                             # the two half-planes making 45deg with half-plane BC-A
    u = V(0, math.cos(math.pi / 4), sgn * math.sin(math.pi / 4))
    n = np.cross(ex, u)
    d0 = np.dot(O - M, n)
    c0 = O - d0 * n
    r = math.sqrt(Rs ** 2 - d0 ** 2)
    e1, e2 = ex, np.cross(n, ex)
    ts = np.linspace(0, 2 * math.pi, 200001)[:-1]
    pts = c0[None, :] + r * (np.cos(ts)[:, None] * e1 + np.sin(ts)[:, None] * e2)
    inside = (pts - M) @ u > 1e-12              # strictly inside the half-plane
    frac = inside.mean()
    total += frac * 2 * math.pi * r
    P = pts[np.argmax(inside & (np.abs(np.cos(ts)) < 0.3))]
    check(f'E02 sample P on sphere, dihedral P-BC-A = 45deg (half-plane {sgn:+d})',
          close(np.linalg.norm(P - O), Rs) and close(math.degrees(dihedral(B, C, P, A)), 45, 1e-6))
check('E02 locus length 2sqrt6 pi', close(total, 2 * R6 * math.pi, 1e-3), f'{total:.5f} vs {2 * R6 * math.pi:.5f}')

# ------------------------------------------------------------------ E03
# l1 = x-axis, A(-2,0,0), B(2,0,0); l2 perpendicular to l1, so C and D lie in a plane x = h.
best = (9, None)
for h in np.linspace(-1.999, 1.999, 40001):
    rD2 = 4 - h * h                              # DA perp DB  <=>  |D| = 2
    f = lambda rc: math.hypot(h + 2, rc) - math.hypot(h - 2, rc) - 2
    if f(0) <= 0 or f(50) >= 0:
        continue
    rC = bisect(f, 0, 50, 80)
    if rC < 1e-9:
        continue
    c = (rC * rC + rD2 - 1) / (2 * rC * math.sqrt(rD2))
    if -1 <= c <= 1 and c < best[0]:
        best = (c, (h, rC, math.sqrt(rD2)))
check('E03 min cos of dihedral = 4sqrt3/9', close(best[0], 4 * R3 / 9, 1e-6), f'{best[0]:.8f}')
h, rC, rD = best[1]
th = math.acos(best[0])
D = V(h, 0, rD); Cp = V(h, rC * math.sin(th), rC * math.cos(th)); A, B = V(-2, 0, 0), V(2, 0, 0)
ok = (close(np.dot(D - A, D - B), 0, 1e-6) and close(np.linalg.norm(Cp - A) - np.linalg.norm(Cp - B), 2, 1e-6)
      and close(np.linalg.norm(Cp - D), 1, 1e-6) and close(np.dot(Cp - D, B - A), 0, 1e-9)
      and close(math.cos(dihedral(A, B, D, Cp)), 4 * R3 / 9, 1e-6))
check('E03 extremal configuration satisfies all conditions', ok, f'AH={h + 2:.6f} (2+2sqrt10/5={2 + 2 * math.sqrt(10) / 5:.6f})')

# ------------------------------------------------------------------ E04
# Right prism, B origin, A=(0,a,0), C=(p,q,0), AA1=AB=a; solve V=2, S(A1BC)=sqrt2, plane A1BC perp plane ABB1A1.
from itertools import product


def e04_res(x):
    a, p, q = x
    Bv, Av, Cv = V(0, 0, 0), V(0, a, 0), V(p, q, 0)
    A1 = Av + V(0, 0, a)
    vol_ = 0.5 * abs(np.cross(Av - Bv, Cv - Bv)[2]) * a
    area = 0.5 * np.linalg.norm(np.cross(A1 - Bv, Cv - Bv))
    n1 = np.cross(A1 - Bv, Cv - Bv); n2 = V(1, 0, 0)        # plane ABB1A1 is x=0
    return np.array([vol_ - 2, area - R2, np.dot(n1, n2) / (np.linalg.norm(n1) + 1e-12)])


found = []
for a0, p0, q0 in product([1.0, 2.5], [0.5, 1.5, -1.0], [-0.8, 0.3, 1.0]):
    x = np.array([a0, p0, q0])
    for _ in range(80):                                     # Newton with numeric Jacobian
        F = e04_res(x)
        J = np.array([(e04_res(x + dx) - F) / 1e-7 for dx in np.eye(3) * 1e-7]).T
        try:
            x = x - np.linalg.solve(J, F)
        except np.linalg.LinAlgError:
            break
    if np.linalg.norm(e04_res(x)) < 1e-10 and x[0] > 0:
        found.append(np.round(x, 8))
ok = len(found) > 0 and all(close(f_[0], 2, 1e-6) and close(abs(f_[1]), 1, 1e-6) and close(f_[2], 0, 1e-6) for f_ in found)
check('E04 conditions force AB=AA1=2, BC=1, BC perp AB', ok, str({tuple(f_) for f_ in found}))
Bv, Av, Cv = V(0, 0, 0), V(0, 2, 0), V(1, 0, 0); A1 = V(0, 2, 2)
check('E04 (1) distance A to plane A1BC = sqrt2', close(dist_plane(Av, A1, Bv, Cv), R2))
Dv = (A1 + Cv) / 2
check('E04 (2) cos of dihedral A-BD-C = -sqrt10/10', close(math.cos(dihedral(Bv, Dv, Av, Cv)), -math.sqrt(10) / 10))

# ------------------------------------------------------------------ E05
Bv, Dv, Ov, Cv = V(-1, 0, 0), V(1, 0, 0), V(0, 0, 0), V(0.5, R3 / 2, 0)
check('E05 OCD equilateral side 1', all(close(np.linalg.norm(X - Y), 1) for X, Y in [(Ov, Cv), (Cv, Dv), (Ov, Dv)]))
f = lambda hh: dihedral(Bv, Cv, (V(0, 0, hh) + Dv) / 2, Dv) - math.pi / 3
hs = roots(f, 1e-4, 20)
check('E05 unique height with dihedral 60deg is 3sqrt3/2', len(hs) == 1 and close(hs[0], 3 * R3 / 2, 1e-7), str(hs))
Av = V(0, 0, hs[0])
check('E05 OA perp CD; volume 3/4', close(np.dot(Av - Ov, Dv - Cv), 0) and close(vol(Av, Bv, Cv, Dv), 0.75, 1e-7))

# ------------------------------------------------------------------ E06
A2, B2, C2, D2 = V(2, 2, 1), V(0, 2, 2), V(0, 0, 3), V(2, 0, 2)
check('E06 (1) B2C2 parallel A2D2', np.allclose(C2 - B2, D2 - A2) and np.linalg.norm(np.cross(B2 - A2, D2 - A2)) > 0)
g = lambda lam: dihedral(A2, C2, V(0, 2, lam), D2)
lams = roots(lambda lam: g(lam) - 3 * math.pi / 4, 0, 4)
check('E06 (2) dihedral 3pi/4 at lambda = 2 +- sqrt3, B2P = sqrt3',
      len(lams) == 2 and all(close(abs(l_ - 2), R3, 1e-7) for l_ in lams), str(lams))
grid = [g(l_) for l_ in np.linspace(0, 4, 40001) if abs(l_ - 2) > 1e-9]
check('E06 (3) dihedral always > 130deg, so pi/4 is impossible',
      min(grid) > math.radians(130) and close(min(grid), math.pi - math.acos(math.sqrt(21) / 7), 1e-6),
      f'min={math.degrees(min(grid)):.4f}deg')

# ------------------------------------------------------------------ E07
# Square base side 1, PD = 2; l = plane PAD ∩ plane PBC found as the intersection of the two planes.
D7, A7, B7, C7, P7 = V(0, 0, 0), V(1, 0, 0), V(1, 1, 0), V(0, 1, 0), V(0, 0, 2)
nPAD = np.cross(A7 - P7, D7 - P7); nPBC = np.cross(B7 - P7, C7 - P7)
ldir = unit(np.cross(nPAD, nPBC))
check('E07 (1) l is parallel to AD and perpendicular to plane PDC',
      close(abs(np.dot(ldir, unit(A7 - D7))), 1) and close(np.dot(ldir, C7 - D7), 0) and close(np.dot(ldir, P7 - D7), 0))
def s7(t):
    Q = P7 + t * ldir
    return math.sin(line_plane(P7, B7, Q, C7, D7))
ts = np.linspace(-60, 60, 240001)
vals = np.array([s7(t) for t in ts])
k = int(np.argmax(vals))
check('E07 (2) max sin(PB, plane QCD) = sqrt30/6 at PQ = 4 (unique maximiser)',
      close(vals[k], math.sqrt(30) / 6, 1e-7) and close(abs(ts[k]), 4, 1e-3)
      and sum(1 for t in (4, -4) if close(s7(t), math.sqrt(30) / 6, 1e-9)) == 1,
      f'max={vals[k]:.9f} at |PQ|={abs(ts[k]):.4f}')
check('E07 (2) sin < sqrt30/6 elsewhere and -> sqrt(2/3) at infinity', all(v <= math.sqrt(30) / 6 + 1e-12 for v in vals) and close(s7(1e6), math.sqrt(2 / 3), 1e-5))

# ------------------------------------------------------------------ E11
# Fold triangle ACD about CD; compare angle A'DB and A'CB with the plane angle alpha.
rng = np.random.default_rng(12)
okB, cntA, cntC, cntD = True, 0, 0, 0
for _ in range(20000):
    psi1, psi2 = rng.uniform(0.05, 3.0, 2)
    if psi1 + psi2 >= math.pi - 0.02:
        continue
    al = rng.uniform(0.01, math.pi - 0.01)
    Cq = V(0, 0, 0); e = V(1, 0, 0)                       # C at origin, ray CD along x
    CA = rng.uniform(0.5, 3); CB = rng.uniform(0.5, 3)
    A0 = CA * V(math.cos(psi1), -math.sin(psi1), 0)          # A and B on opposite sides of line CD
    B0 = CB * V(math.cos(psi2), math.sin(psi2), 0)
    t = A0[1] / (A0[1] - B0[1]); Dq = A0 + t * (B0 - A0)      # D = AB ∩ line CD
    if Dq[0] <= 0:
        continue
    # rotate A about line CD (x-axis) so that the dihedral A'-CD-B equals al
    Ap = CA * V(math.cos(psi1), math.sin(psi1) * math.cos(al), math.sin(psi1) * math.sin(al))
    ang = lambda P, Q, R: math.acos(np.clip(np.dot(P - Q, R - Q) / np.linalg.norm(P - Q) / np.linalg.norm(R - Q), -1, 1))
    assert close(np.linalg.norm(Ap - Dq), np.linalg.norm(A0 - Dq), 1e-9)
    assert close(dihedral(Cq, Dq, Ap, B0), al, 1e-9)
    aDB, aCB = ang(Ap, Dq, B0), ang(Ap, Cq, B0)
    okB = okB and aDB >= al - 1e-9
    cntA += aDB > al + 1e-6
    cntC += aCB > al + 1e-6
    cntD += aCB < al - 1e-6
check('E11 angle A\'DB >= alpha always (B true); A, C, D each fail somewhere', okB and cntA > 0 and cntC > 0 and cntD > 0, f'{cntA},{cntC},{cntD}')
for p1, p2, al, want in [(math.pi / 4, math.pi / 4, math.pi / 2, math.pi / 3), (2 * math.pi / 3, math.pi / 6, math.pi / 3, None)]:
    c = math.cos(p1) * math.cos(p2) + math.sin(p1) * math.sin(p2) * math.cos(al)
    if want is not None:
        check('E11 counterexample to D: A\'CB = pi/3 < alpha = pi/2', close(math.acos(c), want))
    else:
        check('E11 counterexample to C: cos A\'CB = -sqrt3/8 < 0', close(c, -R3 / 8) and math.acos(c) > al)

# ------------------------------------------------------------------ E12
A4 = V(-2 * R3, 0, 0); Dq = V(3 * R3, 0, 0)
Bq = A4 + 8 * V(math.cos(math.pi / 6), math.sin(math.pi / 6), 0)
Cq = Dq + V(0, 3, 0)
Eq = A4 + 0.4 * (Dq - A4); Fq = A4 + 0.5 * (Bq - A4)
check('E12 plane data: CD=3, AD=5sqrt3, angle ADC=90, angle BAD=30',
      close(np.linalg.norm(Cq - Dq), 3) and close(np.dot(Cq - Dq, A4 - Dq), 0) and close(math.degrees(math.acos(np.dot(unit(Bq - A4), unit(Dq - A4)))), 30))
Pq_of = lambda psi: rot(A4, Eq, Fq, psi)
sel = roots(lambda psi: np.linalg.norm(Pq_of(psi) - Cq) - 6, 1e-6, math.pi - 1e-6)
check('E12 one fold position with PC = 6 (up to reflection in the base)', len(sel) == 1, str(sel))
Pq = Pq_of(sel[0])
check('E12 (1) EF perp PD', close(np.dot(Fq - Eq, Dq - Pq), 0))
n1 = np.cross(Cq - Pq, Dq - Pq); n2 = np.cross(Bq - Pq, Fq - Pq)
cosv = abs(np.dot(n1, n2)) / np.linalg.norm(n1) / np.linalg.norm(n2)
check('E12 (2) sine of dihedral between PCD and PBF = sqrt78/9', close(math.sqrt(1 - cosv ** 2), math.sqrt(78) / 9))

# ------------------------------------------------------------------ E09
# A, C on x-axis (AC=2), D with AD=CD, AD perp CD; B solved from AB=BD=sqrt3 and angle ADB = angle BDC.
A5, C5, D5 = V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1)
check('E09 AD perp CD, AD = CD', close(np.dot(A5 - D5, C5 - D5), 0) and close(np.linalg.norm(A5 - D5), np.linalg.norm(C5 - D5)))


def e10_res(x):
    Bx = V(*x)
    ang = lambda P, Q, R: math.acos(np.dot(unit(P - Q), unit(R - Q)))
    return np.array([np.linalg.norm(Bx - A5) - R3, np.linalg.norm(Bx - D5) - R3, ang(A5, D5, Bx) - ang(Bx, D5, C5)])


Bs = []
for x0 in ([0.2, 1.0, -0.3], [-0.3, 1.2, 0.2], [0.1, -1.0, 0.0]):
    x = np.array(x0)
    for _ in range(100):
        F = e10_res(x)
        J = np.array([(e10_res(x + dx) - F) / 1e-7 for dx in np.eye(3) * 1e-7]).T
        x = x - np.linalg.lstsq(J, F, rcond=None)[0]
    if np.linalg.norm(e10_res(x)) < 1e-9:
        Bs.append(x)
ok = True
for Bx in Bs:
    Bx = V(*Bx)
    ss = np.linspace(0, 1, 200001)
    areas = [np.linalg.norm(np.cross(A5 - (Bx + s * (D5 - Bx)), C5 - (Bx + s * (D5 - Bx)))) / 2 for s in ss[::100]]
    s0 = ss[::100][int(np.argmin(areas))]
    s0 = bisect(lambda s: np.dot((Bx + s * (D5 - Bx)), D5 - Bx), max(0, s0 - 0.01), min(1, s0 + 0.01))
    F5 = Bx + s0 * (D5 - Bx)
    ok = ok and close(math.sin(line_plane(C5, F5, A5, Bx, D5)), 2 * R6 / 5, 1e-6)
check('E09 (2) min-area F gives sin = 2sqrt6/5', len(Bs) > 0 and ok, f'{len(Bs)} solution(s) for B')

# ------------------------------------------------------------------ E08
A6, B6, C6, D6, P6 = V(0, 0, 0), V(R2, 0, 0), V(R2, 2, 0), V(0, R3 + 1, 0), V(0, 0, R2)
M_ = np.array([2 * (B6 - X) for X in (C6, D6, P6)])
rhs = np.array([np.dot(B6, B6) - np.dot(X, X) for X in (C6, D6, P6)])
O6 = np.linalg.solve(M_, rhs)
check('E08 (2)i sphere centre lies in plane ABCD', close(O6[2], 0), str(np.round(O6, 10)))
cosang = abs(np.dot(C6 - A6, O6 - P6)) / np.linalg.norm(C6 - A6) / np.linalg.norm(O6 - P6)
check('E08 (2)ii cos(AC, PO) = sqrt2/3', close(cosang, R2 / 3))
check('E08 (1) AD perp plane PAB', close(np.dot(D6 - A6, B6 - A6), 0) and close(np.dot(D6 - A6, P6 - A6), 0))

# ------------------------------------------------------------------ E10
# Build the tetrahedron from its six edges.
A7, B7 = V(0, 0, 0), V(4, 0, 0)
def place(dA, dB, sign):
    x = (dA ** 2 - dB ** 2 + 16) / 8
    return x, math.sqrt(dA ** 2 - x ** 2)
xC, rC = place(2 * R3, 2 * R5, 1)      # AC = 2sqrt3, BC = 2sqrt5
xD, rD = place(2 * R5, 2 * R3, 1)      # AD = 2sqrt5, BD = 2sqrt3
C7 = V(xC, rC, 0)
# D = (xD, rD cos t, rD sin t) with CD = 4
t7 = bisect(lambda t: np.linalg.norm(V(xD, rD * math.cos(t), rD * math.sin(t)) - C7) - 4, 0.0, math.pi)
D7 = V(xD, rD * math.cos(t7), rD * math.sin(t7))
edges = [np.linalg.norm(P - Q) for P, Q in [(A7, B7), (C7, D7), (A7, C7), (B7, D7), (A7, D7), (B7, C7)]]
check('E10 edges 4,4,2sqrt3,2sqrt3,2sqrt5,2sqrt5', np.allclose(edges, [4, 4, 2 * R3, 2 * R3, 2 * R5, 2 * R5]))
# common perpendicular by minimising |X(s)Y(t)|
u, v, w0 = B7 - A7, D7 - C7, A7 - C7
Mm = np.array([[u @ u, -u @ v], [u @ v, -v @ v]])
s, t = np.linalg.solve(Mm, [-(w0 @ u), -(w0 @ v)])
X, Y = A7 + s * u, C7 + t * v
check('E10 (1) feet of common perpendicular are the midpoints, distance 2sqrt2',
      close(s, 0.5) and close(t, 0.5) and close(np.linalg.norm(X - Y), 2 * R2))
check('E10 (2) angle between AB and CD = 60deg', close(math.degrees(math.acos(abs(u @ v) / 16)), 60))
u2, v2, w2 = C7 - A7, D7 - B7, A7 - B7
M2 = np.array([[u2 @ u2, -u2 @ v2], [u2 @ v2, -v2 @ v2]])
s2, t2 = np.linalg.solve(M2, [-(w2 @ u2), -(w2 @ v2)])
check('E10 (3) distance between AC and BD = 2sqrt3', close(np.linalg.norm((A7 + s2 * u2) - (B7 + t2 * v2)), 2 * R3))
check('E10 box model: volume 8sqrt6/3 (remark)', close(vol(A7, B7, C7, D7), 8 * R6 / 3))

# ------------------------------------------------------------------ second methods and solution figures (2026-11-05 restructuring)
# E01 vector method: u = cos45 (0,1,0) + sin45 (cos th,0,sin th), sin(angle with beta) = |u . (0,0,1)|.
for th in (math.pi / 4, 3 * math.pi / 4):
    u = math.cos(math.pi / 4) * V(0, 1, 0) + math.sin(math.pi / 4) * V(math.cos(th), 0, math.sin(th))
    check(f'E01 vector method: theta={th:.4f} gives sin(m,beta)=1/2', close(abs(u[2]) / np.linalg.norm(u), 0.5))
# E01 figures: theta = 45deg and 135deg drawn with angle ABO = 30deg, angle ACO = 45deg.
for th in (math.pi / 4, 3 * math.pi / 4):
    Bf = V(0, 0.5, 0); Af = Bf + 2.6 * (math.cos(math.pi / 4) * V(0, 1, 0) + math.sin(math.pi / 4) * V(math.cos(th), 0, math.sin(th)))
    Of = V(Af[0], Af[1], 0); Cf = V(0, Af[1], 0)
    abo = math.acos(np.dot(unit(Af - Bf), unit(Of - Bf))); aco = math.acos(np.dot(unit(Af - Cf), unit(Of - Cf)))
    check(f'E01 figure theta={math.degrees(th):.0f}: ABO=30, ACO=45', close(abo, math.pi / 6) and close(aco, math.pi / 4))
# E02 figure: circle radius sqrt6 through B(-2,0), C(2,0) with centre (0, +-sqrt2): arcs 2pi-2phi and 2phi, sin phi = 2/sqrt6.
phi = math.asin(2 / R6)
check('E02 figure: centre (0,sqrt2) at distance sqrt6 from B, C; C at polar angle -35.26deg',
      close(math.hypot(2, R2), R6) and close(math.degrees(math.atan2(-R2, 2)), -35.26, 5e-3) and close(math.degrees(2 * phi), 109.47, 5e-3))
# E05 vector method: n1 = (sqrt3 h, -h, 3) normal to EBC, cos<n1,(0,0,1)> = 3/sqrt(4h^2+9) = 1/2 at h = 3sqrt3/2.
h5 = 3 * R3 / 2
B5, C5, D5, E5 = V(0, -1, 0), V(R3 / 2, 0.5, 0), V(0, 1, 0), V(0, 0.5, h5 / 2)
n1 = V(R3 * h5, -h5, 3)
check('E05 vector method: n1 normal to plane EBC, cos = 1/2, n1 outward and (0,0,1) inward',
      close(n1 @ (C5 - B5), 0) and close(n1 @ (E5 - B5), 0) and close(3 / math.sqrt(4 * h5 ** 2 + 9), 0.5)
      and n1 @ (D5 - B5) < 0 and (E5 - B5)[2] > 0)
# E07 method 2: sin angle PBA = sqrt30/6; DQ perp PA exactly at Q(4,0,2) and then PA perp plane QCD.
D7_, A7_, B7_, C7_, P7_, Q7_ = V(0, 0, 0), V(1, 0, 0), V(1, 1, 0), V(0, 1, 0), V(0, 0, 2), V(4, 0, 2)
check('E07 minimum-angle method: sin(PBA) = sqrt30/6, PA perp DQ and CD at PQ = 4',
      close(np.linalg.norm(P7_ - A7_) / np.linalg.norm(P7_ - B7_), math.sqrt(30) / 6)
      and close((Q7_ - D7_) @ (A7_ - P7_), 0) and close((C7_ - D7_) @ (A7_ - P7_), 0) and close(np.linalg.norm(Q7_ - P7_), 4))
# E08 basis method: AC = AB + 2 AO, PO = AO - AP, AC.PO = 2.
A8, B8, O8, P8 = V(0, 0, 0), V(R2, 0, 0), V(0, 1, 0), V(0, 0, R2)
AC8 = (B8 - A8) + 2 * (O8 - A8)
check('E08 basis method: AC.PO = 2, |AC| = sqrt6, |PO| = sqrt3', close(AC8 @ (O8 - P8), 2) and close(np.linalg.norm(AC8), R6)
      and close(np.linalg.norm(O8 - P8), R3) and np.allclose(AC8, V(R2, 2, 0)))
# E09 coordinate method: F(0,sqrt2/3,2/3), n = (sqrt2,1,sqrt2) normal to ABD, sin = 2sqrt6/5.
A9, C9, B9, D9 = V(1, 0, 0), V(-1, 0, 0), V(0, R2, 0), V(0, 0, 1)
F9 = V(0, R2 / 3, 2 / 3); n9 = V(R2, 1, R2)
check('E09 coordinate method: EF perp BD at F, n normal to ABD, sin = 2sqrt6/5',
      close(F9 @ (D9 - B9), 0) and close(n9 @ (B9 - A9), 0) and close(n9 @ (D9 - A9), 0)
      and close(abs((F9 - C9) @ n9) / np.linalg.norm(F9 - C9) / np.linalg.norm(n9), 2 * R6 / 5))
# E10 box method: p=2sqrt3, q=2, r=2sqrt2; distances r and p, angle 2 arctan(q/p) = 60deg.
p_, q_, r_ = 2 * R3, 2.0, 2 * R2
Ab, Bb, Cb, Db = V(q_, 0, 0), V(0, p_, 0), V(0, 0, r_), V(q_, p_, r_)   # figure: x depth q, y width p, z height r
edges_b = [np.linalg.norm(P - Q) for P, Q in [(Ab, Bb), (Cb, Db), (Ab, Cb), (Bb, Db), (Ab, Db), (Bb, Cb)]]
check('E10 box method: edges match, distances r=2sqrt2 and p=2sqrt3, angle 60deg',
      np.allclose(edges_b, [4, 4, 2 * R3, 2 * R3, 2 * R5, 2 * R5]) and close(2 * math.degrees(math.atan(q_ / p_)), 60))
# E04 figure: in plane A1BC, F = projection of E on BD, E and C on opposite sides of BD.
Bq, Cq, A1q = np.array([0., 0.]), np.array([1., 0.]), np.array([0., 2 * R2]); Dq = (A1q + Cq) / 2; Eq = A1q / 2
uq = Dq / np.linalg.norm(Dq); Fq = (Eq @ uq) * uq
cross = lambda a, b: a[0] * b[1] - a[1] * b[0]
check('E04 figure: F(4/9,8sqrt2/9), EF = sqrt2/3, E and C on opposite sides of BD',
      np.allclose(Fq, [4 / 9, 8 * R2 / 9]) and close(np.linalg.norm(Eq - Fq), R2 / 3) and cross(Dq, Eq) * cross(Dq, Cq) < 0)
# E12 figure: P(2sqrt3/3, 4sqrt6/3) in plane PED with EP = 2sqrt3, cos PED = 1/3.
Pp = np.array([2 * R3 / 3, 4 * R6 / 3])
check('E12 figure: EP = 2sqrt3, cos(PED) = 1/3', close(np.linalg.norm(Pp), 2 * R3) and close(Pp[0] / np.linalg.norm(Pp), 1 / 3))

fails = [n for n, ok in results if not ok]
print(f'\n{len(results)} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
