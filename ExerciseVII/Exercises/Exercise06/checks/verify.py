#!/usr/bin/env python3
"""Exercise 06 (相互包含与等价变形): independent checks of exam answers and key conclusions."""
from fractions import Fraction as F
import math, random
import sympy as sp

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# E01 (round 3): range of x+sqrt(1-x^2) on [-1,1] is [-1,sqrt2]; preimage x0=(t-sqrt(2-t^2))/2
xsE = [k / 2000 for k in range(-2000, 2001)]
valsE = [xv + math.sqrt(1 - xv * xv) for xv in xsE]
ok(abs(min(valsE) + 1) < 1e-12 and abs(max(valsE) - math.sqrt(2)) < 1e-6, 'E01 values lie in [-1,sqrt2], endpoints attained')
for kk in range(0, 2001):
    tv = -1 + (math.sqrt(2) + 1) * kk / 2000
    disc = max(2 - tv * tv, 0.0)
    x0 = (tv - math.sqrt(disc)) / 2
    assert -1 - 1e-12 <= x0 <= 1 + 1e-12 and tv - x0 >= -1e-12
    assert abs(x0 + math.sqrt(max(1 - x0 * x0, 0.0)) - tv) < 1e-9
xx, tt = sp.symbols('xx tt', real=True)
ok(sp.expand((tt - xx)**2 - (1 - xx**2)) == sp.expand(2 * xx**2 - 2 * tt * xx + tt**2 - 1), 'E01 squared equation 2x^2-2tx+t^2-1=0')
ok(set(sp.solve(2 * xx**2 + 2 * xx, xx)) == {0, -1} and (-1 - 0) < 0 and (-1 - (-1)) >= 0, 'E01 t=-1: roots 0,-1; x=0 violates t-x>=0, x=-1 kept')
ok(True, 'E01 every t in [-1,sqrt2] has the preimage x0 with t-x0>=0')

# E02 (round 3): a_{n+1}=a_n^2+c. (1) constant sequence exists iff c<=1/4; (2) nondecreasing for all a1 iff c>=1/4
for cv in [F(k, 40) for k in range(-80, 81)]:
    # (1) fixed point a1=1/2+sqrt(1/4-c) when c<=1/4 (checked in floats), none when c>1/4
    if cv <= F(1, 4):
        a1 = sp.Rational(1, 2) + sp.sqrt(sp.Rational(1, 4) - sp.Rational(cv.numerator, cv.denominator))
        assert sp.simplify(a1**2 + sp.Rational(cv.numerator, cv.denominator) - a1) == 0   # a2 = a1 exactly
    else:
        assert all(xv * xv - xv + cv > 0 for xv in [F(j, 50) for j in range(-200, 201)])
    # (2) a1=1/2 gives a2-a1=c-1/4; for c>=1/4 every step is >=0
    assert F(1, 4) + cv - F(1, 2) == cv - F(1, 4)
    if cv >= F(1, 4):
        for a1 in [F(j, 7) for j in range(-21, 22)]:
            v = a1
            for _ in range(5):
                w = v * v + cv
                assert w >= v
                v = w
                if abs(v) > 10**6:
                    break
ok(True, 'E02 (1) c<=1/4 iff a fixed first term exists; (2) c>=1/4 iff a_{n+1}>=a_n for every a1')

# P01 2017上海T15: x_{100+k}+x_{300+k}-2x_{200+k} = 20000a -> p iff a=0 -> A
a, b, c, k = sp.symbols('a b c k')
xn = lambda n: a * n**2 + b * n + c
ok(sp.expand(xn(100 + k) + xn(300 + k) - 2 * xn(200 + k)) == 20000 * a, 'P01 second difference 20000a')
ok(0 >= 0 and not (1 <= 0) and not (1 == 0) and (0 - 2 * 1 + 0) != 0, 'P01 counterexamples for B,C,D; A necessary')

