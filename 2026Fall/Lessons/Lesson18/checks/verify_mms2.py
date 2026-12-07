#!/usr/bin/env python3
"""第十八课 MMS2 例题答案的独立验算。

每个检查从题目条件出发（数值极限、稠密采样、精确符号计算、枚举），
再与讲义答案比较。运行：python3 checks/verify_mms2.py
"""
import math
import sys

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def bisect(g, lo, hi, it=200):
    glo = g(lo)
    for _ in range(it):
        mid = (lo + hi) / 2
        gm = g(mid)
        if (gm > 0) == (glo > 0):
            lo, glo = mid, gm
        else:
            hi = mid
    return (lo + hi) / 2


x, d = sp.symbols('x d', real=True)


# ---------------------------------------------------------------- E01
def e01():
    ok = True
    for f in [x**2, sp.exp(x - 1) + x, 2 * sp.log(x) + sp.sin(x - 1) * 0]:
        assert sp.diff(f, x).subs(x, 1) == 2
        lims = [sp.limit((f.subs(x, 1 + 2 * d) - f.subs(x, 1)) / d, d, 0),
                sp.limit((f.subs(x, 1 + d) - f.subs(x, 1 - d)) / d, d, 0),
                sp.limit((f.subs(x, 1 + d) - f.subs(x, 1)) / ((1 + d) ** 2 - 1), d, 0),
                sp.limit((f.subs(x, 1 - d) - f.subs(x, 1)) / (2 * d), d, 0)]
        ok &= lims == [4, 4, 1, -1]
    check('E01 值为 4 的个数为 2 → B', ok)


# ---------------------------------------------------------------- E02
def e02():
    # V=(3π/64)h^3=30t，数值求 h=4 时的 dh/dt
    hfun = lambda tt: (640 * tt / math.pi) ** (1 / 3)
    t0 = math.pi / 10
    dt = 1e-7
    v = (hfun(t0 + dt) - hfun(t0 - dt)) / (2 * dt)
    # 也由几何直接计算体积：半径 r=3h/8
    V = lambda hh: math.pi * (3 * hh / 8) ** 2 * hh / 3
    ok = abs(hfun(t0) - 4) < 1e-12 and abs(V(4) - 30 * t0) < 1e-9 and abs(v - 40 / (3 * math.pi)) < 1e-6
    check('E02 v=40/(3π)', ok, f'v≈{v:.6f}')


# ---------------------------------------------------------------- E03
def e03():
    ok = True
    for c in [0, 0.3, 1, -2]:
        f = sp.Rational(3, 2) * x + c * sp.sin(sp.pi * x)
        ok &= sp.simplify(f.subs(x, -x) + f) == 0
        ok &= sp.simplify(f + f.subs(x, 2 - x) - 3) == 0
        fp = sp.diff(f, x)
        ok &= sp.simplify(fp.subs(x, x + 2) - fp.subs(x, 2 - x)) == 0
    check('E03 f\'(x+2)=f\'(2-x) 恒成立', ok)


# ---------------------------------------------------------------- E04
def e04():
    ok = True
    for a in [-3, -2, 0, 1.5, -4]:
        for b in [3, 0, -1.7, 5]:
            f = lambda u: u**3 + a * u**2 + b * u
            fp1 = 3 + 2 * a + b
            poly = np.poly1d([1, a, b - fp1, -(f(1) - fp1)])   # f(x)-[f(1)+f'(1)(x-1)]
            roots = [r.real for r in poly.r if abs(r.imag) < 1e-6]
            distinct = sorted(set(round(r, 5) for r in roots))
            ok &= ((len(distinct) == 1) == (a == -3))
    check('E04 a=-3', ok)


