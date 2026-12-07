#!/usr/bin/env python3
"""Exercise 17 checks: exam answers and key conclusions (sympy)."""
import sympy as sp
n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1
    print('ok', m)

x, y, p, a, b, c, e, th, t = sp.symbols('x y p a b c e theta t', real=True)

# P02 2021上海T11: xA + p/2 = 2, xB + p/2 = 4, AB = 3, first quadrant -> slope sqrt5/2
f = lambda pp: sp.sqrt(2*pp*(4 - pp/2)) - sp.sqrt(2*pp*(2 - pp/2))
sol = sp.nsolve(f(p) - sp.sqrt(5), p, 3.5)
ok(0 < sol < 4, 'P02 a valid p exists (p≈%.4f)' % sol)
xA, xB = 2 - sol/2, 4 - sol/2
yA, yB = sp.sqrt(2*sol*xA), sp.sqrt(2*sol*xB)
ok(abs(sp.sqrt((xB-xA)**2 + (yB-yA)**2) - 3) < 1e-12, 'P02 AB = 3 for that p')
ok(abs((yB - yA)/(xB - xA) - sp.sqrt(5)/2) < 1e-12, 'P02 slope sqrt5/2')

# P02 2021上海T20(3): x^2/2+y^2=1, F1(-1,0), F2(1,0); unique l with F1A // F2B, slope 1/sqrt(2m^2-4)
import random
s_ = sp.symbols('s', real=True)
y1 = (s_ + sp.sqrt(2*s_**2 + 2))/(s_**2 + 2); y2 = (s_ - sp.sqrt(2*s_**2 + 2))/(s_**2 + 2)
quad = (s_**2 + 2)*y**2 - 2*s_*y - 1
ok(sp.simplify(sp.expand(((s_*y - 1)**2/2 + y**2 - 1)*2) - quad) == 0, 'P02 chord x=sy-1 gives (s^2+2)y^2-2sy-1=0')
ok(sp.simplify(quad.subs(y, y1)) == 0 and sp.simplify(quad.subs(y, y2)) == 0, 'P02 roots y1, y2')
xA, yA = s_*y1 - 1, y1
xB, yB = 1 - s_*y2, -y2
ok(sp.simplify(xB - xA - 4/(s_**2 + 2)) == 0, 'P02 xB - xA = 4/(s^2+2)')
k = sp.simplify((yB - yA)/(xB - xA))
ok(sp.simplify(k + s_/2) == 0, 'P02 slope of AB = -s/2')
xint = sp.simplify(xA - yA/k)
ok(sp.simplify(xint - sp.sqrt(2*s_**2 + 2)/s_) == 0, 'P02 x-intercept sqrt(2s^2+2)/s')
for _ in range(50):
    m = -sp.sqrt(2) - sp.Rational(random.randint(1, 500), 100)
    sv = -sp.sqrt(2/(m**2 - 2))
    A_ = (xA.subs(s_, sv), yA.subs(s_, sv)); B_ = (xB.subs(s_, sv), yB.subs(s_, sv))
    on = lambda P: abs(sp.N(P[0]**2/2 + P[1]**2 - 1)) < 1e-12
    assert on(A_) and on(B_) and sp.N(A_[1]) > 0 and sp.N(B_[1]) > 0
    F1A = (A_[0] + 1, A_[1]); F2B = (B_[0] - 1, B_[1])
    assert abs(sp.N(F1A[0]*F2B[1] - F1A[1]*F2B[0])) < 1e-12, 'parallel'
    # P, A, B collinear with A between P and B
    assert abs(sp.N((A_[0] - m)*(B_[1]) - (A_[1])*(B_[0] - m))) < 1e-12
    assert sp.N(m) < sp.N(A_[0]) < sp.N(B_[0])
    kk = sp.N((B_[1] - A_[1])/(B_[0] - A_[0]))
    assert abs(kk - sp.N(1/sp.sqrt(2*m**2 - 4))) < 1e-12
ok(True, 'P02 50 random m: A,B on ellipse above x-axis, F1A//F2B, A in segment PB, slope 1/sqrt(2m^2-4)')
ok(sp.solve(sp.Eq(sp.sqrt(2*s_**2 + 2)/s_, -3), s_) == [-sp.sqrt(sp.Rational(2, 7))], 'P02 m=-3 gives a unique s')

# Task 3: focal radius identity on ellipse
bb = sp.sqrt(a**2 - c**2)
y2 = bb**2*(1 - x**2/a**2)
ok(sp.simplify((x + c)**2 + y2 - (a + c*x/a)**2) == 0, 'T3 PF1^2 = (a + cx/a)^2')
ok(sp.simplify((x - c)**2 + y2 - (a - c*x/a)**2) == 0, 'T3 PF2^2 = (a - cx/a)^2')

