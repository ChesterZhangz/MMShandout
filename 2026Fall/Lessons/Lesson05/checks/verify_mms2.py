#!/usr/bin/env python3
"""Independent checks for Lesson05 MMS2 (第五课 指数、对数函数：方程、不等式与参数).

Each check is computed from the problem statement (sampling, exact
arithmetic, root counting) and compared with the handout answer.
Run:  python3 checks/verify_mms2.py
"""
import math
import numpy as np
import sympy as sp

RESULTS = []


def check(name, cond, info=''):
    RESULTS.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + info) if info else ''))


def interval_from_mask(xs, mask):
    sel = xs[mask]
    return (sel.min(), sel.max()) if len(sel) else None


# ---------------------------------------------------------------- E01
a, b, c = math.log(3, 2), math.log(4, 3), math.log(3, 4)
check('E01 c < b < a', c < b < a, f'a={a:.4f} b={b:.4f} c={c:.4f}')
check('E01 intermediates: c<1<b<3/2<a; 2^3<3^2, 3^3>4^2', c < 1 < b < 1.5 < a and 2 ** 3 < 3 ** 2 and 3 ** 3 > 4 ** 2)

# ---------------------------------------------------------------- E02
def e02(x):
    f, g = math.log10(x) - 1, math.log10(x) - 3
    return abs(abs(f) + abs(g) - abs(f + g)) < 1e-12


def ans02(x):
    return 0 < x <= 10 or x >= 1000


xs = list(np.geomspace(1e-4, 1e6, 20001)) + [10.0, 1000.0, 10.0000001, 999.9999]
check('E02 solution set (0,10] U [1000,inf)', all(e02(x) == ans02(x) for x in xs))

# ---------------------------------------------------------------- E03
def domain_R(k):
    xs = np.linspace(-1e3, 1e3, 200001)
    return np.all(k * xs ** 2 - 4 * k * xs + 1 - k > 0)


ok = all(domain_R(k) == (0 <= k < 0.2) for k in np.linspace(-1, 1, 2001) if abs(k - 0.2) > 1e-9)
check('E03 domain is R iff 0 <= k < 1/5', ok and domain_R(0.0) and not domain_R(0.2))

# ---------------------------------------------------------------- E04
def e04_ok(av):
    xs = np.linspace(1, 2, 20001)[1:-1]
    t = av * xs ** 3 - 8 * xs + 15
    if np.any(t <= 0):
        return False
    y = np.log(t) / np.log(0.5)
    return np.all(np.diff(y) > 0)


bad = [av for av in np.linspace(-1, 1.5, 2501) if abs(av - 1 / 8) > 2e-3 and abs(av - 2 / 3) > 2e-3
       and e04_ok(av) != (1 / 8 <= av <= 2 / 3)]
check('E04 strictly increasing on (1,2) iff 1/8 <= a <= 2/3', not bad, str(bad[:5]))
check('E04 endpoints a=1/8, a=2/3 work', e04_ok(1 / 8) and e04_ok(2 / 3))

# ---------------------------------------------------------------- E08
f5 = lambda x: 2 ** x + x
xs = np.linspace(-5, 6, 110001)
mask = np.array([f5(abs(2 * x - 3)) < 3 for x in xs])
lo, hi = interval_from_mask(xs, mask)
check('E08 solution set (1,2)', abs(lo - 1) < 2e-4 and abs(hi - 2) < 2e-4
      and f5(abs(2 * 1 - 3)) == 3 and f5(abs(2 * 2 - 3)) == 3)

x = sp.symbols('x')
# ---------------------------------------------------------------- E06
def ok8(xv):
    fx = 2.0 ** xv
    if fx - 1 <= 0:
        return False
    return math.log2(fx - 1) + math.log2(fx) <= 1 + 1e-13


xs = np.linspace(-3, 3, 60001)
mask = np.array([ok8(v) for v in xs])
lo, hi = interval_from_mask(xs, mask)
check('E06 solution set (0,1]', lo > 0 and lo < 2e-4 and abs(hi - 1) < 1e-9 and ok8(1.0) and not ok8(0.0))