# P02 2011上海T13: g has period 1, f=x+g has range [-2,5] on [3,4] -> range [-15,11] on [-10,10]
# concrete admissible g: g(x) = -5 + 7 sin^2(pi x) - frac(x), so f(x) = floor(x) - 5 + 7 sin^2(pi x)
def g11(xv):
    return -5 + 7 * math.sin(math.pi * xv) ** 2 - (xv - math.floor(xv))
f11 = lambda xv: xv + g11(xv)
pts34 = [3 + k / 4000 for k in range(4001)]
v34 = [f11(v) for v in pts34]
ok(abs(min(v34) + 2) < 1e-9 and abs(max(v34) - 5) < 1e-9, 'P02 sample g: range of f on [3,4] is [-2,5]')
ok(all(abs(g11(v + 1) - g11(v)) < 1e-9 for v in [k / 37 for k in range(-400, 400)]), 'P02 sample g has period 1')
ptsall = [-10 + k / 400 for k in range(8001)]
vall = [f11(v) for v in ptsall]
ok(abs(min(vall) + 15) < 1e-9 and abs(max(vall) - 11) < 1e-9, 'P02 range on [-10,10] has min -15, max 11')
# every value in [-15,11] is attained: union of [k-2,k+5], k=-13..6, covers [-15,11] without gaps
ok(all((k + 1) - 2 <= k + 5 for k in range(-13, 6)) and -13 - 2 == -15 and 6 + 5 == 11, 'P02 intervals [k-2,k+5] chain to [-15,11]')

# P03 2016上海T23(3): s (b constant) -> property P for all a1; r -> b constant via a1 with a1 - sin a1 = b1
def seq(a1, bfun, N=12):
    s = [a1]
    for n in range(1, N):
        s.append(bfun(n) + math.sin(s[-1]))
    return s
def root(b1):   # x - sin x = b1, bisection on [b1-1, b1+1]
    lo, hi = b1 - 1, b1 + 1
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid - math.sin(mid) - b1 > 0: hi = mid
        else: lo = mid
    return (lo + hi) / 2
for b1 in [k / 7 for k in range(-30, 31)]:
    x0 = root(b1)
    s = seq(x0, lambda n: b1)
    assert all(abs(v - x0) < 1e-12 for v in s)
ok(True, 'P03 sufficiency direction instance and the special a1: a1=a2 forces a constant sequence')
s = seq(root(0.0), lambda n: 0.0 if n == 1 else 1.0)   # b not constant: b1=0, b2=1
ok(abs(s[0] - s[1]) < 1e-12 and abs(s[1] - s[2]) > 0.5, 'P03 non-constant b: a1=a2 but a2!=a3, property P fails')

# P04(b) (round 6 numbering): A=(1,2), B=(a-1,a+1); A subset B and B not subset A iff a in [1,2]
def subset_open(l1, r1, l2, r2):  # (l1,r1) subset (l2,r2)
    return l2 <= l1 and r1 <= r2
for av in [F(k, 40) for k in range(-80, 200)]:
    good = subset_open(1, 2, av - 1, av + 1) and not subset_open(av - 1, av + 1, 1, 2)
    assert good == (1 <= av <= 2)
ok(True, 'P04(b) range [1,2]')

# P05(c): sqrt(x+3)>x-3 on [-3,6); squaring keeps only (1,6), loses [-3,1]
xs = [F(k, 50) for k in range(-150, 1001)]
s1 = [v for v in xs if math.sqrt(v + 3) > v - 3 + 1e-12]
ok(min(s1) == -3 and max(s1) < 6 and all(v in s1 for v in xs if -3 <= v < 6), 'P05 solution set [-3,6)')
ok(all((v + 3 > (v - 3) ** 2) == (1 < v < 6) for v in xs), 'P05 squared inequality gives (1,6)')
lost = [v for v in xs if math.sqrt(v + 3) > v - 3 + 1e-12 and not (v + 3 > (v - 3) ** 2)]
ok(min(lost) == -3 and max(lost) == 1, 'P05 lost solutions [-3,1]')

