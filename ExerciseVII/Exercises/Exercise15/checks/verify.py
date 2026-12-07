#!/usr/bin/env python3
"""Independent checks for Exercise 15 (导数、切线与牛顿迭代). Run: python3 checks/verify.py"""
from fractions import Fraction as F
import math
import random
import sympy as sp
PASSED = 0
def check(c, m):
    global PASSED
    assert c, m
    PASSED += 1

x, t, a, b = sp.symbols('x t a b', real=True)
# Example 1: tangents to y = x^4 - 2x^2 through P(0, b).
s_, t_ = sp.symbols('s t', real=True)
fq = x**4 - 2*x**2
check(sp.expand(sp.cancel((fq - fq.subs(x, t_))/(x - t_)) - (x**3 + x**2*t_ + x*t_**2 + t_**3 - 2*(x + t_))) == 0, "E1 difference quotient")
k = lambda u: 4*u**3 - 4*u
m = lambda u: -3*u**4 + 2*u**2
tang = fq.subs(x, t_) + k(t_)*(x - t_)
check(sp.expand(tang - (k(t_)*x + m(t_))) == 0, "E1 tangent line")
check(sp.factor(k(s_) - k(t_)) == sp.factor(4*(s_ - t_)*(s_**2 + s_*t_ + t_**2 - 1)), "E1 equal slopes")
check(sp.expand(m(s_) - m(t_) - (s_**2 - t_**2)*(2 - 3*s_**2 - 3*t_**2)) == 0, "E1 equal intercepts")
sols = sp.solve([s_**2 + s_*t_ + t_**2 - 1, (s_**2 - t_**2)*(3*s_**2 + 3*t_**2 - 2)], [s_, t_], dict=True)
pairs = {(d[s_], d[t_]) for d in sols if d[s_] != d[t_] and d[s_].is_real and d[t_].is_real}
check(pairs == {(1, -1), (-1, 1)}, "E1 only double tangent at t = +-1")
def count_tangents(bv):
    roots = sp.Poly(3*t_**4 - 2*t_**2 + bv, t_).real_roots()
    lines = {(k(r), m(r)) for r in set(roots)}
    return len({(round(float(kk), 9), round(float(mm), 9)) for kk, mm in lines})
expected = {F(1, 2): 0, F(1, 3): 2, F(1, 5): 4, F(0): 3, F(-1, 2): 2, F(-1): 1, F(-3): 2}
for bv, e in expected.items():
    check(count_tangents(sp.Rational(bv.numerator, bv.denominator)) == e, f"E1 count b={bv}")

# Example 2: Newton iteration for the cube root of 2, x_1 = 3/2.
cs = sp.symbols('c', positive=True)
xn = sp.symbols('xn', positive=True)
check(sp.expand(2*xn**3 - 3*cs*xn**2 + cs**3 - (xn - cs)**2*(2*xn + cs)) == 0, "E2 factorization")
check(sp.simplify((xn - (xn**3 - 2)/(3*xn**2)) - (2*xn**3 + 2)/(3*xn**2)) == 0, "E2 Newton step")
check(F(1) < 2 < F(27, 8), "E2 1 < c < 3/2")
c = 2**(1/3)
xv = 1.5
for n in range(1, 6):
    nx = (2*xv**3 + 2)/(3*xv**2)
    check(c < nx < xv or abs(nx - c) < 1e-15, f"E2 monotone n={n}")
    check(nx - c <= (xv - c)**2 + 1e-16, f"E2 squared error n={n}")
    xv = nx
xe = F(3, 2)
for n in range(1, 5):          # exact: x_n > c  <=>  x_n^3 > 2
    nxt = (2*xe**3 + 2)/(3*xe**2)
    check(nxt**3 > 2 and nxt < xe, f"E2 exact n={n}")
    xe = nxt

# Task 1 (2024 Huangpu II T21(2)): g = tan x - x + a.
g = sp.tan(x) - x + a
gp = sp.diff(g, x)
check(sp.simplify(gp - sp.tan(x)**2) == 0, "T1 g' = tan^2")
# g1 = g cos x = sin x - (x - a) cos x takes -1 and 1 at -pi/2, pi/2.
g1 = sp.sin(x) - (x - a)*sp.cos(x)
check(sp.simplify(g1 - sp.expand_trig(g*sp.cos(x))) == 0, "T1 g1 = g cos x")
check(sp.simplify(g1.subs(x, -sp.pi/2)) == -1 and sp.simplify(g1.subs(x, sp.pi/2)) == 1, "T1 endpoint values")
# intercept c(x) = g - x g'; c(x) - c(-x) = (sin 2x - 2x)/cos^2 x.
c = g - x*gp
diff = sp.simplify(c - c.subs(x, -x) - (sp.sin(2*x) - 2*x)/sp.cos(x)**2)
check(diff == 0, "T1 intercept identity")
for k in range(1, 400):
    u = k*(math.pi/2)/400
    check(math.sin(u) < u and math.tan(u) > u, "T1 sin u < u < tan u on (0, pi/2)")
    xx = k*(math.pi/4)/400
    check(math.sin(2*xx) - 2*xx < 0, "T1 sin 2x < 2x")
