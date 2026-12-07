#!/usr/bin/env python3
"""Independent checks for Lesson04 MMS2 (周期性与函数值相等问题).

Each block rebuilds the function from the problem statement (recursion,
symmetry relations, piecewise definitions) and recomputes the printed answer
by exact arithmetic, dense sampling or brute-force root counting.
Run:  python3 verify_mms2.py
"""
import math
from fractions import Fraction

import numpy as np

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS' if ok else 'FAIL'), name, detail)


def count_roots(h, lo, hi, n=400001, tol=1e-12):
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
                fm = h(m)
                if fa * fm <= 0:
                    b = m
                else:
                    a, fa = m, fm
            roots.append((a + b) / 2)
    if abs(ys[-1]) < tol:
        roots.append(xs[-1])
    out = []
    for r in sorted(roots):
        if not out or r - out[-1] > 1e-7:
            out.append(r)
    return out


# ------------------------------------------------------------------ E01
# 2022金山二模 T11: 2S_n=3a_n-1; f(x+1)=(1+f)/(1-f); f(2)=1-sqrt2; f(a_2022).
import sympy as sp
# sequence from the defining relation, exactly (a_n = S_n - S_{n-1})
S_prev, a_seq = 0, []
for n in range(1, 30):
    # 2 S_n = 3 a_n - 1 with S_n = S_prev + a_n  ->  a_n = 2 S_prev + 1
    an = 2 * S_prev + 1
    a_seq.append(an); S_prev += an
ok_seq = all(a_seq[k] == 3 ** k for k in range(len(a_seq)))
r = pow(3, 2021, 4)                               # a_2022 = 3^2021 (mod 4)
t = sp.symbols('t')
M = lambda u: sp.simplify((1 + u) / (1 - u))
ok_m = sp.simplify(M(M(t)) + 1 / t) == 0 and sp.simplify(M(M(M(M(t)))) - t) == 0
vals = {2: 1 - sp.sqrt(2)}
vals[3] = sp.nsimplify(sp.simplify(M(vals[2])))
vals[4] = sp.simplify(M(vals[3])); vals[5] = sp.simplify(M(vals[4])); vals[6] = sp.simplify(M(vals[5]))
ok_p = sp.simplify(vals[6] - vals[2]) == 0
ans = vals[{0: 4, 1: 5, 2: 2, 3: 3}[r]]
check('E01 f(a_2022) = sqrt2 - 1', ok_seq and ok_m and ok_p and r == 3
      and sp.simplify(ans - (sp.sqrt(2) - 1)) == 0, f'3^2021 mod 4 = {r}, f(3) = {ans}')

# ------------------------------------------------------------------ E02
# 2023松江二模 T11: odd, f(x)+f(2-x)=0, f(x)=sqrt(-x) on (-1,0).
# Build f on [-1,1] from the data and oddness, then extend by the relation
# f(x) = -f(2-x) and oddness only (no period assumed), via recursion on |x|.
def f2(t, depth=0):
    if -1 < t < 0:
        return math.sqrt(-t)
    if 0 < t < 1:
        return -math.sqrt(t)
    if t == 0:
        return 0.0
    if t == 1 or t == -1:
        return 0.0 if t == 1 else -0.0      # f(1)+f(1)=0 from x=1
    if t > 1:
        return -f2(2 - t, depth + 1)        # f(t) = -f(2-t)
    return -f2(-t, depth + 1)               # oddness
import sys
sys.setrecursionlimit(20000)
ok2 = all(abs(f2(t) + f2(2 - t)) < 1e-12 and abs(f2(-t) + f2(t)) < 1e-12
          for t in np.linspace(-9.3, 9.3, 1861) if abs(t - round(t)) > 1e-9)
ans2 = f2(2023.0) + f2(2023 / 2)
check('E02 f(2023)+f(2023/2) = sqrt2/2', ok2 and abs(ans2 - math.sqrt(2) / 2) < 1e-12, f'{ans2}')

# ------------------------------------------------------------------ E03
# 2022静安一模 T12: even, period 2, f=2x on [2,3]; f on [0,2] = 6-2|x-1|.
def f3(t):
    r = t - 2 * math.floor(t / 2)            # reduce to [0,2)
    # use only the data on [2,3] plus evenness and period 2
    if r <= 1:
        return 2 * (r + 2)                   # r+2 in [2,3]
    return 2 * (4 - r)                       # f(r)=f(-r)=f(4-r), 4-r in (2,3]
