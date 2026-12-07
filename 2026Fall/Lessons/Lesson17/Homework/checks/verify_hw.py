#!/usr/bin/env python3
"""第十七课课后作业（MMS1、MMS2）每题答案的独立验算．

    python3 -I checks/verify_hw.py

每项断言通过时打印 PASS，全部通过时以 0 退出．
"""
import math
import sys

import numpy as np
import sympy as sp

x, t, a, u = sp.symbols('x t a u', real=True)
E = math.e
results = []


def brentq(fun, lo, hi, it=200):
    """二分法求 fun 在 [lo, hi] 内的零点（端点异号）．"""
    flo = fun(lo)
    for _ in range(it):
        mid = (lo + hi) / 2
        fm = fun(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name)


def count_roots(fun, lo, hi, n=400001):
    """在 (lo, hi) 内按变号计数零点（采样法）．"""
    xs = np.linspace(lo, hi, n)
    ys = fun(xs)
    s = np.sign(ys)
    s = s[s != 0]
    return int(np.sum(s[1:] != s[:-1]))


# ===================== MMS1 =====================
# 1.1 2024静安二模T11：f=sqrt(x)(x-a) 在 [0,2] 上最小值为 -2，a=3
def min_on(aa):
    xs = np.linspace(0, 2, 200001)
    return np.min(np.sqrt(xs) * (xs - aa))


check('MMS1-1.1 a=3 时最小值为 -2', abs(min_on(3) + 2) < 1e-8)
aa_grid = np.linspace(0.01, 5.99, 599)
sols = [aa for aa in aa_grid if abs(min_on(aa) + 2) < 2e-2]
check('MMS1-1.1 (0,6) 内只有 a=3 使最小值为 -2', all(abs(s - 3) < 0.05 for s in sols) and sols)
check('MMS1-1.1 a=3 符号解', sp.solve(sp.Eq(-(2 * a / 3) * sp.sqrt(a / 3), -2), a) == [3])

# 1.2 2026闵行一模T12：sup(4lnx - x) = 8ln2-4；(aL+1/a)^2 的最小值为 4L
L = sp.symbols('L', positive=True)
A = sp.symbols('A', positive=True)
expr = (A * L + 1 / A) ** 2
crit = sp.solve(sp.diff(A * L + 1 / A, A), A)
check('MMS1-1.2 (aL+1/a)^2 最小值为 4L', sp.simplify(expr.subs(A, crit[0]) - 4 * L) == 0)
xs = np.linspace(1.0001, 200, 2000001)
check('MMS1-1.2 sup(4lnx-x) = 8ln2-4 于 x=4',
      abs(np.max(4 * np.log(xs) - xs) - (8 * math.log(2) - 4)) < 1e-6
      and abs(xs[np.argmax(4 * np.log(xs) - xs)] - 4) < 1e-3)
rng = np.random.default_rng(1)
ok = True
for _ in range(20000):  # 随机抽样：不属于任意 M_a 的点都满足 y-x<8ln2-4
    xx = 1 + rng.random() * 50
    yy = 4 * math.log(xx) - rng.random() * 10
    ok &= (yy - xx < 8 * math.log(2) - 4 + 1e-12)
check('MMS1-1.2 补集中 y-x 均小于 8ln2-4', ok)

# 1.3 2025松江二模T16：极大值点 x_n = n + 1/(4(n+1)^2)，k ∈ [73/36, 193/64)


def f_sj(xv):
    n = math.ceil(xv) - 1
    r = xv - n
    return math.sqrt(r) - r + 1 - n * xv + n * (n + 1) / 2


def f_sj_rec(xv):
    if xv <= 1:
        return math.sqrt(xv) - xv + 1
    return f_sj_rec(xv - 1) - (xv - 1)


check('MMS1-1.3 闭式与递推一致',
      all(abs(f_sj(v) - f_sj_rec(v)) < 1e-9 for v in np.linspace(0.01, 5, 997)))
grid = np.linspace(1e-6, 4, 4000001)
vals = np.array([f_sj(v) for v in grid[::10]])
g2 = grid[::10]
maxima = [g2[i] for i in range(1, len(vals) - 1) if vals[i] > vals[i - 1] and vals[i] > vals[i + 1]]
expected = [1 / 4, 17 / 16, 73 / 36, 193 / 64]
check('MMS1-1.3 前四个极大值点为 1/4,17/16,73/36,193/64',
      len(maxima) == 4 and all(abs(m - e) < 2e-4 for m, e in zip(maxima, expected)))
check('MMS1-1.3 x=1,2,3 为极小值点',
      all(f_sj(n) < f_sj(n - 1e-4) and f_sj(n) < f_sj(n + 1e-6) for n in (1, 2, 3)))