# strict increase and a unique zero (numerical scan) for several a
for av in (-5, -1.3, 0, 0.7, 4):
    xs = [-math.pi/2 + (k + 0.5)*math.pi/2000 for k in range(2000)]
    vals = [math.tan(z) - z + av for z in xs]
    check(all(vals[i] < vals[i+1] for i in range(len(vals)-1)), f"T1 increasing a={av}")
    check(sum(1 for i in range(len(vals)-1) if vals[i] < 0 <= vals[i+1]) == 1, f"T1 one sign change a={av}")

# Task 2 (2024 Pudong II T21(2)(3)): Newton (N) sequences.
# (a) f = x^2 - 4, x0 = 3.
xn = F(3)
r0 = (xn + 2)/(xn - 2)
check(r0 == 5, "T2(a) a_0 = log_3 5")
for n in range(1, 7):
    nxt = xn - (xn**2 - 4)/(2*xn)
    check(nxt == (xn**2 + 4)/(2*xn) and nxt > 2, f"T2(a) step n={n}")
    check(nxt - 2 == (xn - 2)**2/(2*xn) and nxt + 2 == (xn + 2)**2/(2*xn), "T2(a) error identities")
    check((nxt + 2)/(nxt - 2) == ((xn + 2)/(xn - 2))**2, "T2(a) ratio squares")
    check((nxt + 2)/(nxt - 2) == F(5)**(2**n), f"T2(a) a_n = 2^n log_3 5, n={n}")
    xn = nxt
# (b) f = x/(a + x^2).
f = x/(a + x**2)
fp = sp.diff(f, x)
check(sp.simplify(fp - (a - x**2)/(a + x**2)**2) == 0, "T2(b) derivative")
N = sp.simplify(x - f/fp)
check(sp.simplify(N + 2*x**3/(a - x**2)) == 0, "T2(b) Newton map")
ap = sp.symbols('ap', positive=True)
xp = sp.sqrt(ap/3)
check(sp.simplify(N.subs({a: ap, x: xp}) + xp) == 0, "T2(b) period 2 at sqrt(a/3)")
check(sp.simplify(N.subs({a: ap, x: -xp}) - xp) == 0, "T2(b) period 2 at -sqrt(a/3)")
def newton(av, xv, steps):
    seq = [xv]
    for _ in range(steps):
        z = seq[-1]
        if av + z*z == 0 or av - z*z == 0:
            break
        seq.append(-2*z**3/(av - z*z))
    return seq
random.seed(15)
for _ in range(300):
    av = F(random.choice([-1, 1])*random.randint(1, 40), random.randint(1, 7))
    xv = F(random.randint(-60, 60), random.randint(1, 9))
    if xv == 0 or 3*xv*xv == av or av + xv*xv == 0:
        continue
    seq = newton(av, xv, 8)
    mags = [abs(z) for z in seq]
    monotone = all(mags[i] < mags[i+1] for i in range(len(mags)-1)) or \
        all(mags[i] > mags[i+1] for i in range(len(mags)-1))
    check(monotone, "T2(b) |x_n| strictly monotone off x^2 = a/3")
    check(all(seq[k] != seq[0] for k in range(1, len(seq))), "T2(b) not periodic")
    if av > 0:
        check((xv*xv < av/3) == (mags[1] < mags[0] if len(mags) > 1 else True), "T2(b) contraction iff x^2 < a/3")

# Task 3 (2023 Pudong II T21(2)(3)): k-degree points.
G = sp.sin(t) - t*sp.cos(t) - sp.pi
check(sp.simplify(sp.diff(G, t) - t*sp.sin(t)) == 0, "T3(a) G' = t sin t")
check(sp.simplify(G.subs(t, sp.pi)) == 0, "T3(a) G(pi) = 0")
for k in range(1, 1000):
    tv = k*math.pi/1000
    check(math.sin(tv) - tv*math.cos(tv) - math.pi < 0, "T3(a) G < 0 on (0, pi)")
# (b) tangent of y = x^3 - x at t: y = (3t^2 - 1) x - 2 t^3.
tang = (3*t**2 - 1)*(x - t) + t**3 - t
check(sp.expand(tang - ((3*t**2 - 1)*x - 2*t**3)) == 0, "T3(b) tangent")
phi = 2*t**3 - 3*a*t**2 + a + b
check(sp.expand(phi - (b - tang.subs(x, a))) == 0, "T3(b) phi")
check(sp.expand(phi.subs(b, -a) - t**2*(2*t - 3*a)) == 0, "T3(b) factor b = -a")
check(sp.expand(phi.subs(b, a**3 - a) - (t - a)**2*(2*t + a)) == 0, "T3(b) factor b = a^3 - a")
check(sp.expand(sp.diff(phi, t) - 6*t*(t - a)) == 0, "T3(b) phi'")
def tangents(av, bv):
    roots = sp.Poly(2*t**3 - 3*av*t**2 + av + bv, t).real_roots()
    return len(set(roots))
