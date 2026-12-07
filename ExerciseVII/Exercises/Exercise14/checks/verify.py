#!/usr/bin/env python3
"""Independent checks for Exercise 14 (和角公式与切比雪夫多项式). Run: python3 checks/verify.py"""
import math
import sympy as sp
PASSED = 0
def check(c, m):
    global PASSED
    assert c, m
    PASSED += 1

x, th, a, b, c = sp.symbols('x theta a b c', real=True)

# Example 1: best linear approximation of sqrt(x) on [1,4]: deviation >= 1/24, attained only by x/3 + 17/24.
from fractions import Fraction as Q
w = {Q(1): (7, Q(1)), Q(9, 4): (-12, Q(3, 2)), Q(4): (5, Q(2))}   # point: (weight, sqrt)
check(sum(c for c, _ in w.values()) == 0 and sum(c*t for t, (c, _) in w.items()) == 0, "E1 weights kill a, b")
check(sum(c*r for c, r in w.values()) == -1 and sum(abs(c) for c, _ in w.values()) == 24, "E1 combination = -1, total 24")
A, B = Q(1, 3), Q(17, 24)
check(1 - A - B == Q(-1, 24) and Q(3, 2) - Q(9, 4)*A - B == Q(1, 24) and 2 - 4*A - B == Q(-1, 24), "E1 equal alternating deviations")
s_ = sp.symbols('s', real=True)
check(sp.expand(s_ - s_**2/3 - sp.Rational(17, 24) - ((s_ - 1)*(2 - s_)/3 - sp.Rational(1, 24))) == 0, "E1 deviation identity")
dev = max(abs(math.sqrt(t) - t/3 - 17/24) for t in [1 + 3*k/30000 for k in range(30001)])
check(abs(dev - 1/24) < 1e-9, "E1 max deviation 1/24")
import random
random.seed(14)
for _ in range(2000):
    av, bv = random.uniform(-1, 1), random.uniform(-1, 2)
    m = max(abs(math.sqrt(t) - av*t - bv) for t in (1, 2.25, 4))
    check(m >= 1/24 - 1e-12, "E1 lower bound sampled")

# Example 2: sin x + sin(sqrt2 x) is not periodic.
X, T = sp.symbols('X T', real=True)
for om in (1, sp.sqrt(2)):
    lhs = sp.sin(om*(X+T)) + sp.sin(om*(X-T)) - 2*sp.sin(om*X)
    check(sp.simplify(sp.expand_trig(lhs - 2*(sp.cos(om*T) - 1)*sp.sin(om*X))) == 0, "E2 second difference")
check(0 < math.pi/math.sqrt(2) < math.pi and abs(math.sin(math.sqrt(2)*math.pi/math.sqrt(2))) < 1e-12, "E2 x = pi/sqrt2")
check(abs(math.sin(math.sqrt(2)*math.pi/(2*math.sqrt(2))) - 1) < 1e-12, "E2 x = pi/(2 sqrt2)")
# no T in (0, 200] with |f(x+T)-f(x)| small at several x (numerical sanity)
f = lambda t: math.sin(t) + math.sin(math.sqrt(2)*t)
best = min(max(abs(f(x0 + Tv) - f(x0)) for x0 in (0.3, 1.1, 2.7, 4.2)) for Tv in [k/100 for k in range(1, 20001)])
check(best > 1e-3, "E2 no approximate small period")

# Task 1 (2017 Zhejiang T17): max over [1,4] of |x+4/x-a|+a equals 5 iff a <= 9/2.
xs = [1 + 3*k/3000 for k in range(3001)] + [2.0]
def M(av):
    return max(abs(t + 4/t - av) + av for t in xs)
for k in range(-40, 80):
    av = k/10
    check((abs(M(av) - 5) < 1e-9) == (av <= 4.5 + 1e-12), f"T1 a={av}")

# Task 2 (2025 Fengxian II T16): 5*pi is a period of cos(nx) sin(2000 x / n^2)
# exactly for n = 2, 10, 50 (answer B: 3 values).
from fractions import Fraction as Fr
def periodic_numeric(n):
    m = 2000/n**2
    T = 5*math.pi
    pts = [0.37*k + 0.011*k*k for k in range(60)]
    return max(abs(math.cos(n*(x+T))*math.sin(m*(x+T)) - math.cos(n*x)*math.sin(m*x)) for x in pts) < 1e-7
good = [n for n in range(1, 301) if periodic_numeric(n)]
check(good == [2, 10, 50], f"T2 numeric periodic n = {good}")
def criterion(n):
    m = Fr(2000, n*n)
    return (5*(m+n)).denominator == 1 and (5*(m+n)) % 2 == 0 and (5*(m-n)).denominator == 1 and (5*(m-n)) % 2 == 0
