#!/usr/bin/env python3
"""Exercise 20 checks: exam answers and key numerical conclusions (numpy-free, math + sympy)."""
import math, sympy as sp
n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1
    print('ok', m)

def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a, a))
def angle_lines(u, v): return math.acos(abs(dot(u, v))/(norm(u)*norm(v)))

# Example 1 (third round; round 6 renames the angles theta, phi): PA ⊥ ABC, AB ⊥ BC, E on BC; theta = angle(PE, ABC) <= phi = dihedral P-BC-A, equality iff E = B
P, A, B, C = (0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 2, 0)
ok(abs(dot(sub(C, B), sub(P, B))) < 1e-12, 'E1 BC ⊥ PB')
beta = math.acos(dot(sub(P, B), sub(A, B))/(norm(sub(P, B))*norm(sub(A, B))))
ok(abs(math.tan(beta) - norm(sub(P, A))/norm(sub(B, A))) < 1e-12, 'E1 tan beta = PA/AB')
for PAh, c in [(1, 2), (0.3, 5), (3, 0.7)]:
    Pp, Cc = (0, 0, PAh), (1, c, 0)
    n_abc = (0, 0, 1)
    for k in range(0, 101):
        E = (1, c*k/100, 0)
        alpha = math.asin(abs(dot(sub(Pp, E), n_abc))/norm(sub(Pp, E)))      # angle between PE and plane z=0
        ok_ = abs(math.tan(alpha) - PAh/norm(E)) < 1e-12
        bet = math.atan(PAh/1)
        assert ok_ and alpha <= bet + 1e-12 and ((k == 0) == (abs(alpha - bet) < 1e-12)), (PAh, c, k)
ok(True, 'E1 tan alpha = PA/AE and alpha <= beta with equality only at E = B (3 shapes x 101 points)')
# dihedral computed from half-plane normals agrees with angle PBA
e = (0, 1, 0); a_ = sub(P, B); b_ = sub(A, B)
ok(abs(dot(a_, e)) < 1e-12 and abs(dot(b_, e)) < 1e-12, 'E1 rays BP, BA perpendicular to edge BC')

# Example 2: lateral edge 2, apex angles pi/6; min AX+XY+YA = 2sqrt2 at PX = PY = 2sqrt3-2
r3 = math.sqrt(3)
Bp, Cp, Ap = (r3, 1), (1, r3), (0, 2)
ok(abs(math.hypot(*Cp) - 2) < 1e-12 and abs(math.acos((Bp[0]*Cp[0]+Bp[1]*Cp[1])/4) - math.pi/6) < 1e-12
   and abs(math.acos((Cp[0]*Ap[0]+Cp[1]*Ap[1])/4) - math.pi/6) < 1e-12, "E2 unfolded C', A' at angles pi/6")
t = 4/(r3 + 1)
ok(abs(t - (2*r3 - 2)) < 1e-12 and 0 < t < 2, 'E2 PX0 = 4/(sqrt3+1) = 2sqrt3-2 in (0,2)')
ok(abs(t*r3/2 + t/2 - 2) < 1e-12, 'E2 X0 on line x+y=2')
# 3D brute force: build the pyramid and minimise AX+XY+YA over X in PB, Y in PC
s_ = 2*2*math.sin(math.pi/12)          # base edge
R = s_/r3; hgt = math.sqrt(4 - R*R)
Pt = (0, 0, hgt)
V = [(R*math.cos(2*math.pi*j/3), R*math.sin(2*math.pi*j/3), 0) for j in range(3)]
A3, B3, C3 = V
ok(abs(math.acos(dot(sub(A3, Pt), sub(B3, Pt))/4) - math.pi/6) < 1e-12, 'E2 3D model has apex angle pi/6')
def pt(U, W, u): return tuple(Pt[i] + u*(W[i] - Pt[i])/2 for i in range(3))
best = min((norm(sub(A3, pt(0, B3, u))) + norm(sub(pt(0, B3, u), pt(0, C3, w))) + norm(sub(pt(0, C3, w), A3)), u, w)
           for u in [k*0.01 for k in range(201)] for w in [k*0.01 for k in range(201)])
ok(abs(best[0] - 2*math.sqrt(2)) < 1e-3 and abs(best[1] - t) < 0.02 and abs(best[2] - t) < 0.02, 'E2 3D minimum 2sqrt2 at PX = PY = 2sqrt3-2')
f = lambda u, w: norm(sub(A3, pt(0, B3, u))) + norm(sub(pt(0, B3, u), pt(0, C3, w))) + norm(sub(pt(0, C3, w), A3))
ok(abs(f(t, t) - 2*math.sqrt(2)) < 1e-12, 'E2 exact value at the minimiser is 2sqrt2')

# reset the Example 1 data used by Task 3(c)
P, A, B, C = (0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 2, 0)

