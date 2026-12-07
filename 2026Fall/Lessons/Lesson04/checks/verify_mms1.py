#!/usr/bin/env python3
"""Independent checks for Lesson04 MMS1 (周期、等值与单调性的深入应用).

Each block recomputes the printed answer from the problem statement by exact
arithmetic, linear programming, dense sampling, brute-force root counting or
an exhaustive finite model, and compares it with the value in
mms1-content.tex.  Run:  python3 verify_mms1.py
"""
import math
import random
from fractions import Fraction

import numpy as np
import sympy as sp

random.seed(4)
results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS' if ok else 'FAIL'), name, detail)


def count_roots(h, lo, hi, n=400001, tol=1e-9):
    """Distinct zeros of a continuous h on [lo,hi]: sign changes plus exact
    zeros on the grid (each refined by bisection)."""
    xs = np.linspace(lo, hi, n)
    ys = np.array([h(x) for x in xs])
    roots = []
    for i in range(n - 1):
        a, b, fa, fb = xs[i], xs[i + 1], ys[i], ys[i + 1]
        if abs(fa) < tol:
            roots.append(a)
            continue
        if fa * fb < 0:
            for _ in range(80):
                m = (a + b) / 2
                if fa * h(m) <= 0:
                    b = m
                else:
                    a, fa = m, h(m)
            roots.append((a + b) / 2)
    if abs(ys[-1]) < tol:
        roots.append(xs[-1])
    out = []
    for r in sorted(roots):
        if not out or r - out[-1] > 1e-6:
            out.append(r)
    return out


# ------------------------------------------------------------------ E01
# 2023青浦一模 T15: exactly one of the three statements is true -> B.
# (2) counterexample f=|x|.
ok2 = all(abs(abs(a) + 1) > abs(a) and abs(a) + 1 > a
          for a in np.linspace(-50, 50, 2001))
ok2 = ok2 and abs(-1) > abs(0)          # f(-1)>f(0): not increasing
# (3) counterexample f(x)=floor(x/(2T)).
cnt3 = True
for T in (0.5, 1.0, 2.7):
    f = lambda x, T=T: math.floor(x / (2 * T))
    for a in np.linspace(-40, 40, 4001):
        n = math.floor(a / (2 * T))
        b = a + T if a < 2 * n * T + T else a - T
        cnt3 &= (f(a) == f(b) and abs(abs(a - b) - T) < 1e-12)
    # no period: for each candidate P>0 some x breaks f(x+P)=f(x)
    for P in np.linspace(0.01, 30, 3000):
        m = math.ceil(2 * T / P) + 1
        cnt3 &= (f(m * P) != f(0))
check('E01 statement (2) false, (3) false, answer B', ok2 and cnt3)

# ------------------------------------------------------------------ E02
# (1) 1 and sqrt2 periods: a least period tau would make both positive integer
#     multiples of tau, so sqrt2 = n/m would be rational.
# (2) f = indicator of A = Q + Q*sqrt2; A = Q(sqrt2) is closed under +1, +sqrt2
#     and their inverses.  f is not constant iff some real number lies outside
#     A; sqrt3 does: its minimal polynomial over Q(sqrt2) has degree 2.  The
#     three cases of the handout (pq != 0, q = 0, p = 0) are re-solved below.
x = sp.symbols('x')
p_, q_ = sp.symbols('p q')
mp = sp.minimal_polynomial(sp.sqrt(3), x, domain=sp.QQ.algebraic_field(sp.sqrt(2)))
case_q0 = sp.solve(sp.Eq(p_**2, 3), p_)                 # q = 0: p = +-sqrt3
case_p0 = sp.solve(sp.Eq(2 * q_**2, 3), q_)             # p = 0: q = +-sqrt6/2
ok2 = (not sp.sqrt(2).is_rational and sp.degree(mp, x) == 2
       and all(not r.is_rational for r in case_q0 + case_p0))
check('E02 sqrt2 irrational; sqrt3 notin Q+Q*sqrt2 (f not constant)', ok2, str(mp))