for av in [F(-3), F(-1), F(-1, 2), F(0), F(1, 3), F(1), F(2)]:
    for bv in [F(k, 4) for k in range(-40, 41)]:
        expected = av != 0 and (bv == -av or bv == av**3 - av)
        check((tangents(av, bv) == 2) == expected, f"T3(b) a={av} b={bv}")
# distinct tangency points give distinct tangent lines
for t1 in range(-5, 6):
    for t2 in range(-5, 6):
        if t1 != t2:
            check((3*t1*t1 - 1, -2*t1**3) != (3*t2*t2 - 1, -2*t2**3), "T3(b) distinct tangents")

# Task 4: product rule sample.
f1, g1p = x**3 - 2*x, x**2 + 5
check(sp.expand(sp.diff(f1*g1p, x) - (sp.diff(f1, x)*g1p + f1*sp.diff(g1p, x))) == 0, "T4 product")

# Task 4 (round 5): difference-quotient identities used in the guided parts.
X0, Xs = sp.symbols('x0 xs', real=True)
fx, gx = sp.Function('f'), sp.Function('g')
u_ = (fx(Xs) - fx(X0))/(Xs - X0)
v_ = (gx(Xs) - gx(X0))/(Xs - X0)
check(sp.simplify(fx(X0) + (Xs - X0)*u_ - fx(Xs)) == 0, "T4(b) f(x) = f(x0) + (x - x0) u(x)")
check(sp.simplify((fx(Xs)*gx(Xs) - fx(X0)*gx(X0))/(Xs - X0) - (u_*gx(Xs) + fx(X0)*v_)) == 0,
      "T4(c) product quotient decomposition")
for n in range(1, 9):
    q = sp.cancel((Xs**n - X0**n)/(Xs - X0))
    check(sp.expand(q.subs(Xs, X0) - n*X0**(n-1)) == 0, f"T4(c) x^{n} quotient at x0")
# (a) the point x0 + t(y - x0) with 0 < t <= 1 lies between x0 and y and is closer than delta
for (x0v, yv, dl) in [(F(0), F(1), F(1, 10)), (F(2), F(-3), F(1, 7)), (F(-1), F(5), F(10))]:
    tv = min(F(1), dl/(2*abs(yv - x0v)))
    xv = x0v + tv*(yv - x0v)
    check(0 < abs(xv - x0v) < dl and min(x0v, yv) <= xv <= max(x0v, yv), "T4(a) chosen point")

# Task 5 (round 5): bisection invariant f(a_n) >= f(b_n) is kept for any rule outcome (sampled).
random.seed(55)
for _ in range(200):
    cs = [random.uniform(-3, 3) for _ in range(5)]
    fn = lambda z: sum(cc*z**k for k, cc in enumerate(cs))
    lo, hi = -1.0, 1.0
    if fn(lo) < fn(hi):
        continue
    for _ in range(30):
        mid = (lo + hi)/2
        if fn(lo) >= fn(mid):
            hi = mid
        else:
            lo = mid
        check(fn(lo) >= fn(hi) - 1e-12, "T5(b) invariant f(a_n) >= f(b_n)")

# Task 5: -1/x counterexample in the comment.
check(-1/F(-1) > -1/F(1), "T5 comment counterexample")


# Round 6 (2026-11-12): derivative of x^n by the product rule, starting at n = 2.
xx, x0 = sp.symbols('xx x0')
def dq(expr):
    return sp.cancel((expr - expr.subs(xx, x0))/(xx - x0)).subs(xx, x0)
check(sp.simplify(dq(xx) - 1) == 0, "R6 (x)' = 1")
for n in range(2, 9):
    check(sp.simplify(dq(xx**n) - n*x0**(n-1)) == 0, f"R6 (x^{n})' = n x^(n-1)")
    # product rule step: (x * x^n)' = 1*x^n + x*(n x^(n-1))
    check(sp.simplify(dq(xx**(n+1)) - (x0**n + x0*n*x0**(n-1))) == 0, f"R6 product step n={n}")
# Task 3(a): G(t) = sin t - t cos t - pi is negative on (0, pi), G(pi) = 0.
for k in range(1, 400):
    t = math.pi*k/400
    check(math.sin(t) - t*math.cos(t) - math.pi < 0, "R6 T3(a) G < 0")
check(abs(math.sin(math.pi) - math.pi*math.cos(math.pi) - math.pi) < 1e-12, "R6 T3(a) G(pi) = 0")

print(f"Exercise 15: all {PASSED} checks passed.")
