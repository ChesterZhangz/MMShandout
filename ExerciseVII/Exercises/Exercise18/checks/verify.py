#!/usr/bin/env python3
"""Exercise 18 checks: exam answers and key conclusions (sympy)."""
import sympy as sp, math, random
n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1
    print('ok', m)

x, y, k, al, be = sp.symbols('x y k alpha beta', real=True)
# P01 2017上海T16: P(6cos a, 2 sin a), Q(cos b, 3 sin b): OP.OQ = 6 cos(a-b) <= 6, infinitely many
dot = 6*sp.cos(al)*sp.cos(be) + 6*sp.sin(al)*sp.sin(be)
ok(sp.simplify(dot - 6*sp.cos(al - be)) == 0, 'P01 OP.OQ = 6cos(a-b)')
random.seed(1)
best = max(6*math.cos(random.uniform(0, 6.3)) for _ in range(20000))
ok(abs(best - 6) < 1e-3, 'P01 omega = 6 (sampled)')
pairs = set()
for j in range(12):
    a = 2*math.pi*j/12
    P = (round(6*math.cos(a), 9), round(2*math.sin(a), 9)); Q = (math.cos(a), 3*math.sin(a))
    ok(abs(P[0]**2/36 + P[1]**2/4 - 1) < 1e-9 and abs(Q[0]**2 + Q[1]**2/9 - 1) < 1e-9 and abs(P[0]*Q[0] + P[1]*Q[1] - 6) < 1e-6, 'P01 pair %d attains 6' % j)
    pairs.add(P)
ok(len(pairs) == 12, 'P01 distinct pairs -> infinitely many (D)')

# P02 2015上海T21: x^2+2y^2=1; S = 2|x1y2-x2y1|; k1k2=-1/2 -> S = sqrt2
x1, y1, x2, y2 = sp.symbols('x1 y1 x2 y2', real=True)
d = sp.Abs(x1*y2 - x2*y1)/sp.sqrt(x1**2 + y1**2)
ok(sp.simplify(2*sp.sqrt(x1**2 + y1**2)*d - 2*sp.Abs(x1*y2 - x2*y1)) == 0, 'P02(a) S = AB*d = 2|x1y2-x2y1|')
random.seed(7)
for _ in range(40):
    th = random.uniform(0, 2*math.pi)
    X1, Y1 = math.cos(th), math.sin(th)/math.sqrt(2)
    k1 = Y1/X1; k2 = -0.5/k1
    # intersection of y=k2 x with ellipse
    X2 = 1/math.sqrt(1 + 2*k2**2); Y2 = k2*X2
    assert abs(X2**2 + 2*Y2**2 - 1) < 1e-12
    S = 2*abs(X1*Y2 - X2*Y1)
    # direct parallelogram area via shoelace on A,C,B,D
    pts = [(X1, Y1), (X2, Y2), (-X1, -Y1), (-X2, -Y2)]
    sh = abs(sum(pts[i][0]*pts[(i+1) % 4][1] - pts[(i+1) % 4][0]*pts[i][1] for i in range(4)))/2
    assert abs(S - math.sqrt(2)) < 1e-9 and abs(sh - S) < 1e-9
ok(True, 'P02(b) S = sqrt2 for 40 random pairs with k1k2=-1/2 (shoelace agrees)')
e1 = sp.expand((1 - 2*y1**2)*(1 - 2*y2**2) - 4*y1**2*y2**2)
ok(sp.simplify(e1 - (1 - 2*y1**2 - 2*y2**2)) == 0, 'P02(b) squared condition gives y1^2+y2^2=1/2')
ok(sp.expand((1 - 2*y1**2)*y2**2 + (1 - 2*y2**2)*y1**2 + 4*y1**2*y2**2 - y1**2 - y2**2) == 0, 'P02(b) (x1y2-x2y1)^2 = y1^2+y2^2')

# Task 3: D0 scales by lambda
lam = sp.symbols('lambda', positive=True)
xa, ya, xb, yb, xc, yc = sp.symbols('xa ya xb yb xc yc')
D0 = (xb - xa)*(yc - ya) - (xc - xa)*(yb - ya)
D1 = D0.subs({ya: lam*ya, yb: lam*yb, yc: lam*yc}, simultaneous=True)
ok(sp.expand(D1 - lam*D0) == 0, 'T3 D0 -> lambda*D0')