# Task 4: focal chord. AF = b^2/(a(1+e cos th)); check point on ellipse
A_, B_ = 3, 2
C_ = sp.sqrt(A_**2 - B_**2); E_ = C_/A_
for thv in [0, 0.7, 2.0, 3.0, -1.2]:
    r = B_**2/(A_*(1 + E_*sp.cos(thv)))
    X, Y = C_ + r*sp.cos(thv), r*sp.sin(thv)
    ok(abs(sp.N(X**2/A_**2 + Y**2/B_**2 - 1)) < 1e-12, 'T4 focal radius formula theta=%s' % thv)
    r2 = B_**2/(A_*(1 - E_*sp.cos(thv)))
    ok(abs(sp.N(1/r + 1/r2 - 2*sp.Rational(A_, B_**2))) < 1e-12, 'T4 reciprocal sum theta=%s' % thv)
    ok(sp.N(r + r2) >= sp.N(2*sp.Rational(B_**2, A_)) - 1e-12, 'T4 chord >= 2b^2/a theta=%s' % thv)

# E01 (1): PF1^2 - PF2^2 = 4cx; with PF1+PF2=2a: PF1 = a + cx/a
ok(sp.expand((x + c)**2 + y**2 - ((x - c)**2 + y**2)) == 4*c*x, 'E01(1) PF1^2-PF2^2 = 4cx')
ok(sp.simplify(((2*a) + 4*c*x/(2*a))/2 - (a + c*x/a)) == 0, 'E01(1) PF1 = a + cx/a from sum and difference')
# E01 (2): x^2/9+y^2/5=1, F(2,0), AF = 2 FB -> xA = 3/4, xB = 21/8, slope = -+sqrt3
xa, xb = sp.symbols('xa xb')
sol = sp.solve([2 - xa - 2*(xb - 2), (3 - sp.Rational(2, 3)*xa) - 2*(3 - sp.Rational(2, 3)*xb)], [xa, xb])
ok(sol == {xa: sp.Rational(3, 4), xb: sp.Rational(21, 8)}, 'E01(2) linear system gives xA=3/4, xB=21/8')
for sg in (1, -1):
    A_ = sp.Matrix([sp.Rational(3, 4), sg*5*sp.sqrt(3)/4]); F_ = sp.Matrix([2, 0]); B_ = F_ + (F_ - A_)/2
    on = lambda P: sp.simplify(P[0]**2/9 + P[1]**2/5 - 1) == 0
    ok(on(A_) and on(B_), 'E01(2) A, B on the ellipse (sign %d)' % sg)
    ok(B_ == sp.Matrix([sp.Rational(21, 8), -sg*5*sp.sqrt(3)/8]), 'E01(2) B = (21/8, -+5sqrt3/8)')
    d = lambda P, Q: sp.sqrt((P[0]-Q[0])**2 + (P[1]-Q[1])**2)
    F1_ = sp.Matrix([-2, 0])
    ok(sp.simplify(d(A_, F_) - sp.Rational(5, 2)) == 0 and sp.simplify(d(B_, F_) - sp.Rational(5, 4)) == 0
       and sp.simplify(d(A_, F1_) + d(A_, F_) - 6) == 0 and sp.simplify(d(B_, F1_) + d(B_, F_) - 6) == 0,
       'E01(2) focal distances 5/2, 5/4 and sums 6')
    ok(sp.simplify((A_[1] - F_[1])/(A_[0] - F_[0]) + sg*sp.sqrt(3)) == 0, 'E01(2) slope = %s sqrt3' % ('-' if sg > 0 else '+'))
# E02: x^2/4+y^2/3=1, chord x = s y - 1, area = y_A - y_B' = 12t/(3t^2+1) <= 3, max at s=0
s_ = sp.symbols('s', real=True); Y = sp.symbols('Y')
quad = sp.expand(((s_*Y - 1)**2)/4 + Y**2/3 - 1)
ok(sp.expand(12*quad) == sp.expand((3*s_**2 + 4)*Y**2 - 6*s_*Y - 9), 'E02 substitution gives (3s^2+4)y^2-6sy-9=0')
r1, r2 = sp.solve((3*s_**2 + 4)*Y**2 - 6*s_*Y - 9, Y)
ok(sp.simplify((r1 - r2)**2 - 144*(s_**2 + 1)/(3*s_**2 + 4)**2) == 0, 'E02 (y1-y2)^2 = 144(s^2+1)/(3s^2+4)^2')
tt = sp.symbols('tt', positive=True)
ok(sp.factor(3*tt**2 + 1 - 4*tt) == (tt - 1)*(3*tt - 1), 'E02 3t^2+1-4t = (3t-1)(t-1)')
import math
best = max(12*math.sqrt(sv*sv + 1)/(3*sv*sv + 4) for sv in [i/100 for i in range(-500, 501)])
ok(abs(best - 3) < 1e-12, 'E02 sampled maximum 3 at s=0')
# direct trapezoid area check for a sample chord
for sv in (0.3, -0.7, 1.9):
    q = [complex(z).real for z in sp.Poly((3*sv**2 + 4)*Y**2 - 6*sv*Y - 9, Y).nroots()]
    yA, yBp = max(q), min(q)
    A_ = (sv*yA - 1, yA); B_ = (-(sv*yBp - 1), -yBp)
    pts = [(-1, 0), (1, 0), B_, A_]
    area = abs(sum(pts[i][0]*pts[(i+1) % 4][1] - pts[(i+1) % 4][0]*pts[i][1] for i in range(4)))/2
    par = abs((A_[0] + 1)*B_[1] - (B_[0] - 1)*A_[1]) < 1e-9
    ok(par and abs(area - (yA - yBp)) < 1e-9, 'E02 shoelace area of F1F2BA = yA - yB\' (s=%s)' % sv)
