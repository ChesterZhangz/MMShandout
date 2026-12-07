#!/usr/bin/env python3
"""Independent checks for Exercise 12 (连续与零点存在定理). Run: python3 checks/verify.py"""
from fractions import Fraction as F
import math
PASSED = 0
def check(c, m):
    global PASSED
    assert c, m
    PASSED += 1

# Example 1: f_n(x) = x^n + x - 1 has a unique positive zero x_n in (1/2, 1), x_n < x_{n+1}.
def root(n):
    lo, hi = 0.5, 1.0
    for _ in range(80):
        mid = (lo + hi)/2
        if mid**n + mid - 1 < 0: lo = mid
        else: hi = mid
    return lo
prev = None
for n in range(2, 60):
    check(F(1, 2**n) - F(1, 2) < 0, "E1 f_n(1/2) < 0")
    xn = root(n)
    check(0.5 < xn < 1, "E1 location")
    check(xn**(n+1) + xn - 1 < 0, "E1 f_{n+1}(x_n) < 0")
    # x_n^{n+1} + x_n - 1 = x_n^n (x_n - 1) using x_n^n = 1 - x_n
    check(abs((xn**(n+1) + xn - 1) - xn**n*(xn - 1)) < 1e-12, "E1 identity")
    if prev is not None:
        check(prev < xn, "E1 increasing")
    prev = xn
# strict monotonicity on a grid
for n in range(2, 8):
    g = [F(k, 10)**n + F(k, 10) - 1 for k in range(1, 40)]
    check(all(g[i] < g[i+1] for i in range(len(g)-1)), "E1 increasing on grid")

# Example 2: F(x) = x^2 + 1/x^2 + a(x + 1/x) - 1, x > 0: 2 zeros if a < -1/2, 1 if a = -1/2, 0 if a > -1/2.
def zeros_F(a):
    # exact: t0 = positive root of t^2 + a t - 3; zeros are positive roots of x^2 - t0 x + 1
    t0 = (-a + math.sqrt(a*a + 12))/2
    if t0 > 2 + 1e-12: return 2
    if abs(t0 - 2) <= 1e-12: return 1
    return 0
for k in range(-60, 61):
    a = k/20
    expect = 2 if a < -0.5 else (1 if a == -0.5 else 0)
    check(zeros_F(a) == expect, f"E2 count a={a}")
    # brute-force sign changes of F on (0, 50) for generic a
    if abs(a + 0.5) > 1e-9:
        Fx = lambda x: x*x + 1/(x*x) + a*(x + 1/x) - 1
        xs = [0.01*1.01**i for i in range(900)]
        ch = sum(1 for i in range(len(xs)-1) if Fx(xs[i])*Fx(xs[i+1]) < 0)
        check(ch == expect, f"E2 brute force a={a}")
check(F(4) + 2*F(-1, 2) - 3 == 0 and 1 + 1 + 2*F(-1, 2) - 1 == 0, "E2 a=-1/2: phi(2)=0, F(1)=0")

# Task 1 (2023 Minhang T15): f = cos2x - a sin x, number of zeros in (0, n pi).
def zeros_in(a, n):
    """Exact list of zeros of cos2x - a sin x in (0, n*pi), via sin x = t."""
    disc = a*a + 8
    ts = [(-a - math.sqrt(disc))/4, (-a + math.sqrt(disc))/4]
    pts = set()
    for t in ts:
        if abs(t) > 1 + 1e-15:
            continue
        t = max(-1.0, min(1.0, t))
        s = math.asin(t)
        for k in range(-1, n + 2):
            for x in (s + 2*k*math.pi, math.pi - s + 2*k*math.pi):
                if 1e-9 < x < n*math.pi - 1e-9:
                    pts.add(round(x, 9))
    return sorted(pts)
for a in [1.0, -1.0, 0.0, 0.3, -2.5, 1.7, 5.0]:
    for n in range(1, 13):
        z = zeros_in(a, n)
        check(all(abs(math.cos(2*x) - a*math.sin(x)) < 1e-7 for x in z), "T1 zeros")
        check(all(abs(math.sin(x)) > 1e-6 for x in z), "T1 zeros avoid k*pi")
        # brute force sign-change count for generic a (no tangency)
        if abs(abs(a) - 1) > 1e-9:
            N = 4000*n
            g = lambda x: math.cos(2*x) - a*math.sin(x)
            xs = [n*math.pi*(i+0.5)/N for i in range(N)]
            ch = sum(1 for i in range(N-1) if g(xs[i])*g(xs[i+1]) < 0)
            check(ch == len(z), f"T1 brute count a={a} n={n}")
            check(len(z) % 2 == 0, "T1 even count for generic a")
for m in range(0, 20):
    check(len(zeros_in(-1.0, 2*m)) == 3*m and len(zeros_in(-1.0, 2*m+1)) == 3*m+1, "T1 a=-1 pattern")
    check(len(zeros_in(1.0, 2*m)) == 3*m and len(zeros_in(1.0, 2*m+1)) == 3*m+2, "T1 a=1 pattern")
check(len(zeros_in(-1.0, 1349)) == 2023, "T1 a=-1 n=1349 gives 2023")
check(2023 % 3 == 1, "T1 a=1 impossible")
check(all(len(zeros_in(0.0, n)) == 2*n for n in range(1, 30)), "T1 a=0 even")

