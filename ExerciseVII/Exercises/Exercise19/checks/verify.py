#!/usr/bin/env python3
"""Exercise 19 checks: exam answers and key conclusions (sympy)."""
import sympy as sp, math
n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1
    print('ok', m)
x, y, k, m = sp.symbols('x y k m', real=True)

# P01 2026天津卷T15 (statements ①-⑤ as in the original paper): y^2=2x; chord through (y1^2/2,y1),(y2^2/2,y2) meets x-axis at -y1y2/2; answer ②④
y1, y2 = sp.symbols('y1 y2', real=True)
line = 2*x - (y1 + y2)*y + y1*y2
ok(sp.simplify(line.subs({x: y1**2/2, y: y1})) == 0 and sp.simplify(line.subs({x: y2**2/2, y: y2})) == 0, 'P01 chord equation')
ok(sp.solve(line.subs(y, 0), x) == [-y1*y2/2], 'P01 x-intercept -y1y2/2')
import random, itertools
from fractions import Fraction as Fr
random.seed(3)
def xint(u, v): return -Fr(u)*Fr(v)/2
def area(P, Q, R): return abs((Q[0]-P[0])*(R[1]-P[1]) - (R[0]-P[0])*(Q[1]-P[1]))/2
cnt = 0
for _ in range(300):
    yA, yB, yC = [Fr(random.choice([i for i in range(-9, 10) if i]), random.randint(1, 4)) for _ in range(3)]
    yD = yA*yB/yC
    if len({yA, yB, yC, yD}) < 4: continue
    p, mx, nx = xint(yA, yB), xint(yA, yC), xint(yB, yD)
    assert xint(yC, yD) == p                       # ② and P well defined
    assert abs(yA - yC)*abs(p) == abs(yB - yD)*abs(mx)   # ④
    assert abs(mx)*abs(nx) == p*p                  # |OM||ON| = |OP|^2 (so ③ fails unless P=O)
    A = (yA*yA/2, yA); B = (yB*yB/2, yB); C = (yC*yC/2, yC); D = (yD*yD/2, yD)
    r = area(A, C, (p, 0))/area(B, D, (p, 0))
    assert r == abs(mx)/abs(nx)                    # ⑤ ratio is |OM|/|ON|
    cnt += 1
ok(cnt > 100, 'P01 ② ④ hold, |OM||ON|=|OP|^2, area ratio = |OM|/|ON| (%d random configurations)' % cnt)
yA, yB, yC, yD = 1, 2, -1, -2
ok(xint(yA, yB) == -1 and xint(yA, yC) == Fr(1, 2) and xint(yB, yD) == 2, 'P01 example: P(-1,0), M(1/2,0)=focus, N(2,0)')
ok(yA*yB == 2, 'P01 ① false in the example')
ok(Fr(1, 2)*2 != 2*1, 'P01 ③ false in the example')
A = (Fr(1, 2), 1); B = (2, 2); C = (Fr(1, 2), -1); D = (2, -2); P = (-1, 0)
ok(area(A, C, P) == Fr(3, 2) and area(B, D, P) == 6 and Fr(1, 4) != Fr(1, 16), 'P01 ⑤ false in the example (ratio 1/4, not 1/16)')

# P02 2018全国Ⅰ卷理T19(2): x^2/2+y^2=1, F(1,0), M(2,0): k_MA + k_MB = 0
X1, X2 = sp.symbols('X1 X2')
kq = sp.symbols('kq', real=True, nonzero=True)
quad = sp.expand(2*(x**2/2 + (kq*(x - 1))**2 - 1))
ok(sp.simplify(quad - ((2*kq**2 + 1)*x**2 - 4*kq**2*x + 2*kq**2 - 2)) == 0, 'P02 substitution')
S_, P_ = 4*kq**2/(2*kq**2 + 1), (2*kq**2 - 2)/(2*kq**2 + 1)
ok(sp.simplify(2*P_ - 3*S_ + 4) == 0, 'P02 2x1x2 - 3(x1+x2) + 4 = 0')
for kv in [0.2, 1.0, -2.5, 7.0]:
    xs = [complex(r).real for r in sp.Poly(quad.subs(kq, kv), x).nroots()]
    ks = [kv*(xx - 1)/(xx - 2) for xx in xs]
    ok(abs(ks[0] + ks[1]) < 1e-9 and all(xx < 2 for xx in xs), 'P02 k_MA + k_MB = 0, k=%s' % kv)