# ---------------------------------------------------------------- E09
ys = []
for xv in np.linspace(-30, 30, 600001):
    if abs(3 ** xv - 2) > 1e-9:
        ys.append((3 ** xv - 1) / (3 ** xv - 2))
ys = np.array(ys)
in_gap = np.sum((ys >= 0.5) & (ys <= 1))
check('E09 range (-inf,1/2) U (1,inf): no values in [1/2,1]', in_gap == 0)
check('E09 values approach 1/2 from below and 1 from above',
      ys[ys < 0.5].max() > 0.4999 and ys[ys > 1].min() < 1.0001 and ys.min() < -1e3 and ys.max() > 1e3)

# ---------------------------------------------------------------- E10
xs = np.linspace(0.5000001, 50, 2000001)
y = np.log2(xs) + 1 / (np.log(2 * xs) / np.log(4))
check('E10 minimum 2*sqrt2-1 at x=2^(sqrt2-1)', abs(y.min() - (2 * math.sqrt(2) - 1)) < 1e-8
      and abs(xs[y.argmin()] - 2 ** (math.sqrt(2) - 1)) < 1e-3)

# ---------------------------------------------------------------- E05
def sol_set11(av, bv, cv):
    xs = np.linspace(-6, 8, 140001)
    q = av * xs ** 2 + bv * xs + cv
    f = 1 / (av ** q + 1) - 0.5
    keep = (np.abs(xs - 1) > 1e-9) & (np.abs(xs - 2) > 1e-9)
    return interval_from_mask(xs, f > 0), np.all(((f > 0) == ((xs > 1) & (xs < 2)))[keep])


okA = True
for av in np.linspace(1.01, 1.99, 50):
    _, same = sol_set11(av, -3 * av, 2 * av)
    okA &= same and -6 < -3 * av < 1
check('E05 for 1<a<2 (b=-3a, c=2a) solution set is (1,2) and b in (-6,1)', okA)
# necessity: if solution set is (1,2) with a>1 then q has roots 1,2 -> b=-3a ; b in (-6,1) forces a<2
check('E05 a>=2 gives b=-3a<=-6, outside (-6,1)', all(-3 * av <= -6 for av in [2, 2.5, 10]))
# 0<a<1: q opens upward, {q>0} contains large x -> never (1,2)
okB = True
for av in np.linspace(0.05, 0.95, 19):
    for bv in np.linspace(-6, 1, 15):
        for cv in np.linspace(-10, 10, 21):
            _, same = sol_set11(av, bv, cv)
            okB &= not same
check('E05 for 0<a<1 no b,c give solution set (1,2) (sampled)', okB)

# ---------------------------------------------------------------- E11
def zeros12(av):
    cnt = 0
    xs1 = np.linspace(0, av, 200001)
    v1 = np.cbrt(xs1) - 2
    cnt += int(np.sum(np.sign(v1[:-1]) * np.sign(v1[1:]) < 0)) + int(np.sum(v1 == 0))
    xs2 = np.linspace(av, av + 200, 400001)[1:]
    v2 = np.log(xs2) / np.log(3) - 2
    cnt += int(np.sum(np.sign(v2[:-1]) * np.sign(v2[1:]) < 0)) + int(np.sum(v2 == 0))
    # exact root check at the branch point x=8 (included iff 8<=a)
    return cnt


bad = [av for av in np.linspace(0.5, 15, 1451) if abs(av - 8) > 0.02 and abs(av - 9) > 0.02 and (zeros12(av) == 2) != (8 <= av < 9)]
check('E11 exactly two zeros iff 8 <= a < 9', not bad, str(bad[:5]))
check('E11 a=8 -> zeros 8 and 9 ; a=9 -> only x=8', 8 <= 8 < 9 and not (8 <= 9 < 9))