# ------------------------------------------------------------------ E03
# Difference constraints: an edge n -> n+3 encodes f(n+3) <= f(n)+3 and an
# edge n+5 -> n encodes f(n) <= f(n+5)-5.  Along any edge path from u to v the
# weights add up to v-u, so a path 1 -> 2026 gives f(2026) <= f(1)+2025 and a
# path 2026 -> 1 gives f(1) <= f(2026)-2025.  BFS confirms both paths exist.
from collections import deque
def reachable(src, dst, lo=-100, hi=2200):
    seen = {src}; q = deque([src])
    while q:
        u = q.popleft()
        if u == dst:
            return True
        for v in (u + 3, u - 5):
            if lo <= v <= hi and v not in seen:
                seen.add(v); q.append(v)
    return False
both = reachable(1, 2026) and reachable(2026, 1)
check('E03(2) f(2026) forced to f(1)+2025 = 2027', both and 2 + 2025 == 2027)
# (3) f(x)=x+1+frac(x) satisfies the hypotheses, f(1)=2, but f(1/2)!=3/2.
frac = lambda t: t - math.floor(t)
F = lambda t: t + 1 + frac(t)
okc = all(F(t + 3) <= F(t) + 3 + 1e-12 and F(t + 5) >= F(t) + 5 - 1e-12
          for t in np.linspace(-20, 20, 4001))
check('E03(3) counterexample to f(x)=x+1', okc and F(1) == 2 and F(0.5) != 1.5)

# ------------------------------------------------------------------ E04
# 2022虹口二模 T12: odd, symmetric about x=1, f=x(2-x) on [0,2].
def f4(t):
    r = t - 4 * math.floor(t / 4)          # period 4 (derived below independently)
    return r * (2 - r) if r <= 2 else -(r - 2) * (4 - r)
# independent confirmation that the extension is odd and symmetric about x=1
ts = np.linspace(-9, 9, 3601)
ok_ext = all(abs(f4(-t) + f4(t)) < 1e-9 and abs(f4(1 + t) - f4(1 - t)) < 1e-9 for t in ts)
ok_ext &= all(abs(f4(t) - t * (2 - t)) < 1e-12 for t in np.linspace(0, 2, 201))
def M(a, b, n=4001):
    return max(f4(t) for t in np.linspace(a, b, n))
ks = np.linspace(0.01, 8, 7991)
vals = [M(0, k) - 2 * M(k, 2 * k) for k in ks]
sols = []
for i in range(len(ks) - 1):
    if vals[i] == 0 or vals[i] * vals[i + 1] < 0:
        a, bb = ks[i], ks[i + 1]
        for _ in range(60):
            m = (a + bb) / 2
            if (M(0, a) - 2 * M(a, 2 * a)) * (M(0, m) - 2 * M(m, 2 * m)) <= 0:
                bb = m
            else:
                a = m
        sols.append((a + bb) / 2)
expect = [1 + math.sqrt(2) / 2, 5 / 2 - math.sqrt(2) / 4]
check('E04 k = 1+sqrt2/2 or 5/2-sqrt2/4', ok_ext and len(sols) == 2
      and all(abs(s - e) < 1e-3 for s, e in zip(sols, expect)), str(sols))

# ------------------------------------------------------------------ E05
# 2022黄浦二模 T12: f(x)=-x^2+2x on [0,1], f(x)=f(x-1)+1 on [1,n].
def make_f(n):
    def f(t):
        if t <= 1:
            return -t * t + 2 * t
        m = math.ceil(t) - 1               # t in (m, m+1]
        s = t - m
        return -s * s + 2 * s + m
    return f
ok5 = True
det = []
def golden_max(fn, lo, hi, it=200):
    g = (5 ** .5 - 1) / 2
    a, b = lo, hi
    for _ in range(it):
        c, d_ = b - g * (b - a), a + g * (b - a)
        if fn(c) > fn(d_):
            b = d_
        else:
            a = c
    return (a + b) / 2