# Task 2 (2024 Minhang T21(2)(3)): f = sin x - x cos x.
f2 = lambda x: math.sin(x) - x*math.cos(x)
check(all(f2(math.pi*k/1000) > 0 for k in range(1, 1001)), "T2 f>0 on (0,pi]")
xs_n = {}
for n in range(1, 62):
    lo, hi = n*math.pi, (n + 1)*math.pi
    check(f2(lo)*f2(hi) < 0 and abs(f2(lo)*f2(hi) + n*(n+1)*math.pi**2) < 1e-6, "T2 endpoint product")
    # derivative-free argument: f = cos x (tan x - x) off the midpoint; no zero on the second half,
    # tan x - x strictly increasing on the first half (sampled), f(mid) = (-1)^n.
    mid = lo + math.pi/2
    check(abs(f2(mid) - (-1)**n) < 1e-9, "T2 f at midpoint")
    for j in range(1, 50):
        xx = mid + (hi - mid)*j/50
        check(math.tan(xx) < 0 < xx and f2(xx) != 0, "T2 no zero on second half")
        check(abs(f2(xx) - math.cos(xx)*(math.tan(xx) - xx)) < 1e-6*(1 + xx), "T2 factorisation")
    hs = [math.tan(lo + (math.pi/2)*j/400) - (lo + (math.pi/2)*j/400) for j in range(1, 400)]
    check(all(hs[i] < hs[i+1] for i in range(len(hs)-1)), "T2 tan x - x increasing on first half")
    a_, b_ = lo, lo + math.pi/2
    check(f2(a_)*f2(b_) < 0 and abs(f2(b_) - (-1)**n) < 1e-9, "T2 sign change on half interval")
    for _ in range(200):
        m_ = (a_ + b_)/2
        if f2(a_)*f2(m_) <= 0: b_ = m_
        else: a_ = m_
    xs_n[n] = (a_ + b_)/2
    check(abs(math.tan(xs_n[n]) - xs_n[n]) < 1e-6, "T2 tan x_n = x_n")
for n in range(1, 61):
    d = xs_n[n+1] - xs_n[n]
    check(math.pi < d < (n+1)*math.pi/n, f"T2 gap bounds n={n}")
    phi = math.pi/2 - (xs_n[n] - n*math.pi)
    check(0 < phi < 1/(n*math.pi) and math.tan(phi) < 1/(n*math.pi) + 1e-12, "T2 phi bound")
check(math.pi**2 > 1, "T2 pi^2>1")
# tan(t2)-tan(t1) = tan(t2-t1)(1+tan t1 tan t2) > tan(t2-t1) > t2-t1 for 0<t1<t2<pi/2
random_pairs = [(math.pi/2*i/37, math.pi/2*j/37) for i in range(1, 37) for j in range(i+1, 37)]
for t1, t2 in random_pairs:
    lhs = math.tan(t2) - math.tan(t1)
    mid_ = math.tan(t2 - t1)*(1 + math.tan(t1)*math.tan(t2))
    check(abs(lhs - mid_) < 1e-9*(1 + abs(lhs)) and mid_ > math.tan(t2 - t1) > t2 - t1, "T2 tangent difference")
check(all(math.tan(math.pi/2*k/1000) > math.pi/2*k/1000 for k in range(1, 1000)), "T2 tan t > t")

# Task 3: bisection invariant on a sample continuous function.
p = lambda x: x**3 - 2
a, b = F(0), F(2)
for n in range(1, 40):
    check(b - a == F(2, 2**(n-1)) and p(a) < 0 <= p(b), "T3 invariant")
    m = (a + b)/2
    if p(m) >= 0: b = m
    else: a = m

# Task 4: odd-degree polynomial, M = 1 + sum |a_k|.
import random
random.seed(4)
for _ in range(300):
    n = random.randint(1, 7)
    coef = [F(random.randint(-9, 9), random.randint(1, 4)) for _ in range(n)]   # a_0..a_{n-1}
    M = 1 + sum(abs(c) for c in coef)
    R = lambda x: sum(c*x**k for k, c in enumerate(coef))
    p = lambda x: x**n + R(x)
    for x in [M, -M, M + F(1, 3), -M - 2, 3*M]:
        check(abs(R(x)) < abs(x)**n, "T4(a) estimate")
    check(p(M) > 0, "T4 p(M)>0")
    if n % 2 == 1:
        check(p(-M) < 0, "T4 p(-M)<0 for odd n")
check(all(F(x, 7)**2 + 1 >= 1 for x in range(-50, 51)), "T4 x^2+1 has no zero")
# Task 4 (c): n even and a_0 < 0 give p(-M) > 0 > p(0) < p(M), two sign changes.
random.seed(41)
for _ in range(300):
    n = 2*random.randint(1, 4)
    coef = [F(random.randint(-9, -1), random.randint(1, 4))] + [F(random.randint(-9, 9), random.randint(1, 4)) for _ in range(n-1)]
    M = 1 + sum(abs(c) for c in coef)
    p = lambda x: x**n + sum(c*x**k for k, c in enumerate(coef))
    check(p(F(0)) < 0 < p(M) and p(-M) > 0, "T4(c) signs")

# Task 5: telescoping sum and the runner example (sampled function).
random.seed(12)
for _ in range(50):
    c = [random.uniform(-3, 3) for _ in range(5)]
    h = lambda x: sum(ck*math.sin((k+1)*math.pi*x) for k, ck in enumerate(c)) + 0.7
    for n in range(1, 9):
        gs = [h((k+1)/n) - h(k/n) for k in range(n)]
        check(abs(sum(gs)) < 1e-9, "T5 telescoping")
        # a sign change or zero exists among the g(k/n)
        check(any(abs(v) < 1e-12 for v in gs) or (min(gs) < 0 < max(gs)), "T5 signs")
check(10*F(1, 5) == 2, "T5(b) 2 km")

print(f"Exercise 12: all {PASSED} checks passed.")