# P01 2017浙江卷T9: regular tetrahedron edge 6; O centroid; compare distances to PR, PQ, QR -> alpha<gamma<beta (B)
s3 = sp.sqrt(3)
A_, B_, C_ = sp.Matrix([0, 0]), sp.Matrix([6, 0]), sp.Matrix([3, 3*s3])
O_ = (A_ + B_ + C_)/3
P_ = (A_ + B_)/2; Q_ = B_ + sp.Rational(2, 3)*(C_ - B_); R_ = C_ + sp.Rational(2, 3)*(A_ - C_)
ok(list(O_) == [3, s3] and list(P_) == [3, 0] and list(Q_) == [4, 2*s3] and list(R_) == [1, s3], 'P01 coordinates')
def dist(Pt, U, V):
    d = V - U
    return sp.Abs(d[0]*(Pt[1] - U[1]) - d[1]*(Pt[0] - U[0]))/sp.sqrt(d.dot(d))
def side(Pt, U, V):
    d = V - U
    return sp.sign(d[0]*(Pt[1] - U[1]) - d[1]*(Pt[0] - U[0]))
d1, d2, d3 = [sp.nsimplify(sp.simplify(dist(O_, U, V))) for U, V in [(P_, R_), (P_, Q_), (Q_, R_)]]
ok(sp.simplify(d1 - 2*s3/sp.sqrt(7)) == 0 and sp.simplify(d2 - s3/sp.sqrt(13)) == 0 and d3 == 1, 'P01 distances 2sqrt3/sqrt7, sqrt3/sqrt13, 1')
ok(side(O_, P_, R_) == side(Q_, P_, R_) and side(O_, P_, Q_) == side(R_, P_, Q_) and side(O_, Q_, R_) == side(P_, Q_, R_), 'P01 O inside triangle PQR')
h = sp.sqrt(36 - (O_ - A_).dot(O_ - A_))
al, be, ga = [sp.atan(h/d) for d in (d1, d2, d3)]
ok(sp.N(al) < sp.N(ga) < sp.N(be), 'P01 alpha < gamma < beta (answer B)')
# independent 3D check with normal vectors
D3 = sp.Matrix([3, s3, h]); P3, Q3, R3 = [sp.Matrix([v[0], v[1], 0]) for v in (P_, Q_, R_)]
def dihedral(U, V, W):  # dihedral D-UV-W: angle between half-planes through UV containing D and W
    e = (V - U)/sp.sqrt((V - U).dot(V - U))
    a = (D3 - U) - ((D3 - U).dot(e))*e; b = (W - U) - ((W - U).dot(e))*e
    return sp.acos(a.dot(b)/sp.sqrt(a.dot(a)*b.dot(b)))
A3 = [sp.N(dihedral(P3, R3, Q3)), sp.N(dihedral(P3, Q3, R3)), sp.N(dihedral(Q3, R3, P3))]
ok(all(abs(x - sp.N(y)) < 1e-12 for x, y in zip(A3, [al, be, ga])), 'P01 3D dihedral angles agree with atan(h/d)')

# P02 2014上海T19: net is a triangle -> base angle pi/3 -> regular tetrahedron edge 2
th = sp.symbols('theta')
ok(sp.solve(sp.Eq(2*th + sp.pi/3, sp.pi), th) == [sp.pi/3], 'P02 2 theta + pi/3 = pi -> theta = pi/3')
PO = sp.sqrt(4 - sp.Rational(4, 3))
V = sp.Rational(1, 3)*sp.sqrt(3)*PO
ok(sp.simplify(V - 2*sp.sqrt(2)/3) == 0, 'P02 V = 2sqrt2/3')
# net of regular tetrahedron edge 2 around base: P1 = reflection of the apex of face over AB etc.
Ab, Bb, Cb = sp.Matrix([0, 0]), sp.Matrix([2, 0]), sp.Matrix([1, s3])
def apex_out(U, V, inside):
    m = (U + V)/2; d = V - U; nrm = sp.Matrix([-d[1], d[0]])/sp.sqrt(d.dot(d))
    if nrm.dot(inside - m) > 0: nrm = -nrm
    return m + s3*nrm   # equilateral face of side 2: height sqrt3
P1, P2, P3_ = apex_out(Ab, Bb, Cb), apex_out(Bb, Cb, Ab), apex_out(Cb, Ab, Bb)
sides = [sp.simplify(sp.sqrt((X - Y).dot(X - Y))) for X, Y in [(P1, P2), (P2, P3_), (P3_, P1)]]
ok(sides == [4, 4, 4], 'P02 net is the equilateral triangle of side 4')

# Task 3: min angle theorem numerically; and (c)
Q, H, X = (0, 0, 1.3), (0, 0, 0), (2.0, 0.5, 0)
theta = angle_lines(sub(X, Q), sub(X, H))
ok(all(angle_lines(sub(X, Q), (math.cos(t), math.sin(t), 0)) >= theta - 1e-12 for t in [k*0.01 for k in range(315)]), 'T3 min-angle over directions in alpha')
ok(abs(angle_lines(sub(B, P), sub(B, A)) - math.pi/4) < 1e-12 and angle_lines(sub(B, P), sub(C, A)) > math.pi/4, 'T3(c) PB-plane pi/4 < angle(PB,AC)')