# Task 3 identity
a, b, x0, y0 = sp.symbols('a b x0 y0', positive=True)
expr = (x - x0)**2/a**2 + (y - y0)**2/b**2 - ((x**2/a**2 + y**2/b**2) - 2*(x0*x/a**2 + y0*y/b**2) + (x0**2/a**2 + y0**2/b**2))
ok(sp.expand(expr) == 0, 'T3 square-sum identity')
ok(sp.solve((x**2/4 + y**2/3 - 1).subs(x, 1), y) == [-sp.Rational(3, 2), sp.Rational(3, 2)], 'T3 comment: polar x=1 of (4,0) meets ellipse twice')

# Task 4(b): P(4,t), chord x + t y/3 = 1 through F(1,0), perpendicular to FP
t = sp.symbols('t', real=True)
ok(sp.Matrix([3, t]).dot(sp.Matrix([-t/3, 1])) == 0, 'T4(b) FP ⊥ T1T2')
# numeric: tangent points from P(4,2)
T = sp.solve([x**2/4 + y**2/3 - 1, x + 2*y/3 - 1], [x, y], dict=True)
ok(len(T) == 2 and all(abs(sp.N(4*s[x]/4 + 2*s[y]/3 - 1)) < 1e-12 for s in T), 'T4 tangent at T_i passes P(4,2)')

# Task 5: fixed point (6/5,0) for x^2/4+y^2=1 right-angle chords at A2(2,0)
for kk in [0.5, 1.7, -3.0]:
    pts = []
    for kv in [kk, -1/kk]:
        xs = [r for r in sp.solve(x**2/4 + (kv*(x-2))**2 - 1, x) if abs(sp.N(r) - 2) > 1e-9]
        pts.append((sp.N(xs[0]), sp.N(kv*(xs[0]-2))))
    (x1, y1), (x2, y2) = pts
    ok(abs((y2-y1)*(sp.Rational(6, 5)-x1) - (0-y1)*(x2-x1)) < 1e-9, 'T5(c) MN through (6/5,0), k=%s' % kk)
mm_ = sp.symbols('mm')
ok(sp.simplify(2*(mm_*4 + 1)/(mm_*4 - 1)).subs(mm_, -1) == sp.Rational(6, 5), 'T5 formula gives 6/5 at m=-1')

# E01 例1: parabola y^2=2px, line x=ty+m through Q(m,0), P(-m,0): k_PA + k_PB = 0
pp, mq = sp.symbols('pp mq', positive=True)
tt, Y = sp.symbols('tt Y', real=True)
quadE1 = sp.expand((tt*Y + mq)*2*pp - Y**2)
ok(sp.expand(-quadE1 - (Y**2 - 2*pp*tt*Y - 2*pp*mq)) == 0, 'E01 substitution y^2-2pty-2pm=0')
ok(sp.expand(2*tt*(-2*pp*mq) + 2*mq*(2*pp*tt)) == 0, 'E01 numerator 2t y1y2 + 2m(y1+y2) = 0 after Vieta')
for (pv, mv, tv) in [(1, 1, 0.5), (2, 0.7, -1.3), (0.5, 3, 0), (3, 2, 2.2)]:
    ys = [complex(r).real for r in sp.Poly(Y**2 - 2*pv*tv*Y - 2*pv*mv, Y).nroots()]
    ks = [yy/((yy*yy/(2*pv)) + mv) for yy in ys]
    ok(abs(ks[0] + ks[1]) < 1e-12, 'E01 numeric k_PA + k_PB = 0 (p,m,t)=%s' % ((pv, mv, tv),))
ok((sp.Rational(1, 2), 1) == (sp.Rational(1, 2), sp.Rational(2, 3)*(sp.Rational(1, 2) + 1)), "E01 figure: B'(1/2,1) on PA for p=1,m=1,t=1/2")

# E02 例2: x^2/4+y^2=1, B(0,1), k_BM + k_BN = 2  =>  line through (-1,-1)
kk, mm2, X = sp.symbols('kk mm2 X', real=True)
quadE2 = sp.expand(4*(X**2/4 + (kk*X + mm2)**2 - 1))
ok(sp.expand(quadE2 - ((4*kk**2 + 1)*X**2 + 8*kk*mm2*X + 4*mm2**2 - 4)) == 0, 'E02 substitution')
S2, P2 = -8*kk*mm2/(4*kk**2 + 1), (4*mm2**2 - 4)/(4*kk**2 + 1)
ok(sp.simplify(2*kk + (mm2 - 1)*S2/P2 - 2*kk/(mm2 + 1)) == 0, 'E02 k_BM + k_BN = 2k/(m+1)')
for kv in [0.5, -1, 3, -0.2]:
    mv = kv - 1
    xs = [complex(r).real for r in sp.Poly(quadE2.subs({kk: kv, mm2: mv}), X).nroots()]
    if len(xs) == 2 and abs(xs[0] - xs[1]) > 1e-9:
        sl = sum((kv*xx + mv - 1)/xx for xx in xs)
        ok(abs(sl - 2) < 1e-9, 'E02 numeric line through (-1,-1), k=%s gives slope sum 2' % kv)
