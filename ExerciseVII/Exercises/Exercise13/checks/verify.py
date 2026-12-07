#!/usr/bin/env python3
"""Independent checks for Exercise 13 (介值定理与最值定理). Run: python3 checks/verify.py"""
from fractions import Fraction as F
import sympy as sp
PASSED = 0
def check(c, m):
    global PASSED
    assert c, m
    PASSED += 1

x = sp.symbols('x')
# Example 1: f = x^2-2x (x<=a), x (x>a) has a minimum iff a >= 0.
def e1_has_min(a):
    m1 = F(-1) if a >= 1 else a*a - 2*a     # minimum of the left piece
    return m1 <= a                          # right piece values fill (a, inf), inf a not attained
for k in range(-80, 81):
    a = F(k, 16)
    check(e1_has_min(a) == (a >= 0), f"E1 a={a}")
    if a < 1:   # left piece strictly decreasing on (-inf, a]
        pts = [a - F(j, 7) for j in range(0, 30)]
        vals = [t*t - 2*t for t in pts]
        check(all(vals[i] < vals[i+1] for i in range(len(vals)-1)), "E1 decreasing")
# dense sampling: minimum of sampled values approached by the right piece when a < 0
for a in [F(-1, 2), F(-3)]:
    m1 = a*a - 2*a
    check(m1 > a, "E1 a<0: m1 > a, no minimum")
check(F(0)**2 - 2*0 == 0, "E1 a=0 attains 0 = inf of right piece")
# Example 2: bisection rule. If f(a_n) != f(b_n), then f(a_n) != f(m_n) or f(m_n) != f(b_n);
# keeping that half preserves unequal endpoint values and halves the length (sampled on step functions).
import random as _r
_r.seed(2)
for _ in range(200):
    cut = F(_r.randint(1, 999), 1000)
    lo_v, hi_v = _r.randint(-3, 3), _r.randint(-3, 3)
    if lo_v == hi_v:
        hi_v += 1
    step = lambda s: lo_v if s < cut else hi_v
    a_, b_ = F(0), F(1)
    for n in range(1, 30):
        check(step(a_) != step(b_) and b_ - a_ == F(1, 2**(n-1)), "E2 invariant")
        m_ = (a_ + b_)/2
        if step(a_) != step(m_): b_ = m_
        else: a_ = m_
    check(a_ <= cut <= b_, "E2 common point is the jump")
check(all(2**(n-1) >= n for n in range(1, 60)), "E2 2^(n-1) >= n")

# Task 1 (2024 Songjiang T11): minimum exists iff a in (0,1/2] or a = 1.
def has_min(a):
    left_min = 6*a - 3
    if a < 1:
        inf_right, attained = F(0), False
    elif a == 1:
        inf_right, attained = F(2), True
    else:
        inf_right, attained = 2*a, False
    if attained:
        return True
    return left_min <= inf_right
grid = [F(k, 400) for k in range(1, 800)]
for a in grid:
    check(has_min(a) == ((0 < a <= F(1, 2)) or a == 1), f"T1 a={a}")
# brute-force sanity on a few values with dense sampling
import math
def sample_min(a):
    a = float(a)
    vals = [(a-2)*t + 4*a + 1 for t in [2 - 0.001*k for k in range(0, 3000)]]
    vals += [2*a**(t-1) for t in [2 + 10**(-j) for j in range(1, 8)] + [3 + k for k in range(0, 200)]]
    return min(vals)
check(abs(sample_min(F(1, 4)) - (6*0.25 - 3)) < 1e-9, "T1 sample a=1/4")
check(sample_min(F(3, 4)) < 6*0.75 - 3, "T1 sample a=3/4: values below 6a-3")

# Task 2 (2023 Changning T21(2)).
import itertools, random
random.seed(13)
# |u|+|v| = |u+v|  iff  uv >= 0
vals = [F(k, 3) for k in range(-9, 10)]
for u, v in itertools.product(vals, vals):
    check((abs(u) + abs(v) == abs(u + v)) == (u*v >= 0), "T2 triangle equality")