for n in range(2, 9):
    f = make_f(n)
    # tangent slope from the origin to the last arch: max of f(x)/x on [n-1,n]
    tx = golden_max(lambda t: f(t) / t, n - 1, n)
    kn = f(tx) / tx
    # slightly larger k: no root on [n-1,n]; slightly smaller k: two roots
    above = count_roots(lambda t: f(t) - kn * (1 + 1e-7) * t, n - 1, n, n=20001)
    below = count_roots(lambda t: f(t) - kn * (1 - 1e-7) * t, n - 1, n, n=200001)
    # roots at k = kn on [0,n]: sign changes away from the tangency point, plus it
    total = count_roots(lambda t: f(t) - kn * t, 0, n - 1, n=200001, tol=1e-12)
    tot = len(total) + 1
    det.append((n, round(kn, 8), round(2 * n - 2 * math.sqrt(n * n - n), 8), tot))
    ok5 &= (abs(kn - (2 * n - 2 * math.sqrt(n * n - n))) < 1e-9 and tot == 2 * n - 1
            and len(above) == 0 and len(below) == 2)
check('E05 number of roots = 2n-1, k_n = 2n-2sqrt(n^2-n)', ok5, str(det))

# ------------------------------------------------------------------ E06
# 上海中学 T10: f=|log3 x| (0<x<3), 4-x (x>=3); three equal values.
def f6(t):
    return abs(math.log(t, 3)) if t < 3 else 4 - t
def preimages6(tv):
    sol = []
    for c in (3 ** (-tv), 3 ** tv):
        if 0 < c < 3 and abs(f6(c) - tv) < 1e-12:
            sol.append(c)
    c = 4 - tv
    if c >= 3:
        sol.append(c)
    return sorted(set(round(s, 12) for s in sol))
ok6 = True
vals6 = []
for tv in np.linspace(-1, 2, 3001):
    p = preimages6(tv)
    if len(p) == 3:
        a_, b_, c_ = p
        vals6.append(f6(a_) * f6(c_) / (a_ * b_ * c_))
        ok6 &= 0 < tv < 1
    else:
        ok6 &= not (0 < tv < 1) or len(p) == 3
check('E06 range (0,1/3) open at both ends', ok6 and min(vals6) > 0 and max(vals6) < 1 / 3
      and min(vals6) < 1e-5 and max(vals6) > 1 / 3 - 1e-3,
      f'{min(vals6):.6f}..{max(vals6):.6f}')

# ------------------------------------------------------------------ E07
# 2025普陀一模 T12: f=|x-1/x+ln x|, a>b>0, f(a)=f(b); |x^2+ax+2ab|+|x^2-ax+2ab|=2a|x| has exactly 4 integer roots.
def g07(x):
    return x - 1 / x + math.log(x)
# (i) f(a)=f(b) with a>b>0 forces ab=1: solve g(b)=-g(a) by bisection for many a>1
okab = True
for A in np.linspace(1.01, 20, 400):
    lo, hi = 1e-9, 1.0                       # g(b) = -g(A) < 0 forces b<1
    for _ in range(200):
        mid = (lo + hi) / 2
        if g07(mid) + g07(A) < 0:
            lo = mid
        else:
            hi = mid
    okab &= abs(A * lo - 1) < 1e-9
okab &= all(abs(g07(x) + g07(1 / x)) < 1e-12 for x in np.linspace(0.1, 10, 200))
# for a<=1 there is no b<a with f(b)=f(a): g strictly increasing and g(1/a)>=... check numerically
xs = np.linspace(1e-3, 50, 200001)
okab &= bool(np.all(np.diff(xs - 1 / xs + np.log(xs)) > 0))
# (ii) count integer solutions of the equation with b=1/a by brute force
def n_int(A):
    B = 1 / A
    return sum(1 for x in range(-60, 61)
               if abs(abs(x * x + A * x + 2 * A * B) + abs(x * x - A * x + 2 * A * B) - 2 * A * abs(x)) < 1e-9)
agrid = [round(1.01 + 0.005 * k, 6) for k in range(1200)]
good = [A for A in agrid if n_int(A) == 4]
check('E07 ab=1 from f(a)=f(b); a with exactly 4 integer roots is [3,11/3)', okab and n_int(3) == 4
      and n_int(11 / 3) == 6 and abs(min(good) - 3) < 1e-9 and max(good) < 11 / 3 and max(good) > 11 / 3 - 0.006
      and all(3 <= A < 11 / 3 for A in good), f'[{min(good)}, {max(good)}]')