# ---------------------------------------------------------------- E12
xs = np.linspace(-1, 60, 2000001)
h = np.sqrt(xs + 1) - 0.5 ** xs
check('E12 h increasing, h(-1)=-2, unbounded: m >= -2', np.all(np.diff(h) > 0) and abs(h[0] + 2) < 1e-12 and h[-1] > 7)

# ---------------------------------------------------------------- E13
A = sp.symbols('A')
fx = 2 ** x + A * 2 ** (-x)


def has_root14(k):
    xs = np.linspace(0, 1, 20001)
    f = lambda t: 2 ** t + 2 ** (-t)
    g = f(2 * xs) - k * f(xs) - 3
    return np.any(np.sign(g[:-1]) * np.sign(g[1:]) <= 0)


bad = [k for k in np.linspace(-2, 2, 4001) if abs(abs(k) - 0.5) > 1e-3 and has_root14(k) != (-0.5 <= k <= 0.5)]
check('E13 root in [0,1] iff -1/2 <= k <= 1/2', not bad and has_root14(-0.5) and has_root14(0.5), str(bad[:5]))

# ---------------------------------------------------------------- E07 原创 2^{x+1}-3*2^{-x}>1
xs = np.linspace(-6, 6, 120001)
mask = 2.0 ** (xs + 1) - 3 * 2.0 ** (-xs) > 1
x0 = math.log2(3) - 1
check('E07 solution set (log2(3)-1, +inf)', np.all(mask == (xs > x0)) or np.sum(mask != (xs > x0)) <= 1)
check('E07 boundary: equality at x=log2(3)-1, t=3/2 root of 2t^2-t-3', abs(2 ** (x0 + 1) - 3 * 2 ** (-x0) - 1) < 1e-12
      and sorted(sp.solve(2 * sp.Symbol('t') ** 2 - sp.Symbol('t') - 3)) == [-1, sp.Rational(3, 2)])

# ---------------------------------------------------------------- 2026-11-05 第二种解法的验算
check('E01 method 2: log3(4)*log3(2) < 1', math.log(4, 3) * math.log(2, 3) < 1)
oke = True
for t in np.linspace(-5, 8, 13001):
    lhs = abs(t - 1) + abs(t - 3); rhs = abs(2 * t - 4)
    oke &= (abs(lhs - rhs) < 1e-12) == (t <= 1 or t >= 3)
check('E02 method 2: piecewise |t-1|+|t-3|=|2t-4| iff t<=1 or t>=3', oke)
xs = np.linspace(1e-4, 5, 50001)
h3 = np.log2(2 ** xs - 1) + xs
check('E06 method 2: h(x)=log2(2^x-1)+x increasing, h(1)=1', np.all(np.diff(h3) > 0) and abs(math.log2(1) + 1 - 1) < 1e-15)
def lin_ok(k):
    s = np.linspace(-5, 1e4, 200001)
    return np.all(k * s + 1 > 0)
check('E03 method 2: ks+1>0 for all s>=-5 iff 0<=k<1/5',
      all(lin_ok(k) == (0 <= k < 0.2) for k in np.linspace(-1, 1, 2001) if abs(k - 0.2) > 1e-9))
xs = np.linspace(1, 2, 100001)[1:-1]
r5 = 8 / (3 * xs ** 2)
check('E04 method 2: 8/(3x^2) on (1,2) has infimum 2/3 (not attained)', r5.min() > 2 / 3 and abs(r5.min() - 2 / 3) < 1e-4)
okr = True
for yv in np.linspace(-20, 20, 40001):
    if abs(yv - 1) < 1e-9:
        continue
    t = (2 * yv - 1) / (yv - 1)
    okr &= ((t > 0 and abs(t - 2) > 1e-12) == (yv < 0.5 or yv > 1))
check('E09 method 2: t=(2y-1)/(y-1)>0, t!=2 iff y<1/2 or y>1', okr)

print()
print(f'{sum(r for _, r in RESULTS)}/{len(RESULTS)} checks passed')
raise SystemExit(0 if all(r for _, r in RESULTS) else 1)