# Task 4(c): x^2/4+y^2/3=1, M(1,1/2): line 3x+2y-4=0
xs = sp.solve((x**2/4 + y**2/3 - 1).subs(y, 2 - sp.Rational(3, 2)*x), x)
ok(len(xs) == 2 and sp.simplify(sum(xs)) == 2, 'T4(c) two intersections, x-sum 2')
ok(sp.simplify(sum(2 - sp.Rational(3, 2)*xx for xx in xs)) == 1, 'T4(c) y-sum 1 -> midpoint (1,1/2)')
ok(sp.Rational(-3, 2)*sp.Rational(1, 2) == -sp.Rational(3, 4), 'T4(c) slope product -b^2/a^2 = -3/4')
# generic check of midpoint chord theorem
for t1, t2 in [(0.3, 1.9), (2.5, 4.0), (-1.0, 0.4)]:
    a_, b_ = 5.0, 2.0
    A = (a_*math.cos(t1), b_*math.sin(t1)); B = (a_*math.cos(t2), b_*math.sin(t2))
    M = ((A[0]+B[0])/2, (A[1]+B[1])/2)
    ok(abs((B[1]-A[1])/(B[0]-A[0]) * M[1]/M[0] + b_**2/a_**2) < 1e-9, 'T4 slope product numeric %s' % t1)

# Task 5: conjugate radii (a=2, b=1): OP^2+OQ^2 = 5, area = ab/2 = 1
for th in [0.2, 1.1, 2.7]:
    a_, b_ = 2.0, 1.0
    u, v = a_*math.cos(th), a_*math.sin(th)
    Pp = (u, b_/a_*v); Qq = (-v, b_/a_*u)
    ok(abs(Pp[0]**2 + Pp[1]**2 + Qq[0]**2 + Qq[1]**2 - 5) < 1e-9 and abs(abs(Pp[0]*Qq[1] - Pp[1]*Qq[0])/2 - 1) < 1e-9, 'T5 conjugate radii sum 5, area 1 at %s' % th)

# E01: x^2/4+y^2=1, A(2,0), B(0,1), P=(2cos a, sin a) first quadrant: S = sin a + cos a <= sqrt2 at P(sqrt2, sqrt2/2)
al = sp.symbols('alpha', real=True)
Px, Py = 2*sp.cos(al), sp.sin(al)
S = sp.Rational(1, 2)*2*Py + sp.Rational(1, 2)*1*Px
ok(sp.simplify(S - (sp.sin(al) + sp.cos(al))) == 0, 'E01 S = sin a + cos a')
ok(sp.simplify(Px**2/4 + Py**2 - 1) == 0, 'E01 P on ellipse')
import math
best = max((math.sin(a_) + math.cos(a_), a_) for a_ in [k*math.pi/2/2000 for k in range(1, 2000)])
ok(abs(best[0] - math.sqrt(2)) < 1e-6 and abs(best[1] - math.pi/4) < 1e-3, 'E01 max sqrt2 at alpha = pi/4')
ok(sp.simplify(Px.subs(al, sp.pi/4) - sp.sqrt(2)) == 0 and sp.simplify(Py.subs(al, sp.pi/4) - sp.sqrt(2)/2) == 0, 'E01 P = (sqrt2, sqrt2/2)')
x0 = 2/math.sqrt(5)
ok(abs(x0**2/4 + x0**2 - 1) < 1e-12 and x0 + x0/2 < math.sqrt(2) - 0.05, 'E01 the point on y=x gives area 3/sqrt5 < sqrt2')
# E02: chords of x^2/4+y^2=1 through Q(1,0): midpoints satisfy (x-1/2)^2+4y^2=1/4, and conversely
k_, X = sp.symbols('k X', real=True)
quad = sp.expand(X**2/4 + (k_*(X - 1))**2 - 1)
xs = -quad.coeff(X, 1)/quad.coeff(X, 2)/2
ys = k_*(xs - 1)
ok(sp.simplify((xs - sp.Rational(1, 2))**2 + 4*ys**2 - sp.Rational(1, 4)) == 0, 'E02 midpoint of chord with slope k lies on (x-1/2)^2+4y^2=1/4')
ok(sp.simplify(sp.discriminant(quad, X)) .subs(k_, 0) > 0, 'E02 chords through Q exist (Q inside)')
# vertical chord x=1: midpoint Q
ok(((1 - sp.Rational(1, 2))**2 + 0 - sp.Rational(1, 4)) == 0, 'E02 vertical chord x=1 has midpoint Q on the locus')
# converse: every locus point (other than Q) is the midpoint of the chord on line QM
for th in [0.3, 1.2, 2.5, 3.1, 4.4, 5.9]:
    mx, my = 0.5 + 0.5*math.cos(th), 0.25*math.sin(th)
    if abs(mx - 1) < 1e-9: continue
    kk = my/(mx - 1)
    a2, a1 = 0.25 + kk*kk, -2*kk*kk
    ok(abs(-a1/a2/2 - mx) < 1e-12, 'E02 locus point theta=%s is a chord midpoint' % th)