check('MMS1-1.3 原选项 ② 的右端点 3 小于第四个极大值点 193/64', 3 < 193 / 64)

# 2.1 2026静安一模T16：①真 ②假，选 B


def zeros_jingan(aa):
    fun = lambda xv: np.log(xv + 1) + aa * xv / (xv + 1)
    return count_roots(fun, -1 + 1e-12, -1e-9, 2000001)


ok1 = all(zeros_jingan(aa) == 1 for aa in (-0.9, -0.5, -0.1, -0.01))
ok2 = all(zeros_jingan(aa) == 0 for aa in (-3, -1.5, -1, 0, 0.5, 2))
check('MMS1-2.1 ① a∈(-1,0) 恰一个零点，其余无零点', ok1 and ok2)
phi = (sp.sqrt(5) + 1) / 2
fx = sp.log(x + 1) + a * x / (x + 1)
lhs = sp.diff(fx, x) - fx
rhs = (sp.sqrt(5) - 1) / 2 - sp.log(phi)
check('MMS1-2.1 ② x=(√5-1)/2 对任意 a 为解',
      all(abs(float((lhs - rhs).subs({x: (sp.sqrt(5) - 1) / 2, a: av}))) < 1e-12 for av in (0.3, 1, 7)))
check('MMS1-2.1 ② x=(-1-√5)/2 不在定义域 (-1,+∞)', float((-1 - sp.sqrt(5)) / 2) < -1)

# 2.2 2026黄浦一模T21(3)：a∈[1/e,1]
c = E / (E - 1)


def fprime_min(aa):
    xs = np.linspace(1e-4, 60, 600001)
    return np.min(aa * (xs - c) - np.log(xs) + c - 1)


inside = [1 / E, 0.4, 0.6, 0.8, 1.0]
outside = [0.3, 1 / E - 0.01, 1.01, 1.5, 0.0, -0.5]
check('MMS1-2.2 a∈[1/e,1] 时 f\'(x)≥0',
      all(fprime_min(aa) > -1e-6 for aa in inside))
check('MMS1-2.2 a∉[1/e,1] 时 f\'(x) 取负值',
      all(fprime_min(aa) < -1e-4 for aa in outside))
psi = sp.log(a) + sp.E / (sp.E - 1) * (1 - a)
check('MMS1-2.2 ψ(1/e)=ψ(1)=0',
      sp.simplify(psi.subs(a, 1 / sp.E)) == 0 and sp.simplify(psi.subs(a, 1)) == 0)
# 直接检验 f(x+t)≥f(x)
fH = lambda xv, aa: 0.5 * aa * (xv - c) ** 2 - xv * (np.log(xv) - c)
xs = np.linspace(0.01, 30, 30000)
check('MMS1-2.2 a=1/e、a=1 时 f 在 (0,+∞) 上单调不减',
      all(np.all(np.diff(fH(xs, aa)) >= -1e-12) for aa in (1 / E, 1.0)))

# 3.1 2026奉贤一模T21(1)：a=e/2
x0 = sp.exp(-sp.Rational(1, 2))
aval = sp.E / 2
check('MMS1-3.1 a=e/2, x0=e^{-1/2} 为 Ω 点',
      sp.simplify(aval * x0 ** 2 - 1 - sp.log(x0)) == 0 and sp.simplify(2 * aval * x0 - 1 / x0) == 0)

# 3.2 2026奉贤一模T21(3)：对任意 a>0 存在 b>0
h = x ** 2 * (3 - x) / (1 - x)
check('MMS1-3.2 h\'(x) = 2x(x^2-3x+3)/(1-x)^2',
      sp.simplify(sp.diff(h, x) - 2 * x * (x ** 2 - 3 * x + 3) / (1 - x) ** 2) == 0)
ok = True
for av in (0.001, 0.5, 1, 10, 1000):
    hn = sp.lambdify(x, h - av)
    xr = brentq(hn, 1e-12, 1 - 1 / (2 * av + 2))
    bv = 2 * xr ** 3 * math.exp(-xr) / (1 - xr)
    F1 = -xr ** 2 + av - bv * math.exp(xr) / xr
    F2 = -2 * xr - bv * math.exp(xr) * (xr - 1) / xr ** 2
    ok &= bv > 0 and abs(F1) < 1e-8 and abs(F2) < 1e-8 and 0 < xr < 1
check('MMS1-3.2 对若干 a>0 构造出 b>0 与 Ω 点', ok)