ok3 = all(abs(f3(t) - f3(-t)) < 1e-12 and abs(f3(t + 2) - f3(t)) < 1e-12
          for t in np.linspace(-5, 5, 2001))
ok3 &= all(abs(f3(t) - 2 * t) < 1e-12 for t in np.linspace(2, 3, 101) if t < 3)
ok3 &= all(abs(f3(t) - (6 - 2 * abs(t - 1))) < 1e-12 for t in np.linspace(0, 2, 2001) if t < 2)
ok3 &= abs(f3(2.0) - 4) < 1e-12
check('E03 f(x) = 6-2|x-1| on [0,2]', ok3)

# ------------------------------------------------------------------ E04
# 2021青浦二模 T10: forced zeros in (0,6) and an example with exactly 7.
forced = set()
Z = {Fraction(0), Fraction(2)}            # f(0)=0 (odd), f(2)=0 (given)
for _ in range(6):                        # close under x->-x and x->x+-3
    new = set()
    for z in Z:
        new |= {-z, z + 3, z - 3}
    Z |= {z for z in new if -12 <= z <= 12}
Z |= {Fraction(3, 2) + 3 * k for k in range(-4, 5)}   # f(3/2)=f(-3/2)=-f(3/2)
forced = sorted(z for z in Z if 0 < z < 6)
ex = lambda t: math.sin(2 * math.pi * t / 3) * (2 * math.cos(2 * math.pi * t / 3) + 1)
okex = all(abs(ex(-t) + ex(t)) < 1e-12 and abs(ex(t + 3) - ex(t)) < 1e-9
           for t in np.linspace(-6, 6, 1201)) and abs(ex(2)) < 1e-12
zeros_ex = count_roots(ex, 1e-9, 6 - 1e-9, n=600001, tol=1e-12)
check('E04 at least 7 zeros, attained by an example',
      [float(z) for z in forced] == [1, 1.5, 2, 3, 4, 4.5, 5] and okex and len(zeros_ex) == 7,
      f'forced={[str(z) for z in forced]}, example zeros={np.round(zeros_ex, 6)}')

# ------------------------------------------------------------------ E05
# f period 4, f=|x| on [-2,2); g(x)=f(2x-1).
def f5(t):
    r = t - 4 * math.floor((t + 2) / 4)      # reduce to [-2,2)
    return abs(r)
g5 = lambda t: f5(2 * t - 1)
okp = all(abs(g5(t + 2) - g5(t)) < 1e-12 for t in np.linspace(-5, 5, 2001))
# no positive period below 2 (test candidates on a grid)
cands = [P for P in np.linspace(0.01, 1.99, 199)
         if all(abs(g5(t + P) - g5(t)) < 1e-9 for t in np.linspace(-3, 3, 601))]
roots5 = count_roots(lambda t: g5(t) - 0.5, 0, 4, n=400001)
check('E05 least period 2; roots of g=1/2 on [0,4] sum to 6',
      okp and not cands and len(roots5) == 4 and abs(sum(roots5) - 6) < 1e-8,
      f'roots={np.round(roots5, 8)}')

# ------------------------------------------------------------------ E06
# even, period 2, f=x on [0,1]; f(x)=k(x+1) has exactly 4 roots on [-1,3].
def f6(t):
    r = t - 2 * math.floor((t + 1) / 2)      # reduce to [-1,1)
    return abs(r)
def nr6(k):
    return len(count_roots(lambda t: f6(t) - k * (t + 1), -1, 3, n=40001, tol=1e-12))
ks = np.round(np.arange(-0.5, 1.2001, 0.0125), 6)
good6 = [k for k in ks if nr6(k) == 4]
check('E06 k in (0, 1/4]', good6 and min(good6) > 0 and abs(max(good6) - 0.25) < 1e-12
      and nr6(1e-4) == 4 and nr6(0) == 2 and nr6(0.25) == 4 and nr6(0.2501) == 3,
      f'[{min(good6)}, {max(good6)}]')

# ------------------------------------------------------------------ E07
# 2022松江二模 T12: g odd, g(2+x)=g(2-x), g=log2(x+1) on [0,2]; f=2^{-|x-2|}.
def g7(t):
    # hypotheses give g(x+4) = g(2+(x+2)) = g(2-(x+2)) = g(-x) = -g(x), hence
    # period 8; the two defining relations are re-checked on a sample below.
    r = t - 8 * math.floor(t / 8)            # [0,8)
    sgn = 1
    if r >= 4:
        r, sgn = r - 4, -1
    return sgn * (math.log2(r + 1) if r <= 2 else math.log2(5 - r))