# sample figure chord slope 1: A(0,-1), B(8/5,3/5), M(4/5,-1/5)
ok(sp.Rational(4, 5) == (0 + sp.Rational(8, 5))/2 and ((sp.Rational(4, 5) - sp.Rational(1, 2))**2 + 4*sp.Rational(1, 25)) == sp.Rational(1, 4), 'E02 figure chord midpoint on locus')
# Round 5 guided parts.
a_, b_, lam_, u_, v_, tt_ = sp.symbols('a b lambda u v t', positive=True)
xA, yA, xB, yB, xC, yC = sp.symbols('xA yA xB yB xC yC', real=True)
# T3(a): partition equality survives multiplying y by lambda; slope scales by lambda
ok(sp.simplify(lam_*((1-tt_)*yA + tt_*yB) - ((1-tt_)*lam_*yA + tt_*lam_*yB)) == 0, 'T3(a) partition representation preserved')
ok(sp.simplify((lam_*yB - lam_*yA)/(xB - xA) - lam_*(yB - yA)/(xB - xA)) == 0, 'T3(a) slope multiplied by lambda')
# T3(a): Q(x,y) is an image of the circle x^2+y^2=a^2 under lambda=b/a iff x^2/a^2+y^2/b^2=1
ok(sp.simplify((x**2 + (y/(b_/a_))**2 - a_**2)/a_**2 - (x**2/a_**2 + y**2/b_**2 - 1)) == 0, 'T3(a) image of the circle is the ellipse')
# T3(c): D0 of the image is lambda * D0
D0 = (xB-xA)*(yC-yA) - (xC-xA)*(yB-yA)
D0p = (xB-xA)*(lam_*yC-lam_*yA) - (xC-xA)*(lam_*yB-lam_*yA)
ok(sp.expand(D0p - lam_*D0) == 0, 'T3(c) D0 scales by lambda')
# T4(a): OM.AB = (|OB|^2 - |OA|^2)/2 for M the midpoint
OA = sp.Matrix([xA, yA]); OB = sp.Matrix([xB, yB])
ok(sp.expand(((OA + OB)/2).dot(OB - OA) - (OB.dot(OB) - OA.dot(OA))/2) == 0, 'T4(a) OM.AB = (OB.OB - OA.OA)/2')
d_, m_, k1, k2 = sp.symbols('d m k1 k2')
ok(sp.expand(sp.Matrix([m_, k2*m_]).dot(sp.Matrix([d_, k1*d_])) - d_*m_*(1 + k1*k2)) == 0, 'T4(a) OM.AB = dm(1+k_AB k_OM)')
# T5(b): up+vq=0 and p^2+q^2=u^2+v^2 force (p,q) = +-(-v,u) (sample)
for (uu, vv) in [(3, 4), (1, -2), (sp.sqrt(2), 1)]:
    p_, q_ = sp.symbols('p q', real=True)
    sols = sp.solve([uu*p_ + vv*q_, p_**2 + q_**2 - uu**2 - vv**2], [p_, q_], dict=True)
    ok(sorted([(s[p_], s[q_]) for s in sols], key=str) == sorted([(-vv, uu), (vv, -uu)], key=str), 'T5(b) Q0 = +-(-v,u) for P0=(%s,%s)' % (uu, vv))
# T5(c): OP^2+OQ^2 with P=(u, lam v), Q=(-v, lam u), u^2+v^2=a^2, lam=b/a
U, V = sp.symbols('U V', real=True)
expr = (U**2 + (b_/a_)**2*V**2) + (V**2 + (b_/a_)**2*U**2)
ok(sp.simplify(expr.subs(V**2, a_**2 - U**2) - (a_**2 + b_**2)) == 0, 'T5(c) OP^2+OQ^2 = a^2+b^2')

# Round 6: Example 1 uses (sin a + cos a)^2 = 2 - (sin a - cos a)^2
al_ = sp.symbols('al_', real=True)
ok(sp.simplify((sp.sin(al_) + sp.cos(al_))**2 - (2 - (sp.sin(al_) - sp.cos(al_))**2)) == 0, 'E01 (sin+cos)^2 = 2 - (sin-cos)^2')
# Round 6: stretch maps phi_lambda and phi_{1/lambda} are mutually inverse
lm_ = sp.symbols('lm_', positive=True); X_, Y_ = sp.symbols('X_ Y_', real=True)
phi = lambda l, P: (P[0], l*P[1])
ok(phi(1/lm_, phi(lm_, (X_, Y_))) == (X_, Y_) and sp.simplify(phi(lm_, phi(1/lm_, (X_, Y_)))[1] - Y_) == 0, 'def stretch: phi_{1/lambda} inverts phi_lambda')

print(n, 'checks passed')