# Round 5 guided parts.
# T3(a): squaring PF1 = a + cx/a gives (a^2-c^2)x^2/a^2 + y^2 = a^2 - c^2, i.e. x^2/a^2 + y^2/b^2 = 1
lhs = sp.expand((x + c)**2 + y**2 - (a + c*x/a)**2)
ok(sp.simplify(lhs - (((a**2 - c**2)/a**2)*x**2 + y**2 - (a**2 - c**2))) == 0, 'T3(a) squared focal radius rearranges to the standard equation')
# T3(c): |x| <= a and a > c > 0 give a +- cx/a > 0 (sampled)
import random
random.seed(7)
for _ in range(200):
    av = random.uniform(0.5, 5); cv = random.uniform(0.01, av - 0.01); xv = random.uniform(-av, av)
    assert av + cv*xv/av > 0 and av - cv*xv/av > 0
ok(True, 'T3(c) a +- cx/a > 0 for |x| <= a (200 samples)')
# T4(a): AF = a - e(c + AF cos th)  =>  AF (1 + e cos th) = b^2/a
AF = sp.symbols('AF', positive=True)
A2, B2 = sp.symbols('A2 B2', positive=True)
C2 = sp.sqrt(A2**2 - B2**2); E2 = C2/A2
sol = sp.solve(sp.Eq(AF, A2 - E2*(C2 + AF*sp.cos(th))), AF)
ok(len(sol) == 1 and sp.simplify(sol[0] - B2**2/(A2*(1 + E2*sp.cos(th)))) == 0, 'T4(a) angle form of the focal radius')
# T4(b): t > 0 would give BF = AF, so B = A; t < 0 gives the angle theta + pi
ok(sp.simplify(sp.cos(th + sp.pi) + sp.cos(th)) == 0 and sp.simplify(sp.sin(th + sp.pi) + sp.sin(th)) == 0, 'T4(b) cos/sin(theta+pi) = -cos/-sin theta')
# T4(c): chord = (b^2/a)(1/(1+e cos) + 1/(1-e cos)) = 2b^2/(a(1-e^2 cos^2))
ex = sp.symbols('ex'); co = sp.symbols('co')
ok(sp.simplify(B2**2/A2*(1/(1 + ex*co) + 1/(1 - ex*co)) - 2*B2**2/(A2*(1 - ex**2*co**2))) == 0, 'T4(c) chord length formula')
ok(sp.simplify((C2**2/A2**2 + (B2**2/A2)**2/B2**2) - 1) == 0, 'T4(c) (c, b^2/a) lies on the ellipse (latus rectum 2b^2/a)')

# Round 6: P01 configuration exists, e.g. p = (10+5sqrt3)/6 (the other root of 36p^2-120p+25 is extraneous)
pp = sp.symbols('pp', positive=True)
ok(sp.expand(36*pp**2 - 120*pp + 25 - 36*(pp - (10 + 5*sp.sqrt(3))/6)*(pp - (10 - 5*sp.sqrt(3))/6)) == 0, 'P01 36p^2-120p+25 has roots (10±5sqrt3)/6')
pv = (10 + 5*sp.sqrt(3))/6
xA, xB = 2 - pv/2, 4 - pv/2
yA, yB = sp.sqrt(2*pv*xA), sp.sqrt(2*pv*xB)
ok(0 < pv < 4 and sp.N(xA) > 0 and sp.N(xB) > 0, 'P01 p=(10+5sqrt3)/6: both points in the first quadrant')
ok(abs(sp.N(sp.sqrt((xB - xA)**2 + (yB - yA)**2)) - 3) < 1e-12 and abs(sp.N((yB - yA)/(xB - xA)) - sp.N(sp.sqrt(5)/2)) < 1e-12, 'P01 AF=2, BF=4, AB=3 and slope sqrt5/2 at that p')
pw = (10 - 5*sp.sqrt(3))/6
ok(abs(sp.N(sp.sqrt(8*pw - pw**2) - sp.sqrt(4*pw - pw**2)) - sp.N(sp.sqrt(5))) > 1, 'P01 the root (10-5sqrt3)/6 does not satisfy AB=3')

print(n, 'checks passed')