# Task 4(b) (formerly (c)): equilateral side 2, PA = 1
A, B, C = (0, 0, 0), (2, 0, 0), (1, math.sqrt(3), 0); P = (0, 0, 1)
M = (1.5, math.sqrt(3)/2, 0)
ok(abs(dot(sub(C, B), sub(P, M))) < 1e-12, 'T4(b) BC ⊥ PM (three perpendiculars)')
SA = norm(cross(sub(B, A), sub(C, A)))/2; SP = norm(cross(sub(B, P), sub(C, P)))/2
th = math.acos(dot(sub(P, M), sub(A, M))/(norm(sub(P, M))*norm(sub(A, M))))
ok(abs(SA - SP*math.cos(th)) < 1e-12 and abs(th - math.pi/6) < 1e-12, 'T4(b) S_ABC = S_PBC cos(theta), theta = pi/6')
ok(abs(norm(sub(P, M)) - 2) < 1e-12, 'T4(b) PM = 2')

# Task 5(c): regular tetrahedron, min CX+XD = sqrt3 at midpoint
A, B = (0, 0, 0), (1, 0, 0); C = (0.5, math.sqrt(3)/2, 0); D = (0.5, math.sqrt(3)/6, math.sqrt(2/3))
f = lambda t: norm(sub(C, (t, 0, 0))) + norm(sub(D, (t, 0, 0)))
vals = [(f(k/1000), k/1000) for k in range(1001)]
mn = min(vals)
ok(abs(mn[0] - math.sqrt(3)) < 1e-9 and abs(mn[1] - 0.5) < 1e-9, 'T5(c) min sqrt3 at midpoint')
# comment counterexample: AB=AC=AD=1, angle CAB = DAB = 2pi/3
ang = 2*math.pi/3
C = (math.cos(ang), math.sin(ang), 0)
D = (math.cos(ang), math.sin(ang)*math.cos(1.0), math.sin(ang)*math.sin(1.0))   # rotated about AB
Dp = (math.cos(ang), -math.sin(ang), 0)
ok(abs(norm(sub(C, Dp)) - math.sqrt(3)) < 1e-12, 'T5 comment CD\' = sqrt3')
vals = [(norm(sub(C, (t, 0, 0))) + norm(sub(D, (t, 0, 0))), t) for t in [k/1000 for k in range(1001)]]
ok(abs(min(vals)[0] - 2) < 1e-9 and min(vals)[1] == 0, 'T5 comment min 2 at A')
# Round 5 guided parts.
# T3(a): Q(0,0,h), H origin, X in alpha; for a line g through X, Y = foot of Q on g; QY^2 = QH^2 + HY^2 and sin(phi) = QY/QX
import random
random.seed(3)
for _ in range(50):
    hq = random.uniform(0.3, 2); Xp = (random.uniform(-2, 2), random.uniform(-2, 2), 0); Qp = (0, 0, hq)
    if norm(Xp) < 0.2: continue
    tdir = random.uniform(0, math.pi); g = (math.cos(tdir), math.sin(tdir), 0)
    s_ = dot(sub(Qp, Xp), g); Y = tuple(Xp[i] + s_*g[i] for i in range(3))
    QY2 = dot(sub(Qp, Y), sub(Qp, Y)); HY2 = dot(Y, Y)
    assert abs(QY2 - (hq**2 + HY2)) < 1e-9
    phi = angle_lines(sub(Xp, Qp), g); th_ = angle_lines(sub(Xp, Qp), sub(Xp, (0, 0, 0)))
    assert abs(math.sin(phi) - math.sqrt(QY2)/norm(sub(Qp, Xp))) < 1e-9 and abs(math.sin(th_) - hq/norm(sub(Qp, Xp))) < 1e-9
ok(True, 'T3(a) QY^2 = QH^2 + HY^2, sin(phi) = QY/QX, sin(theta) = QH/QX (50 samples)')
# T4(a) (round 6, no auxiliary line h): l in alpha is perpendicular to PO, and l.PA = l.OA, so l ⊥ PA iff l ⊥ OA
Pp, Op, Ap = (0.3, -0.4, 1.7), (0.3, -0.4, 0), (1.5, 0.8, 0)
for tdir in [k*0.05 for k in range(63)]:
    l = (math.cos(tdir), math.sin(tdir), 0)
    assert abs(dot(l, sub(Pp, Op))) < 1e-12
    assert abs(dot(l, sub(Pp, Ap)) - dot(l, sub(Op, Ap))) < 1e-12
ok(True, 'T4(a) l ⊥ PO and l.PA = l.OA for l in alpha, so l ⊥ PA iff l ⊥ OA')
# T5(a): rotating D about AB into plane ABC keeps XD for X on AB
A, B = (0, 0, 0), (1, 0, 0); C = (0.5, math.sqrt(3)/2, 0)
D = (0.4, 0.3*math.cos(2.1), 0.3*math.sin(2.1)); r = math.hypot(D[1], D[2]); Dp = (0.4, -r, 0)
ok(all(abs(norm(sub(D, (t, 0, 0))) - norm(sub(Dp, (t, 0, 0)))) < 1e-12 for t in [k/20 for k in range(21)]), 'T5(a) XD\' = XD along AB')

print(n, 'checks passed')
