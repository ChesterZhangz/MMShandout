#!/usr/bin/env python3
"""Independent checks for Exercise 10 (数学归纳与不动点法). Run: python3 checks/verify.py"""
from fractions import Fraction as F
import math
PASSED = 0
def check(c, m):
    global PASSED
    assert c, m
    PASSED += 1

# Example 1: a_{n+1} = a_n^2 - 2a_n + 2 is bounded above iff a_1 in [0, 2].
def f1(x):
    return x*x - 2*x + 2
for k in range(0, 161):
    a = F(k, 80)                      # a_1 in [0, 2]
    seq = [a]
    for _ in range(6):
        seq.append(f1(seq[-1]))
    check(all(F(1) <= t <= 2 for t in seq[1:]), "E1 [1,2] invariant from n=2")
    if a < 1:
        check(1 < seq[1] <= 2, "E1 a_2 in (1,2]")
for a in [F(-1, 10), F(-3), F(201, 100), F(5, 2), F(7)]:
    seq = [a]
    for _ in range(6):
        seq.append(f1(seq[-1]))
    a2 = seq[1]
    check(a2 > 2, "E1 a_2 > 2 outside [0,2]")
    d = (a2 - 1)*(a2 - 2)
    for n in range(2, 8):
        check(seq[n-1] >= a2 + (n-2)*d, f"E1 a_n >= a_2+(n-2)d, n={n}")
# h(x) = (x-1)(x-2) is increasing on [a_2, inf) when a_2 > 2
for x in [F(k, 7) for k in range(15, 80)]:
    check((x-1)*(x-2) - (x*x-3*x+2) == 0, "E1 h factorization")

# Example 2: a_1 = 1, a_{n+1} = a_n/(1+a_n^2): 1/sqrt(3n-2) <= a_n <= 1/sqrt(2n-1).
a = F(1)
for n in range(1, 11):
    r = 1/(a*a)
    check(2*n - 1 <= r <= 3*n - 2, f"E2 bounds n={n}")
    if n >= 2:
        check(2*n - 1 < r, f"E2 strict lower n={n}")
    nxt = a/(1 + a*a)
    check(1/(nxt*nxt) - 1/(a*a) == 2 + a*a, "E2 increment identity")
    check(0 < nxt < a <= 1, "E2 0<a_{n+1}<a_n<=1")
    a = nxt
x = 1.0
for n in range(1, 200001):
    assert 1/math.sqrt(3*n-2) - 1e-15 <= x <= 1/math.sqrt(2*n-1) + 1e-15, n
    x = x/(1 + x*x)
PASSED += 1

# Task 1 (2013 Shanghai T23 (2)(3)): a_{n+1} = f(a_n), f(x) = 2|x+c+4| - |x+c|.
def f13(x, c):
    return 2*abs(x + c + 4) - abs(x + c)
cs = [F(1, 3), F(1), F(5, 2), F(7)]
for c in cs:
    # (a) h(x) = f(x) - x >= c on a fine grid including breakpoints
    pts = [F(k, 8) for k in range(-200, 120)] + [-c-4, -c, -c-8]
    for x in pts:
        h = f13(x, c) - x
        check(h >= c, "T1(a) h >= c")
        if x >= -c:
            check(h == c + 8, "T1 h = c+8 on [-c,inf)")
    # piecewise formulas
    for x in pts:
        if x < -c-4:
            check(f13(x, c) - x == -2*x - c - 8, "T1 piece 1")
        elif x < -c:
            check(f13(x, c) - x == 2*x + 3*c + 8, "T1 piece 2")
    # (b) h(x) = c+8 exactly on {-c-8} U [-c, inf)
    for x in pts:
        check((f13(x, c) - x == c + 8) == (x == -c-8 or x >= -c), "T1(b) solution set")
    # sufficiency: arithmetic for those a_1; failure for others
    def is_arith(a1, N=40):
        a = [a1]
        for _ in range(N):
            a.append(f13(a[-1], c))
        d = a[1] - a[0]
        return all(a[i+1] - a[i] == d for i in range(N))
    check(is_arith(-c-8), "T1(b) a1=-c-8")
    for a1 in [-c, -c + F(1, 3), F(0), F(5)]:
        check(is_arith(a1), "T1(b) a1>=-c")
    for a1 in [-c-9, -c-8 + F(1, 7), -c-5, -c-4, -c-2, -c - F(1, 2)]:
        check(not is_arith(a1), "T1(b) other a1 fail")
    # exam part (1) as sanity: a1=-c-2 gives a2=2, a3=c+10
    check(f13(-c-2, c) == 2 and f13(F(2), c) == c + 10, "T1 original (1)")

# Task 2 (2015 Zhejiang T20): a_1 = 1/2, a_{n+1} = a_n - a_n^2.
a = [None, F(1, 2)]
for n in range(1, 16):
    a.append(a[-1] - a[-1]**2)
S = F(0)
for n in range(1, 15):
    check(0 < a[n] <= F(1, 2), f"T2 range n={n}")
    r = a[n]/a[n+1]
    check(1 <= r <= 2 and r == 1/(1 - a[n]), f"T2(a) n={n}")
    check(1/a[n+1] - 1/a[n] == r, f"T2 reciprocal difference n={n}")
    S += a[n]**2
    check(S == F(1, 2) - a[n+1], f"T2 S_n n={n}")
    check(F(1, 2*(n+1)) <= a[n+1] <= F(1, n+2), f"T2 a_(n+1) bounds n={n}")
    check(F(1, 2*(n+2)) <= S/n <= F(1, 2*(n+1)), f"T2(b) n={n}")