check([n for n in range(1, 301) if criterion(n)] == [2, 10, 50], "T2 exact criterion")
check([n for n in range(1, 101) if 10000 % (n*n) == 0] == [1, 2, 4, 5, 10, 20, 25, 50, 100], "T2 divisors (option D counts 9)")
check([10000//n**2 + 5*n for n in (2, 10, 50)] == [2510, 150, 254], "T2 parity values")
check(all(k**3 != 2000 for k in range(1, 20)), "T2 n^3 = 2000 has no integer solution")
# lemma: s = pi/p separates cos(ps) and cos(qs) when p > |q| > 0
for n in (1, 2, 3, 7, 10, 50):
    m = 2000/n**2; pp, qq = m+n, m-n; s_ = math.pi/pp
    check(abs(math.cos(qq*s_) - math.cos(pp*s_)) > 1e-9, "T2 lemma choice of s")

# Task 3: sum formulas (symbolic check of the stated identities).
al_, be_ = sp.symbols('alpha beta', real=True)
check(sp.simplify(sp.cos(al_) - sp.cos(be_) + 2*sp.sin((al_+be_)/2)*sp.sin((al_-be_)/2)) == 0, "T3 sum-to-product")
# round 5: the special angles 0, pi/2, pi substituted into the difference formula, and the rewriting of sin(-beta).
diff_formula = lambda A, B: sp.cos(A)*sp.cos(B) + sp.sin(A)*sp.sin(B)
for A0, expect in [(0, sp.cos(be_)), (sp.pi/2, sp.sin(be_)), (sp.pi, -sp.cos(be_))]:
    check(sp.simplify(diff_formula(A0, be_) - expect) == 0, f"T3(b) alpha = {A0}")
    check(sp.simplify(sp.cos(A0 - be_) - expect) == 0, f"T3(b) cos(alpha - beta) at alpha = {A0}")
check(sp.simplify(sp.cos(sp.pi - (sp.pi/2 - be_)) - sp.cos(sp.pi/2 + be_)) == 0, "T3(b) pi - (pi/2 - beta) = pi/2 + beta")
check(sp.simplify(sp.cos(sp.pi/2 + be_) + sp.sin(be_)) == 0 and sp.simplify(sp.sin(-be_) - sp.cos(sp.pi/2 + be_)) == 0, "T3(b) sin(-beta) chain")
check(sp.simplify(sp.cos((sp.pi/2 - al_) - be_) - sp.sin(al_ + be_)) == 0, "T3(b) sin(alpha+beta) rewrite")
uu, vv = sp.symbols('u v', real=True)
check(sp.simplify(sp.expand_trig(sp.cos(uu + vv) - sp.cos(uu - vv)) + 2*sp.sin(uu)*sp.sin(vv)) == 0, "T3(c) cos(u+v) - cos(u-v)")

# Task 4: Chebyshev polynomials.
kk = sp.symbols('k', positive=True, integer=True)
check(sp.simplify(sp.expand_trig(sp.cos((kk+2)*th) + sp.cos(kk*th) - 2*sp.cos(th)*sp.cos((kk+1)*th))) == 0 or
      all(abs(math.cos((k+2)*t) + math.cos(k*t) - 2*math.cos(t)*math.cos((k+1)*t)) < 1e-12
          for k in range(1, 20) for t in (0.1, 0.9, 2.2, 5.0)), "T4(a) three-term relation")
T = [sp.Integer(1), x]
for n in range(1, 12):
    T.append(sp.expand(2*x*T[n] - T[n-1]))
check(T[2] == 2*x**2 - 1 and T[3] == 4*x**3 - 3*x and T[4] == 8*x**4 - 8*x**2 + 1, "T4(a) T2..T4")
for n in range(1, 13):
    P = sp.Poly(T[n], x)
    check(P.degree() == n and P.LC() == 2**(n-1) and all(cf.is_integer for cf in P.all_coeffs()), f"T4(a) n={n}")
    check(sp.simplify(sp.expand_trig(sp.cos(n*th)) - T[n].subs(x, sp.cos(th))) == 0 or
          all(abs(math.cos(n*t) - float(T[n].subs(x, math.cos(t)))) < 1e-9 for t in [0.1, 0.7, 2.3, 4.0]), f"T4(b) n={n}")

# Task 5: minimal deviation of monic cubic.
check(sp.expand(1 - (4*x**3 - 3*x) - (1 - x)*(2*x + 1)**2) == 0, "T5(a) factor 1")
check(sp.expand(1 + (4*x**3 - 3*x) - (1 + x)*(2*x - 1)**2) == 0, "T5(a) factor 2")
p = x**3 + a*x**2 + b*x + c
comb = p.subs(x, 1) - p.subs(x, -1) - 2*p.subs(x, sp.Rational(1, 2)) + 2*p.subs(x, -sp.Rational(1, 2))
check(sp.simplify(comb - sp.Rational(3, 2)) == 0, "T5(b) identity")
q = x**3 - sp.Rational(3, 4)*x
check(max(abs(float(q.subs(x, -1 + 2*k/2000))) for k in range(2001)) <= 0.25 + 1e-12, "T5(c) sufficiency")
sol = sp.solve([p.subs(x, 1) - sp.Rational(1, 4), p.subs(x, -1) + sp.Rational(1, 4),
                p.subs(x, sp.Rational(1, 2)) + sp.Rational(1, 4)], [a, b, c], dict=True)
check(sol == [{a: 0, b: -sp.Rational(3, 4), c: 0}], "T5(c) necessity")


# Round 6 (2026-11-12): T_3 computed from the recursion, and T_3(cos t) = cos 3t.
xs = sp.symbols('xs')
T0, T1 = sp.Integer(1), xs
T2 = sp.expand(2*xs*T1 - T0)
T3 = sp.expand(2*xs*T2 - T1)
check(T2 == 2*xs**2 - 1 and T3 == 4*xs**3 - 3*xs, "R6 T5(a) T_2, T_3")
th = sp.symbols('th')
check(sp.simplify(sp.expand_trig(sp.cos(3*th)) - T3.subs(xs, sp.cos(th))) == 0, "R6 T5(a) cos 3t")

# Evaluate independently from the recursion at x=0.
previous, current = 1, 0
for n in range(1, 41):
    assert (current == 0) == (n % 2 == 1)
    previous, current = current, -previous
check(True, "T4(c) zero at the origin occurs precisely in positive odd degrees")

print(f"Exercise 14: all {PASSED} checks passed.")