# 解法二：(a+b)(1-1/(ab))+ln(ab) 与 ab-1 同号
okm = all(np.sign((A + B) * (1 - 1 / (A * B)) + math.log(A * B)) == np.sign(A * B - 1)
          for A in np.linspace(0.2, 5, 60) for B in np.linspace(0.2, 5, 60) if abs(A * B - 1) > 1e-9)
check('E07 method 2: sign of g(a)+g(b) equals sign of ab-1', okm)

# ------------------------------------------------------------------ E08
# 2021松江二模 T16: f=1/x+|2x-a|; distinct x1,x2<0 with equal values <=> a<-sqrt2.
def nonmonotone(a):
    xs = -np.logspace(-3, 3, 200001)[::-1]       # from -1000 to -0.001
    ys = 1 / xs + np.abs(2 * xs - a)
    d = np.diff(ys)
    return np.any(d > 1e-12) and np.any(d < -1e-12)
agrid = np.linspace(-4, 3, 701)
flags = [nonmonotone(a) for a in agrid]
thr = -math.sqrt(2)
ok8 = all(fl == (a < thr - 1e-3) for a, fl in zip(agrid, flags) if abs(a - thr) > 1e-3)
check('E08 a < -sqrt2 (choice B)', ok8)

# ------------------------------------------------------------------ E09
# (2) period-2 functions with |f(u)-f(v)|<|u-v| have oscillation < 1;
# (3) f=c*d(x) (d = distance to nearest even integer) is admissible.
def d(t):
    return abs(t - 2 * round(t / 2))
ok10 = True
for c in (0.3, 0.9, 0.99, 0.999):
    f = lambda t, c=c: c * d(t)
    us = np.random.default_rng(1).uniform(-10, 10, (20000, 2))
    for u, v in us:
        if u != v:
            ok10 &= abs(f(u) - f(v)) < abs(u - v)
        ok10 &= abs(f(u) - f(v)) < 1
    ok10 &= abs(f(1) - f(0) - c) < 1e-12
# second admissible family: 0.95*sin(pi x)/pi has |slope|<=0.95, period 2
g = lambda t: 0.95 * math.sin(math.pi * t) / math.pi
ok10 &= max(abs(g(u) - g(v)) for u, v in np.random.default_rng(2).uniform(-5, 5, (20000, 2))) < 1
check('E09 bound 1 holds and is approached by c*d(x)', ok10)

# ------------------------------------------------------------------ E10
# sanity: a non-zero periodic g violates the tail hypothesis for a=|g(x0)|/2.
g = math.sin
ok11 = all(max(abs(g(x)) for x in np.linspace(Mv, Mv + 2 * math.pi, 2001)) > 0.5
           for Mv in (0, 10, 1e3, 1e5))
check('E10 sanity: sin x is not eventually small', ok11)

# ------------------------------------------------------------------ E11
# 上海中学期中 T16: exhaustive finite model on integers 0..L-1.  The domain
# is truncated, so a point i is tested only when the points used by the
# argument (i-1, i+1, i-p, i+p) lie in the window.
from itertools import combinations, product
L = 6
viol = 0
tests = [0, 0, 0]
hs = []
for p in (1, 2):
    for base in product(range(8), repeat=p):
        hs.append((p, [base[i % p] for i in range(L)]))
big = list(combinations(range(12), L))
small = list(combinations(range(8), L))
for f in big:                       # statement (1): K strictly increasing
    for gg in small:
        g = gg[::-1]
        for p, h in hs:
            K = [max(f[i], g[i], h[i]) for i in range(L)]
            if all(K[i] < K[i + 1] for i in range(L - 1)):
                tests[0] += 1
                viol += any(K[i] != f[i] for i in range(p, L))
for ff in small:                    # statement (2): K strictly decreasing
    for gg in big:
        g = gg[::-1]
        for p, h in hs:
            K = [max(ff[i], g[i], h[i]) for i in range(L)]
            if all(K[i] > K[i + 1] for i in range(L - 1)):
                tests[1] += 1
                viol += any(K[i] != g[i] for i in range(0, L - p))
for ff in small:                    # statement (3): K periodic
    for gg in small:
        g = gg[::-1]
        for p, h in hs:
            K = [max(ff[i], g[i], h[i]) for i in range(L)]
            for q in (1, 2):
                if all(K[i] == K[i + q] for i in range(L - q)):
                    tests[2] += 1
                    viol += any(K[i] != h[i] for i in range(q, L - q))