# ---------------------------------------------------------------- E05
def e05():
    ds = np.linspace(1e-4, 20, 200001)
    ok = bool(np.all(np.exp(ds) - np.exp(-ds) - 2 * ds > 0))
    rng = np.random.default_rng(5)
    g = lambda u: math.exp(u - 1) + u
    gp = lambda u: math.exp(u - 1) + 1
    for _ in range(3000):
        m = rng.uniform(0.1, 6)
        dd = rng.uniform(1e-3, m - 1e-3) if m > 2e-3 else 1e-3
        kac = (g(m + dd) - g(m - dd)) / (2 * dd)
        ok &= kac > gp(m)
    check('E05 不存在满足条件的三点（弦的斜率大于中点切线斜率）', ok)


# ---------------------------------------------------------------- E06
def e06():
    g = lambda u: np.exp(u) * np.log1p(u)
    s = np.linspace(1e-3, 5, 400)
    S, T = np.meshgrid(s, s)
    ok = bool(np.all(g(S + T) > g(S) + g(T)))
    gpp = sp.diff(sp.exp(x) * sp.log(1 + x), x, 2)
    xs = np.linspace(0, 10, 2001)
    ok &= bool(np.all(sp.lambdify(x, gpp, 'numpy')(xs) > 0))
    check('E06 g(s+t)>g(s)+g(t)，g\'\'>0（x≥0）', ok)


# ---------------------------------------------------------------- E07
def e07():
    xs = np.linspace(-10, 10, 2000001)
    ys = np.linspace(1e-6, 20, 2000001)
    m1 = np.abs(np.exp(xs) - xs).min()
    m2 = np.abs(np.log(ys) - ys).min()
    ok = abs(m1 - 1) < 1e-9 and abs(m2 - 1) < 1e-9
    check('E07 最小值为 2，a∈(-∞,2)', ok, f'min≈{m1 + m2:.9f}')


# ---------------------------------------------------------------- E08
def e08():
    rng = np.random.default_rng(6)
    ok = True
    for _ in range(300):
        a1 = rng.uniform(1.0001, 1.5)
        tt = rng.uniform(0.001, 0.5)
        a = [a1]
        for n in range(1, 6):
            a.append(tt + math.prod(a))
        S = lambda k: sum(a[:k])
        for n in range(1, 6):
            ok &= math.log(a[n - 1]) < a[n - 1] - 1
            if S(n) - n < 700:
                ok &= tt > S(n + 1) - S(n) - math.exp(S(n) - n)
            ok &= sum(math.log(v) for v in a[:n]) < S(n) - n     # 对数形式
    check('E08 ln a_n<a_n-1，t>S_{n+1}-S_n-e^{S_n-n}', ok)


# ---------------------------------------------------------------- E09
def e09():
    xs = np.linspace(1e-3, 50, 500001)
    ok = True
    # 例 1：f(x)=(2-x)e^x；例 2：f(x)=e（常数）；例 3：f(x)=e^{x}·(1+e^{1-x})/2·... 取 f=e^x/2+e/2·e^{(x-1)/2}
    exs = [lambda u: (2 - u) * np.exp(u),
           lambda u: math.e + 0 * u,
           lambda u: 0.5 * np.exp(u) * 0 + math.e * np.exp((u - 1) / 2)]
    for f in exs:
        sol = xs[f(np.log(xs)) < xs]
        ok &= abs(sol.min() - math.e) < 1e-3 and np.all(sol > math.e - 1e-3)
    # 验证三例都满足 f'<f 且 f(1)=e
    us = np.linspace(-20, 20, 4001)
    ok &= bool(np.all((2 - us) * np.exp(us) - (1 - us) * np.exp(us) > 0))
    ok &= bool(np.all(math.e * np.exp((us - 1) / 2) - 0.5 * math.e * np.exp((us - 1) / 2) > 0))
    check('E09 解集 (e,+∞)', ok)


# ---------------------------------------------------------------- E10
def e10():
    ok = 99 * math.log(89) > 89 * math.log(99)
    ok &= (1 + 10 / 89) ** 89 < math.exp(10) < 89 ** 10
    pairs = [(a, b) for a in range(1, 200) for b in range(a + 1, 200) if b * math.log(a) == a * math.log(b) or a ** b == b ** a]
    ok &= pairs == [(2, 4)]
    fp = sp.diff(sp.log(x) / x, x)
    ok &= sp.simplify(fp - (1 - sp.log(x)) / x**2) == 0
    check('E10 89^99>99^89；a^b=b^a 唯一解 (2,4)', ok)