# integer parts: n <= xx < n+1, m <= 2x < m+1 give m >= 2n >= n+1, and m = n+1 only if n = 1, 1 < xx < 3/2.
for k in range(1, 4000):
    xx = 1 + F(k, 97)
    n = xx.numerator // xx.denominator
    m = (2*xx).numerator // (2*xx).denominator
    check(m >= 2*n >= n + 1, "T2 integer parts")
    if m == n + 1:
        check(n == 1 and 1 < xx < F(3, 2) and 2 < 2*xx < 3, "T2 case m = n+1")
# a sample function satisfying both hypotheses: f(xx) = floor(xx) + frac(xx)^2 is strictly
# increasing (so no minimum on any (a,b]) and lies between f(n), f(n+1) on (n,n+1).
def f2(xx):
    n = xx.numerator // xx.denominator
    return n + (xx - n)**2
for k in range(1, 3000):
    xx = 1 + F(k, 61)
    n = xx.numerator // xx.denominator
    if xx != n:
        fx = f2(xx)
        check((f2(F(n)) - fx)*(fx - f2(F(n+1))) >= 0, "T2 sample hypothesis")
    check(f2(xx) < f2(2*xx), "T2 sample conclusion")

# Task 3 (c) remark: f = x on [0,1], 4 - x on (1,2] is injective but not monotone.
pts = [F(k, 20) for k in range(0, 41)]
g3 = lambda s: s if s <= 1 else 4 - s
images = [g3(s) for s in pts]
check(len(set(images)) == len(images), "T3 counterexample injective")
check(g3(F(0)) < g3(F(3, 2)) and g3(F(3, 2)) > g3(F(2)), "T3 counterexample not monotone")
# three-point betweenness for a strictly monotone sample
h = lambda s: s**3 + s
for a, b, c in itertools.combinations(pts, 3):
    check((h(b) - h(a))*(h(c) - h(b)) > 0, "T3(b) sample")

# Task 5 (c): counterexample f(x) = x on (0,1); on a closed interval min|f| = 0 forced.
for k in range(1, 100):
    t = F(k, 100)
    check(0 < t/2 < 1 and abs(t/2) == abs(t)/2, "T5(c) open-interval counterexample")
for m in [F(0), F(1, 3), F(2)]:
    check((m <= m/2) == (m == 0), "T5(c) m <= m/2 iff m = 0 (m >= 0)")
# ||f(x)| - |f(x0)|| <= |f(x) - f(x0)| on samples
for u in [F(k, 3) for k in range(-9, 10)]:
    for v in [F(k, 5) for k in range(-9, 10)]:
        check(abs(abs(u) - abs(v)) <= abs(u - v), "T5(c) reverse triangle")
# ProofComment: the mean of sampled values lies between min and max and is attained (x^3-3x on [0,2]).
g = x**3 - 3*x
check(sp.expand(g + 2 - (x - 1)**2*(x + 2)) == 0 and sp.expand(2 - g - (2 - x)*(x + 1)**2) == 0, "T5 min/max of sample")
for _ in range(50):
    xs = [F(random.randint(0, 200), 100) for _ in range(random.randint(1, 6))]
    A = sum(gg for gg in [s**3 - 3*s for s in xs]) / len(xs)
    check(-2 <= A <= 2, "T5 remark: mean between min and max")
    sols = [r for r in sp.Poly(x**3 - 3*x - A, x).real_roots() if 0 <= r <= 2]
    check(len(sols) >= 1, "T5 remark: mean attained")


# Round 6 (2026-11-12): Task 2 integer parts. For x > 1 with n <= x < n+1 and
# m <= 2x < m+1, m >= 2n >= n+1; Example 2: (b-a)/2^(n-1) <= (b-a)/n.
for k in range(101, 2000):
    x = F(k, 100)
    n = int(x)                       # floor for positive x
    m = int(2*x)
    check(n >= 1 and m >= 2*n >= n + 1, "R6 T2 integer parts")
for n in range(1, 80):
    check(F(1, 2**(n-1)) <= F(1, n), "R6 E2 length bound")

print(f"Exercise 13: all {PASSED} checks passed.")