check('E11 statements (1)(2)(3) all hold in the finite model (answer D)',
      viol == 0 and min(tests) > 100, f'cases {tests}')

# ------------------------------------------------------------------ E12
# (1) a x^3+1 nondecreasing iff a>=0.
def nondecr(a):
    xs = np.linspace(-5, 5, 2001)
    y = a * xs ** 3 + 1
    return np.all(np.diff(y) >= -1e-12)
ok13 = all(nondecr(a) == (a >= 0) for a in np.linspace(-2, 2, 401))
# (3) sanity: f=2+arctan x (increasing, >0), g=2+sin x (>0, period 2pi, max 3):
# h=f g is not periodic for the natural candidates.
h = lambda t: (2 + math.atan(t)) * (2 + math.sin(t))
ok13 &= all(max(abs(h(t + P) - h(t)) for t in np.linspace(0, 20, 401)) > 1e-3
            for P in (2 * math.pi * k for k in range(1, 6)))
check('E12 (1) a>=0; (3) sanity for non-constant f', ok13)

# ---- 解法二等新增推导中的数值 ----
# E02 解法二：(sqrt2-1)^k = p+q sqrt2（p、q 为整数），且小于 1/2^k
okm = True
for kk in range(1, 15):
    e = sp.expand((sp.sqrt(2) - 1)**kk)
    pq = e.as_coefficients_dict()
    okm &= all(sp.Integer(v) == v for v in pq.values()) and 0 < float(e) < 0.5**kk
check('E02 method 2: (sqrt2-1)^k is an integer combination of 1, sqrt2 and < 2^-k', okm)
# E04 解法二：f>1/2 的点集与 I_0=[1+sqrt2/2, 5-sqrt2/2]
def f04(x):
    r = (x + 2) % 4 - 2          # [-2,2)
    return r * (2 - r) if r >= 0 else r * (r + 2)
I0 = (1 + math.sqrt(2) / 2, 5 - math.sqrt(2) / 2)
xs = np.linspace(I0[0], I0[1], 20001)
okm = max(f04(x) for x in xs) <= 0.5 + 1e-12 and abs(f04(I0[0]) - 0.5) < 1e-12 and abs(f04(I0[1]) - 0.5) < 1e-12
for kk in (1 + math.sqrt(2) / 2, 2.5 - math.sqrt(2) / 4):
    okm &= abs(max(f04(x) for x in np.linspace(kk, 2 * kk, 20001)) - 0.5) < 1e-9
check('E04 method 2: f<=1/2 on I_0, equality only at its ends; both k give M=1/2', okm)
# E05 解法二：psi_m 的最大值 lambda_m 递减；按 psi 计数得 2n-1
okm = True
for n in range(2, 9):
    lam = (math.sqrt(n) - math.sqrt(n - 1))**2
    cnt = 1                                    # x=0
    xs1 = np.linspace(1e-9, 1, 200001)
    cnt += int(np.sum(np.diff(np.sign(1 - xs1 - lam)) != 0))
    for m in range(2, n + 1):
        lm = (math.sqrt(m) - math.sqrt(m - 1))**2
        okm &= abs(max((2 * m - 1) - (x + m * (m - 1) / x) for x in np.linspace(m - 1, m, 20001)) - lm) < 1e-6
        if m < n:
            cnt += 2 if lam < lm else 0
        else:
            cnt += 1
    okm &= cnt == 2 * n - 1
check('E05 method 2: lambda_m = max psi_m, decreasing; count 2n-1 for n=2..8', okm)
# E08 解法二：a=-1、a=2 时 f 在 (-inf,0) 上严格减
xs = np.linspace(-40, -1e-3, 400001)
okm = all(np.all(np.diff(1 / xs + np.abs(2 * xs - A)) < 0) for A in (-1, 2))
check('E08 method 2: f strictly decreasing on (-inf,0) for a=-1 and a=2', okm)

print()
print(f'{sum(o for _, o in results)}/{len(results)} checks passed')
raise SystemExit(0 if all(o for _, o in results) else 1)