ok7 = all(abs(g7(-t) + g7(t)) < 1e-12 and abs(g7(2 + t) - g7(2 - t)) < 1e-12
          for t in np.linspace(-20, 20, 4001))
ok7 &= all(abs(g7(t) - math.log2(t + 1)) < 1e-12 for t in np.linspace(0, 2, 201))
f7 = lambda t: 2.0 ** (-abs(t - 2))
# Hump k=0: [0,4] counted directly (all values are of moderate size).
n0 = len(count_roots(lambda t: f7(t) - g7(t), 0, 4, n=400001, tol=0))
# On (8k+4, 8k+8) g<=0<f: no roots (checked on a sample of k).
neg_ok = all(g7(t) <= 0 for k in (0, 1, 7, 100, 252) for t in np.linspace(8 * k + 4, 8 * k + 8, 801))
# Humps k>=1: f is below 1e-600 for large k, so count in the variable
# y = log2 g, where the equation stays well scaled.
#   rising  x = 8k+s, s=2^(2^y)-1 in (0,2]:  y + 2^(2^y) - 3 + 8k = 0
#   falling x = 8k+4-s, s in [0,2):          y - 2^(2^y) + 3 + 8k = 0
ymax = math.log2(math.log2(3))
def nsign(func, lo, hi, n=200001):
    ys = np.linspace(lo, hi, n)
    v = func(ys)
    return int(np.sum(np.sign(v[:-1]) * np.sign(v[1:]) < 0))
tot = n0
for k in range(1, 253):
    lo_y = -(8 * k + 40)
    r1 = nsign(lambda y: y + 2.0 ** (2.0 ** y) - 3 + 8 * k, lo_y, ymax)
    # the right end s=2 (y=ymax) belongs to the rising part only
    r2 = nsign(lambda y: y - 2.0 ** (2.0 ** y) + 3 + 8 * k, lo_y, ymax - 1e-12)
    tot += r1 + r2
check('E07 number of roots on [0,2022] = 506', ok7 and neg_ok and n0 == 2 and tot == 506,
      f'hump0={n0}, total={tot}')

# ------------------------------------------------------------------ E08
# 2023徐汇二模 T15: f=-x^2-2x (x<=0), |ln x| (x>0).
def f8(x):
    return -x * x - 2 * x if x <= 0 else abs(math.log(x))
def roots8(c):
    r = set()
    if c <= 1:                                           # left piece: x^2+2x+c=0, x<=0
        d = math.sqrt(1 - c)
        r |= {round(-1 + s_ * d, 9) for s_ in (-1, 1) if -1 + s_ * d <= 1e-12}
    if c >= 0:
        r |= {round(math.exp(-c), 9), round(math.exp(c), 9)}
    return r
okN = ([len(roots8(c)) for c in (-3, -0.5, 0, 0.3, 0.9, 1, 1.5, 4)] == [1, 1, 3, 4, 4, 3, 2, 2]
       and all(abs(f8(x) - c) < 1e-6 for c in (-0.5, 0, 0.3, 1, 2) for x in roots8(c)))
# (1) four roots iff 0<a<1, product = a
ok1 = all((len(roots8(c)) == 4) == (0 < c < 1) for c in np.linspace(-2, 3, 501))
ok1 &= all(abs(np.prod(sorted(roots8(c))) - c) < 1e-6 for c in np.linspace(0.01, 0.99, 99))
# (2) counts of distinct roots of f^2-(a+1/a)f+1=0
counts = set()
for a in list(np.linspace(-5, 5, 1001)) + [1.0, -1.0]:
    if abs(a) < 1e-9:
        continue
    counts.add(len(roots8(a) | roots8(1 / a)))
check('E08 N(c) table; (1) true with product a in (0,1); (2) counts are {1,2,3,6} -> C',
      okN and ok1 and counts == {1, 2, 3, 6}, str(sorted(counts)))

# ------------------------------------------------------------------ E09
# 上海中学 T10 (shared with MMS1): range (0,1/3).
def f9(t):
    return abs(math.log(t, 3)) if t < 3 else 4 - t