v = sp.sqrt(3)/2
ok(sp.simplify((v - 1)/(-1) + (-v - 1)/(-1)) == 2, 'E02 vertical line x=-1 gives slope sum 2')
ok(sp.solve([X**2/4 + (sp.Rational(3, 2)*X + 1)**2 - 1], [X]) and
   (sp.Rational(-6, 5)**2/4 + sp.Rational(-4, 5)**2 == 1) and sp.Rational(-4, 5) == -sp.Rational(-6, 5) - 2,
   'E02 analysis: N(-6/5,-4/5), line y=-x-2 meets x=-1 at (-1,-1)')

# P02 with x=ty+1 (teacher answer): (t^2+2)y^2+2ty-1=0, 2t y1y2 - (y1+y2) = 0
ok(sp.expand(2*((tt*Y + 1)**2/2 + Y**2 - 1) - ((tt**2 + 2)*Y**2 + 2*tt*Y - 1)) == 0, 'P02 x=ty+1 substitution')
ok(sp.simplify(2*tt*(-1/(tt**2 + 2)) - (-2*tt/(tt**2 + 2))) == 0, 'P02 2t y1y2 - (y1+y2) = 0')
# Round 5 guided parts.
A_, B_ = sp.symbols('a b', positive=True)
x0, y0, u, v, tt = sp.symbols('x0 y0 u v tt', real=True)
s_ = u**2/A_**2 + v**2/B_**2; w_ = x0*u/A_**2 + y0*v/B_**2
# T3(b): point (x0+tu, y0+tv) on C  <=>  t(st+2w) = 0, given x0^2/a^2+y0^2/b^2 = 1
lhs = (x0 + tt*u)**2/A_**2 + (y0 + tt*v)**2/B_**2 - 1
ok(sp.simplify(sp.expand(lhs - (x0**2/A_**2 + y0**2/B_**2 - 1)) - tt*(s_*tt + 2*w_)) == 0, 'T3(b) substitution gives t(st+2w)')
# T3(b): (x0+u, y0+v) satisfies the polar equation iff w = 0 (given P on C)
ok(sp.simplify(x0*(x0+u)/A_**2 + y0*(y0+v)/B_**2 - (x0**2/A_**2 + y0**2/B_**2) - w_) == 0, 'T3(b) P+(u,v) on the polar iff w=0')
# T4(a): the two polar conditions are the same equation
x1_, y1_ = sp.symbols('x1_ y1_', real=True)
ok(sp.simplify((x0*x1_/A_**2 + y0*y1_/B_**2) - (x1_*x0/A_**2 + y1_*y0/B_**2)) == 0, 'T4(a) polar reciprocity')
# T5(a): homogenised equation; divide by u^2 gives the quadratic in k = y/u
p_, q_, U, Y = sp.symbols('p q U Y', real=True)
ell = (U + A_)**2/A_**2 + Y**2/B_**2 - 1
ok(sp.expand(ell - (U**2/A_**2 + 2*U/A_ + Y**2/B_**2)) == 0, 'T5(a) ellipse in u = x - a')
hom = U**2/A_**2 + 2*U*(p_*U + q_*Y)/A_ + Y**2/B_**2
kk = sp.symbols('kk')
ok(sp.simplify(hom.subs(Y, kk*U)/U**2 - (kk**2/B_**2 + 2*q_*kk/A_ + 1/A_**2 + 2*p_/A_)) == 0, 'T5(a) quadratic in the slope')
# T5(b): product of roots m = b^2(1/a^2 + 2p/a)  =>  p = (m a^2 - b^2)/(2ab^2), fixed point a + 1/p
mm = sp.symbols('mm', real=True)
pp = (mm*A_**2 - B_**2)/(2*A_*B_**2)
ok(sp.simplify(B_**2*(1/A_**2 + 2*pp/A_) - mm) == 0, 'T5(b) p from the product of roots')
ok(sp.simplify(A_ + 1/pp - A_*(mm*A_**2 + B_**2)/(mm*A_**2 - B_**2)) == 0, 'T5(b) fixed point a + 1/p')

print(n, 'checks passed')