# ===================== MMS2 =====================
# 1.1 2025奉贤二模T15：选 C
xs = np.linspace(-30, 30, 600001)
pA = -np.exp(-xs) * np.exp(xs)
pB = np.cos(xs) * np.sin(-xs)
pC = (np.exp(xs) - np.exp(-xs)) * (np.exp(-xs) + np.exp(xs))
pD = xs / (xs ** 2 + 1) * 0.5 * np.log(xs ** 2 + 1)
check('MMS2-1.1 A、B、D 取不到 1',
      np.all(np.abs(pA - 1) > 0.5) and np.max(pB) <= 0.5 + 1e-12 and np.max(pD) < 0.4)
xC = 0.5 * math.log((1 + math.sqrt(5)) / 2)
check('MMS2-1.1 C 在 x0=½ln((1+√5)/2) 处取到 1',
      abs((math.exp(xC) - math.exp(-xC)) * (math.exp(-xC) + math.exp(xC)) - 1) < 1e-12)

# 1.2 格致T21(1)(2)
tt = sp.solve(sp.Eq(-sp.exp(t), sp.exp(t) * (0 - t)), t)
check('MMS2-1.2(a) 过 O 作 y=e^x 的切线只有切点 t=1', tt == [1])
hB = lambda tv: (tv + np.pi / 2) * np.sin(tv) + np.cos(tv) - np.pi
ts = np.linspace(-np.pi / 2 + 1e-6, np.pi / 2 - 1e-4, 2000001)
hs = hB(ts)
check('MMS2-1.2(b) h(t) 严格增且 h(t)<0 于 (-π/2,π/2)，k=0',
      np.all(hs < 0) and abs(hB(np.pi / 2)) < 1e-12
      and sp.simplify(sp.diff((t + sp.pi / 2) * sp.sin(t) + sp.cos(t) - sp.pi, t)
                      - (t + sp.pi / 2) * sp.cos(t)) == 0)

# 2.1 2024徐汇二模T8：m=-2，n=-5，m+n=-7
m, n = sp.symbols('m n', real=True)
fX = x ** 3 + 2 * m * x ** 2 - n * x + m
solX = sp.solve([sp.diff(fX, x).subs(x, 1), fX.subs(x, 1)], [m, n], dict=True)
check('MMS2-2.1 方程组唯一解 m=-2, n=-5', solX == [{m: -2, n: -5}])
dX = sp.diff(fX, x).subs({m: -2, n: -5})
check('MMS2-2.1 f\'(x) 在 x=1 两侧变号，m+n=-7',
      dX.subs(x, 0.9) > 0 and dX.subs(x, 1.1) < 0 and -2 + (-5) == -7)

# 2.2 2025徐汇一模T9：a<-2√2
def n_extrema(aa):
    qs = np.linspace(1e-6, 50, 500001)
    return count_roots(lambda v: 2 * v ** 2 + aa * v + 1, 1e-6, 50)


check('MMS2-2.2 a<-2√2 时两个极值点',
      all(n_extrema(aa) == 2 for aa in (-2 * math.sqrt(2) - 1e-3, -3, -10)))
check('MMS2-2.2 a≥-2√2 时无两个极值点',
      all(n_extrema(aa) < 2 for aa in (-2 * math.sqrt(2) + 1e-3, -2, 0, 3, 10)))

# 2.3 2026松江一模T21(1)(2)
fS = x - 1 - sp.log(x)
check('MMS2-2.3(a) f\'(x)=(x-1)/x ≥0 于 [1,∞)',
      sp.simplify(sp.diff(fS, x) - (x - 1) / x) == 0)
ok = True
for av in (0.01, 0.05, 0.12):
    ok &= count_roots(lambda v: 2 * v ** 2 - v + av, 1e-6, 5) == 2
for av in (0.125 + 1e-4, 0.2, 1, 5):
    ok &= count_roots(lambda v: 2 * v ** 2 - v + av, 1e-6, 5) == 0
check('MMS2-2.3(b) 0<a<1/8 时 g 有极大值与极小值，a≥1/8 时没有', ok)

# 3.1 宁波T13：a>0
def n_zeros_nb(aa):
    fun = lambda v: v * np.exp(v) - aa * v - aa
    return count_roots(fun, -60, 10, 2000001)


check('MMS2-3.1 a>0 时两个零点', all(n_zeros_nb(aa) == 2 for aa in (0.01, 0.5, 1, 5, 50)))
check('MMS2-3.1 a≤0 时一个零点', all(n_zeros_nb(aa) == 1 for aa in (0, -0.1, -1, -10)))
check('MMS2-3.1 h\'(x)=e^x(x^2+x+1)/(x+1)^2',
      sp.simplify(sp.diff(x * sp.exp(x) / (x + 1), x) - sp.exp(x) * (x ** 2 + x + 1) / (x + 1) ** 2) == 0)

bad = [n for n, okk in results if not okk]
print(f'{len(results) - len(bad)}/{len(results)} checks passed')
sys.exit(1 if bad else 0)