vals9 = []
okk = True
for tv in np.linspace(-0.5, 1.5, 2001):
    pre = []
    for c in (3 ** (-tv), 3 ** tv):
        if 0 < c < 3 and abs(f9(c) - tv) < 1e-12:
            pre.append(round(c, 12))
    if 4 - tv >= 3:
        pre.append(round(4 - tv, 12))
    pre = sorted(set(pre))
    if len(pre) == 3:
        okk &= 0 < tv < 1
        a_, b_, c_ = pre
        vals9.append(f9(a_) * f9(c_) / (a_ * b_ * c_))
    elif 0 < tv < 1:
        okk = False
check('E09 range (0,1/3)', okk and 0 < min(vals9) < 1e-5 and 1 / 3 - 1e-3 < max(vals9) < 1 / 3)

# ------------------------------------------------------------------ E10
# 2021嘉定二模 T11: x/(2x^2+8) on [2,inf), (1/2)^{|x-a|} on (-inf,2).
xs = np.linspace(2, 400, 200001)
fx = xs / (2 * xs ** 2 + 8)
okr = abs(fx.max() - 1 / 8) < 1e-12 and fx.argmax() == 0 and fx.min() > 0
def unique10(a):
    for k in range(1, 401):
        tv = (1 / 8) * k / 400
        dd = math.log2(1 / tv)
        pre = {round(a - dd, 12)} | ({round(a + dd, 12)} if dd > 0 else set())
        if len([p for p in pre if p < 2 - 1e-12]) != 1:
            return False
    return True
agrid = np.round(np.arange(-4, 8.0001, 0.05), 10)
good10 = [a for a in agrid if unique10(a)]
check('E10 a in [-1,5)', okr and abs(min(good10) + 1) < 1e-9 and abs(max(good10) - 4.95) < 1e-9
      and len(good10) == len(np.arange(-1, 5, 0.05)) and unique10(-1) and not unique10(5),
      f'[{min(good10)}, {max(good10)}]')

# ------------------------------------------------------------------ E11
# period 2, f=|x-1| on [0,2); f(f(x)) = 1/2 and = a on [0,4).
def f11(t):
    r = t - 2 * math.floor(t / 2)
    return abs(r - 1)
r11 = count_roots(lambda t: f11(f11(t)) - 0.5, 0, 4 - 1e-12, n=400001)
ok11 = np.allclose(r11, [0.5, 1.5, 2.5, 3.5], atol=1e-8)
def n11(a):
    rr = count_roots(lambda t: f11(f11(t)) - a, 0, 4, n=80001, tol=1e-12)
    return len([r for r in rr if r < 4 - 1e-9])
ok11 &= n11(0) == 2 and n11(1) == 2 and all(n11(a) == 4 for a in (0.1, 0.37, 0.5, 0.9))
ok11 &= all(n11(a) == 0 for a in (-0.2, 1.3))
check('E11 solution set {1/2,3/2,5/2,7/2}; counts 4 / 2 / 0', ok11)

# ------------------------------------------------------------------ E12
# even, f(x+2)=f(x), f=x^2+1 on [0,1].
def f12(t):
    r = t - 2 * math.floor((t + 1) / 2)      # [-1,1)
    return r * r + 1
v1, v2, v3 = f12(-7 / 3), f12(17 / 4), f12(math.sqrt(5))
xs = np.linspace(0, 4, 400001)
sel = np.array([f12(t) > 10 / 9 + 1e-15 for t in xs])
# compare with (1/3,5/3) U (7/3,11/3)
pred = ((xs > 1 / 3) & (xs < 5 / 3)) | ((xs > 7 / 3) & (xs < 11 / 3))
mism = np.sum(sel != pred)
check('E12 f(sqrt5) < f(17/4) < f(-7/3); solution set (1/3,5/3)U(7/3,11/3)',
      v3 < v2 < v1 and mism <= 4, f'{v3:.6f} < {v2:.6f} < {v1:.6f}; grid mismatches {mism}')

# ------------------------------------------------------------------ E13
# period 2, f=x on [0,2); f(3x-1) < f(x) on [0,2).
def f13(t):
    return t - 2 * math.floor(t / 2)
xs = np.linspace(0, 2, 600001)[:-1]
sel = np.array([f13(3 * t - 1) < f13(t) for t in xs])
pred = ((xs >= 1 / 3) & (xs < 1 / 2)) | ((xs >= 1) & (xs < 3 / 2)) | ((xs >= 5 / 3) & (xs < 2))
mism = int(np.sum(sel != pred))
# exact endpoint behaviour
ends = [(Fraction(1, 3), True), (Fraction(1, 2), False), (Fraction(1), True),
        (Fraction(3, 2), False), (Fraction(5, 3), True)]