# ---------------------------------------------------------------- E11
def e11():
    a, b = sp.symbols('a b', real=True)
    e = sp.exp(a * x + b)
    ok = sp.solve(sp.Eq(sp.diff(e, x), e), a) == [1]
    # (2) 唯一解 e^x：数值解初值问题 f'=f，f(0)=1 后验证 f(x)f(-x)=1
    hstep = 1e-3
    n = 3000
    ys = [1.0]
    for _ in range(n):    # RK4
        y = ys[-1]
        k1 = y; k2 = y + hstep * k1 / 2; k3 = y + hstep * k2 / 2; k4 = y + hstep * k3
        ys.append(y + hstep * (k1 + 2 * k2 + 2 * k3 + k4) / 6)
    ysn = [1.0]
    for _ in range(n):
        y = ysn[-1]
        k1 = -y; k2 = -(y + hstep * k1 / 2); k3 = -(y + hstep * k2 / 2); k4 = -(y + hstep * k3)
        ysn.append(y + hstep * (k1 + 2 * k2 + 2 * k3 + k4) / 6)   # f(-x) 满足 g'=-g
    ok &= max(abs(p * q - 1) for p, q in zip(ys, ysn)) < 1e-9
    check('E11 a=1 时为自导函数；f(x)f(-x)=1', ok)


# ---------------------------------------------------------------- E12
def e12():
    F = lambda u: u**3 - 3 * u**2 + 2 * u
    x0 = 1 - math.sqrt(3) / 3
    ok1 = abs(3 * x0**2 - 6 * x0 + 2) < 1e-12 and 0 < x0 < 1 and F(0) == F(1) == 0
    check('E12(1) F\'(x) 在 (0,1) 上有零点', ok1)
    xs = np.linspace(1e-3, 30, 3001)
    ok2 = True
    for a in np.linspace(-1, 1.5, 101):
        G = np.log(xs) - (a + 1) + a / xs
        # 全部 m>n 的割线斜率是否 ≤ 1 等价于 G(x)-x 单调不增
        phi = G - xs
        good = bool(np.all(np.diff(phi) <= 1e-12))
        ok2 &= (good == (a >= 0.25 - 1e-12))
    check('E12(2) a∈[1/4,+∞)', ok2)


# ---------------------------------------------------------------- E13
def e13():
    rng = np.random.default_rng(7)
    ok1 = True
    # (1) 偶函数 g=x^2/2 满足约束条件；非偶函数 g=x^2/2+0.1x 在 x2=-x1 处破坏条件
    for _ in range(4000):
        x1, x2 = rng.uniform(-5, 5, 2)
        ok1 &= abs(x1**2 - x2**2) >= abs(x1**2 / 2 - x2**2 / 2) - 1e-12
    x1 = 1.3
    ok1 &= abs(x1**2 - x1**2) < abs((x1**2 / 2 + 0.1 * x1) - (x1**2 / 2 - 0.1 * x1))
    check('E13(1) g 为偶函数（必要性由 x2=-x1）', ok1)
    ok2 = True
    for a in np.linspace(0.2, 2, 37):
        worst = math.inf
        for _ in range(4000):
            x1, x2 = rng.uniform(-3, 3, 2)
            lhs = abs(a * x1 + x1**3 - a * x2 - x2**3)
            rhs = abs(math.sin(x1) - math.sin(x2))
            worst = min(worst, lhs - rhs)
        # 靠近 0 的点对（检验必要性）
        hh = 1e-4
        near = abs(a * hh + hh**3) - abs(math.sin(hh))
        good = worst >= -1e-12 and near >= -1e-15
        ok2 &= (good == (a >= 1 - 1e-12))
    check('E13(2) a∈[1,+∞)', ok2)


if __name__ == '__main__':
    for fn in [e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13]:
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    sys.exit(1 if bad else 0)