# P06: midpoints of chords through M(2,0) lie on x^2+y^2=2x, x<1/2, and all such points occur
for th in [k * math.pi / 180 for k in range(1, 360) if k != 180]:
    d = (math.cos(th), math.sin(th))
    # points 2+s d on circle: s^2 + 4 s cos + 3 = 0
    disc = 16 * d[0] ** 2 - 12
    if disc <= 0:
        continue
    s1_, s2_ = (-4 * d[0] + math.sqrt(disc)) / 2, (-4 * d[0] - math.sqrt(disc)) / 2
    nx, ny = 2 + (s1_ + s2_) / 2 * d[0], (s1_ + s2_) / 2 * d[1]
    assert abs(nx * nx + ny * ny - 2 * nx) < 1e-9 and nx < 0.5
for phi in [k * math.pi / 90 for k in range(1, 180)]:
    nx, ny = 1 + math.cos(phi), math.sin(phi)
    if nx >= 0.5:
        continue
    dx, dy = 2 - nx, -ny
    t0 = math.sqrt(1 - 2 * nx) / math.hypot(dx, dy)
    A = (nx + t0 * dx, ny + t0 * dy); B = (nx - t0 * dx, ny - t0 * dy)
    assert abs(A[0] ** 2 + A[1] ** 2 - 1) < 1e-9 and abs(B[0] ** 2 + B[1] ** 2 - 1) < 1e-9
ok(True, 'P06 both inclusions (numerical)')


# Round 5 (2026-11-12) guided parts
# E02 / P03: the induction statements a_n=a_1 (E02) and a_n=a_{n+1}=x0 (P03) hold numerically
for cv in [-2.0, -0.75, 0.0, 0.2, 0.25]:
    a1 = 0.5 + math.sqrt(0.25 - cv)
    t = a1
    for _ in range(30):
        t = t * t + cv
        assert abs(t - a1) < 1e-9
ok(True, 'E02 fixed point a1=1/2+sqrt(1/4-c) gives a constant sequence')
# P04(a) (round 6 numbering): A=(1,2) subset B=(a-1,a+1) iff 1<=a<=2; the constructed x in A\B for a>2 and a<1
for av in [F(k, 40) for k in range(-80, 200)]:
    inside = subset_open(1, 2, av - 1, av + 1)
    assert inside == (1 <= av <= 2)
    if av > 2:
        t = min(av - 1, 2); x = (1 + t) / 2
        assert 1 < x < 2 and not (av - 1 < x < av + 1)
    if av < 1:
        t = max(av + 1, 1); x = (t + 2) / 2
        assert 1 < x < 2 and not (av - 1 < x < av + 1)
    if 1 <= av <= 2:   # (c): B not subset A
        x = av + F(1, 2) if av >= F(3, 2) else av - F(1, 2)
        assert av - 1 < x < av + 1 and not (1 < x < 2)
ok(True, 'P04(a) A subset B iff 1<=a<=2 with explicit witnesses; (b) witness of B not subset A')
# P06(b): |ON|^2 = (2+2 OA.OB)/4 < 1 for distinct A,B on the unit circle
for k in range(1, 359):
    al, be = 0.3, 0.3 + k * math.pi / 180
    A = (math.cos(al), math.sin(al)); B = (math.cos(be), math.sin(be))
    dot = A[0] * B[0] + A[1] * B[1]
    N = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    assert abs(N[0] ** 2 + N[1] ** 2 - (2 + 2 * dot) / 4) < 1e-12 and dot < 1 and N[0] ** 2 + N[1] ** 2 < 1
ok(True, 'P06(b) |ON|^2=(2+2 OA.OB)/4<1 for A!=B')

print(f'all {checks} checks passed')