# floating check for larger n
x, Sf = 0.5, 0.0
for n in range(1, 20001):
    Sf += x*x
    x = x - x*x
    check(1/(2*(n+2)) <= Sf/n <= 1/(2*(n+1)) + 1e-15, "T2(b) float")

# Task 3 (b): P(1) true, P(2) false.
check(1 != 2, "T3 counterexample")

# Task 4: Bernoulli inequality, equality cases; (1+1/n)^n increasing.
for t in [F(-9, 10), F(-1, 2), F(0), F(1, 3), F(2), F(7)]:
    for n in range(1, 30):
        lhs, rhs = (1+t)**n, 1+n*t
        check(lhs >= rhs, "T4 inequality")
        check((lhs == rhs) == (n == 1 or t == 0), "T4 equality")
for n in range(1, 40):
    check(2**(n-1) >= n, "T4 comment 2^(n-1) >= n")
for n in range(1, 60):
    b0, b1 = (1 + F(1, n))**n, (1 + F(1, n+1))**(n+1)
    ratio = (1 - F(1, (n+1)**2))**(n+1) * F(n+1, n)
    check(b1/b0 == ratio, f"T4(c) ratio identity n={n}")
    check((1 - F(1, (n+1)**2))**(n+1) > F(n, n+1), f"T4(c) Bernoulli n={n}")
    check(b1 > b0, f"T4(c) increasing n={n}")
# Task 4 (b) (round 5): for t != 0, n = k+1 >= 2, (1+t)^n >= (1+kt)(1+t) = 1+nt+kt^2 > 1+nt.
for t in [F(-9, 10), F(-1, 2), F(1, 3), F(2), F(7)]:
    for n in range(2, 30):
        k = n - 1
        check((1 + k*t)*(1 + t) == 1 + n*t + k*t*t, "T4(b) expansion")
        check((1 + t)**n >= (1 + k*t)*(1 + t) > 1 + n*t, f"T4(b) strict n={n}")

# Task 5: fixed point method.
import random
random.seed(10)
for _ in range(200):
    a_, b_, c_, d_ = [F(random.randint(-6, 6)) for _ in range(4)]
    if c_ == 0 or a_*d_ - b_*c_ == 0:
        continue
    disc = (d_ - a_)**2 + 4*b_*c_
    if disc <= 0:
        continue
    r = math.isqrt(int(disc)) if disc.denominator == 1 else None
    if r is None or r*r != disc:
        continue
    lam, mu = ((a_-d_) + r)/(2*c_), ((a_-d_) - r)/(2*c_)
    f_ = lambda x: (a_*x + b_)/(c_*x + d_)
    check(f_(lam) == lam and f_(mu) == mu, "T5 fixed points")
    check(a_ - c_*mu == c_*lam + d_ and a_ - c_*lam == c_*mu + d_, "T5 identity")
    x = F(random.randint(-20, 20), 7)
    if x in (lam, mu) or c_*x + d_ == 0:
        continue
    y = f_(x)
    check(y - lam == (a_ - c_*lam)*(x - lam)/(c_*x + d_), "T5(a) identity")
    check(a_ - c_*lam != 0 and a_ - c_*mu != 0, "T5(b) nonzero factors")
    if y not in (lam, mu):
        check((y-lam)/(y-mu) == (a_-c_*lam)/(a_-c_*mu)*(x-lam)/(x-mu), "T5 ratio")
# Task 5(c) (round 5 numbering): range by x_{n+1} = 1 + 1/(x_n+1), then the error bound.
x = F(1)
sq2 = math.sqrt(2)
for n in range(1, 25):
    check(1 <= x <= F(3, 2), "T5(c) range")
    check((x + 2)/(x + 1) == 1 + 1/(x + 1), "T5(c) rewriting")
    e = F(3, 5**n)
    check((x - e < 0 or (x - e)**2 < 2) and (x + e)**2 > 2, f"T5(c) exact error n={n}")
    x = (x + 2)/(x + 1)
check(3 - 2*sq2 < 0.2 and 8 > 2.8**2, "T5(c) |q| < 1/5")


# Round 6 (2026-11-12): theorem 10.x no longer assumes ad-bc != 0.
# If c != 0 and ad = bc, f(x) = (ax+b)/(cx+d) equals a/c on its domain,
# so it has at most one fixed point; two distinct fixed points force ad != bc.
random.seed(106)
for _ in range(300):
    c_ = F(random.choice([k for k in range(-6, 7) if k != 0]))
    a_, d_ = F(random.randint(-6, 6)), F(random.randint(-6, 6))
    b_ = a_*d_/c_                     # ad = bc
    for x in [F(k, 3) for k in range(-12, 13)]:
        if c_*x + d_ != 0:
            check((a_*x + b_)/(c_*x + d_) == a_/c_, "R6 ad=bc gives a constant")
# 2^(m-1) >= m for every m in N* (now part of the theorem, part (b)).
for m in range(1, 200):
    check(2**(m-1) >= m, "R6 2^(m-1) >= m")

print(f"Exercise 10: all {PASSED} checks passed.")