def f13q(t):
    return t - 2 * math.floor(t / 2)
oke = all((f13q(3 * t - 1) < f13q(t)) == want for t, want in ends)
check('E13 [1/3,1/2) U [1,3/2) U [5/3,2)', mism <= 6 and oke, f'grid mismatches {mism}')

# ---- 解法二等新增推导中的数值 ----
# E01 解法二：整数点处的函数值 f(3)~f(6)
v = [1 - sp.sqrt(2)]
for _ in range(4):
    v.append(sp.nsimplify(sp.radsimp((1 + v[-1]) / (1 - v[-1]))))
check('E01 method 2: f(3..6) = sqrt2-1, sqrt2+1, -(sqrt2+1), 1-sqrt2',
      [sp.simplify(t) for t in v[1:]] == [sp.sqrt(2) - 1, sp.sqrt(2) + 1, -sp.sqrt(2) - 1, 1 - sp.sqrt(2)])
# E04 解法二：零点 2 关于对称中心 (3k/2,0) 的对称点
zs = {Fraction(2)}
for _ in range(4):
    zs |= {Fraction(3 * k, 1) - z for z in zs for k in range(-4, 5)} | {Fraction(3 * k, 2) for k in range(-8, 9)}
check('E04 method 2: zeros in (0,6) from the centres are 1,3/2,2,3,4,9/2,5',
      sorted(z for z in zs if 0 < z < 6) == [Fraction(1), Fraction(3, 2), Fraction(2), Fraction(3), Fraction(4), Fraction(9, 2), Fraction(5)])
# E05 解法二：[0,2) 上 g=1/2 的根为 1/4、3/4
def f05(u):
    r = (u + 2) % 4 - 2
    return abs(r)
xs = np.linspace(0, 2, 800001)[:-1]
gv = np.array([f05(2 * x - 1) for x in xs])
roots = xs[:-1][np.sign(gv[:-1] - 0.5) != np.sign(gv[1:] - 0.5)]
roots = [r for i, r in enumerate(roots) if i == 0 or r - roots[i - 1] > 1e-4]
check('E05 method 2: roots of g=1/2 on [0,2) are 1/4, 3/4', len(roots) == 2 and abs(roots[0] - 0.25) < 1e-5 and abs(roots[1] - 0.75) < 1e-5)
# E06 解法二：比较端点高低得到的根数与逐段求根一致
def f06(x):
    r = (x + 1) % 2 - 1
    return abs(r)
def cnt_brute(k):
    sols = set()
    for lo, hi, a, b in ((-1, 0, -1, 0), (0, 1, 1, 0), (1, 2, -1, 2), (2, 3, 1, -2)):   # f=a x+b
        if abs(a - k) < 1e-15:
            continue
        x = (k - b) / (a - k)
        if lo - 1e-12 <= x <= hi + 1e-12:
            sols.add(round(x, 9))
    return len(sols)
def cnt_ends(k):
    c = 1 + (2 * k <= 1) + (2 * k <= 1) + (4 * k <= 1) - (abs(2 * k - 1) < 1e-15)
    return c
ks = [k for k in np.round(np.arange(0.01, 2, 0.01), 2)] + [0.25, 0.5]
check('E06 method 2: endpoint comparison gives the same counts', all(cnt_brute(k) == cnt_ends(k) for k in ks))
# E10 解法二：s>=3 时 a-s<2<=a+s 恒成立当且仅当 -1<=a<5
okm = all((all(A - s_ < 2 <= A + s_ for s_ in np.linspace(3, 60, 571))) == (-1 <= A < 5)
          for A in np.round(np.arange(-4, 8.001, 0.25), 2))
check('E10 method 2: a-s<2<=a+s for all s>=3 iff a in [-1,5)', okm)
# E11 解法二：f(f(x)) = 1 - f(x)
def f11(x):
    return abs((x % 2) - 1)
check('E11 method 2: f(f(x)) = 1 - f(x)', all(abs(f11(f11(x)) - (1 - f11(x))) < 1e-12 for x in np.linspace(-5, 5, 10001)))

print()
print(f'{sum(o for _, o in results)}/{len(results)} checks passed')
raise SystemExit(0 if all(o for _, o in results) else 1)
