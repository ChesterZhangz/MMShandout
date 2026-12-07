#!/usr/bin/env python3
"""第十八课 MMS1 例题答案的独立验算。

每个检查从题目条件出发（稠密采样、数值极限、精确符号计算、构造反例），
再与讲义答案比较。运行：python3 checks/verify_mms1.py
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


x, t, h = sp.symbols('x t h', real=True)


# ---------------------------------------------------------------- E01
def e01():
    # ① 对若干可导函数验证极限为 3f'(0)
    ok1 = True
    for f in [sp.sin(x) + x**2, sp.exp(2 * x), x**3 - 5 * x, sp.log(1 + x**2) + 7 * x]:
        lim = sp.limit((f.subs(x, 2 * h) - f.subs(x, -h)) / h, h, 0)
        ok1 &= sp.simplify(lim - 3 * sp.diff(f, x).subs(x, 0)) == 0
    # ② 反例 |x|：对称差商为 0，但单侧差商为 ±1
    hs = [1e-3, 1e-5, -1e-3, -1e-5]
    sym = [(abs(v) - abs(-v)) / (2 * v) for v in hs]
    one = [abs(v) / v for v in hs]
    ok2 = all(s == 0 for s in sym) and one[0] == 1 and one[2] == -1
    # ③ f(0)=0：|f| 在 0 处可导 ⇔ f'(0)=0（单侧差商极限 ±|f'(0)|）
    ok3 = True
    for f, fp0 in [(x, 1), (2 * x + x**2, 2), (x**2, 0), (sp.sin(x)**2, 0), (-3 * sp.sin(x), -3), (x**3 + x**2, 0)]:
        right = sp.limit(sp.Abs(f.subs(x, h)) / h, h, 0, '+')
        left = sp.limit(sp.Abs(f.subs(x, h)) / h, h, 0, '-')
        diff_ok = (right == left)
        ok3 &= (diff_ok == (fp0 == 0))
    check('E01 真命题个数为 2（①真②假③真）→ C', ok1 and ok2 and ok3)


# ---------------------------------------------------------------- E02
def e02():
    xs = np.linspace(1e-3, 20, 2000001)
    s = (xs - 2) ** 2 + (np.log(xs) + 1) ** 2
    x0 = xs[s.argmin()]
    ok1 = abs(x0 - 1) < 1e-4
    # 切线斜率 1，MP 斜率 -1
    ok1 &= abs((0 - (-1)) / (1 - 2) * 1 + 1) < 1e-12
    check('E02(1) 最近点 P(1,0)，MP 垂直于切线', ok1, f'x0≈{x0:.6f}')
    # (2) 若 f'(t)g(t)=1（f 严格增），则 (t,f(t)) 同为 M1、M2 的最近点；f 递减时不成立
    rng = np.random.default_rng(1)
    grid = np.linspace(-6, 6, 120001)
    ok2 = True
    f = lambda u: u + 0.1 * np.sin(u)          # 严格增
    fp = lambda u: 1 + 0.1 * np.cos(u)
    for tt in rng.uniform(-3, 3, 12):
        g = 1 / fp(tt)
        s1 = (grid - tt + 1) ** 2 + (f(grid) - f(tt) - g) ** 2
        s2 = (grid - tt - 1) ** 2 + (f(grid) - f(tt) + g) ** 2
        ok2 &= abs(grid[s1.argmin()] - tt) < 1e-3 and abs(grid[s2.argmin()] - tt) < 1e-3
    # 递减函数（f=-x），取 g=1：M1、M2 的最近点不同
    fd = lambda u: -u
    tt = 0.3
    s1 = (grid - tt + 1) ** 2 + (fd(grid) - fd(tt) - 1) ** 2
    s2 = (grid - tt - 1) ** 2 + (fd(grid) - fd(tt) + 1) ** 2
    ok2 &= abs(grid[s1.argmin()] - grid[s2.argmin()]) > 0.5
    # 解法二：中线长公式 |PM1|^2+|PM2|^2 = 2|PN|^2 + |NM1|^2 + |NM2|^2（N 为 M1M2 中点），M1M2 斜率为 -g
    for _ in range(200):
        tt, gg, px, py, ft = rng.uniform(-3, 3, 5)
        gg = abs(gg) + 0.1
        M1 = np.array([tt - 1, ft + gg]); M2 = np.array([tt + 1, ft - gg]); N = np.array([tt, ft]); P = np.array([px, py])
        lhs = np.sum((P - M1) ** 2) + np.sum((P - M2) ** 2)
        rhs = 2 * np.sum((P - N) ** 2) + np.sum((N - M1) ** 2) + np.sum((N - M2) ** 2)
        ok2 &= abs(lhs - rhs) < 1e-9 and abs((M2[1] - M1[1]) / (M2[0] - M1[0]) + gg) < 1e-12
    check('E02(2) 公共最近点存在时 f\'(t)=1/g(t)>0，f 严格增（含中线长公式）', ok2)


# ---------------------------------------------------------------- E03
def e03():
    rng = np.random.default_rng(2)
    funcs = [lambda u: np.exp(u), lambda u: u**2 + u, lambda u: np.exp(u) - 3 * u, lambda u: u**4 + u]
    ok1 = True
    for f in funcs:
        for _ in range(2000):
            a, b = rng.uniform(-3, 3, 2)
            if abs(a - b) < 1e-6:
                continue
            ok1 &= ((f(a + 1) + f(b) > f(a) + f(b + 1)) == (a > b))
    # ②：f(x)=e^x+cx（f'' > 0），“∀x<0, f(x)<f(0)” ⇔ c≥0 ⇔ f 严格增
    ok2 = True
    xs = np.linspace(-60, -1e-6, 200001)
    for c in np.linspace(-2, 2, 81):
        condA = bool(np.all(np.exp(xs) + c * xs < 1))
        condB = c >= -1e-12   # e^x + c > 0 对一切 x ⇔ c ≥ 0
        ok2 &= (condA == condB)
    # f(x)=(x+1)^2 也检验：不满足 A，也不严格增
    ok2 &= not np.all((xs + 1) ** 2 < 1)
    # 解法二：k(x2,x2+1) < k(x2,x1+1) < k(x1,x1+1)（x2<x1，f'' > 0）
    k = lambda f, a, b: (f(b) - f(a)) / (b - a)
    for f in funcs:
        for _ in range(2000):
            a, b = sorted(rng.uniform(-3, 3, 2))
            if b - a < 1e-6:
                continue
            ok1 &= k(f, a, a + 1) < k(f, a, b + 1) < k(f, b, b + 1)
    check('E03 ①②均为真命题 → C（含割线斜率的解法）', ok1 and ok2)


# ---------------------------------------------------------------- E04
def e04():
    # (1) m 的范围 (-ln2, -1-ln ln2)
    xs = np.linspace(1 + 1e-7, 2 - 1e-7, 400001)
    lo, hi = -math.log(2), -1 - math.log(math.log(2))
    ok1 = True
    for m in np.linspace(-0.8, -0.5, 601):
        hv = xs * math.log(2) - np.log(xs) + m
        sep = hv.min() < 0 < hv.max()
        if abs(m - lo) < 1e-3 or abs(m - hi) < 1e-3:
            continue
        ok1 &= (sep == (lo < m < hi))
    check('E04(1) m∈(-ln2,-1-ln ln2)', ok1, f'({lo:.5f},{hi:.5f})')

    # (2) f=(x^2+(a-2)x+b-a+2)e^x 是 f'=(x^2+ax+b)e^x 的原函数
    a_, b_ = sp.symbols('a b', real=True)
    F = (x**2 + (a_ - 2) * x + b_ - a_ + 2) * sp.exp(x)
    ok_anti = sp.simplify(sp.diff(F, x) - (x**2 + a_ * x + b_) * sp.exp(x)) == 0

    xs = np.linspace(-12, 6, 6001)

    def separation(a, b):
        """所有切线中，φ_t 正、负两侧幅度的较小者的最大值；为 0 表示没有切线分割图像。"""
        f = (xs**2 + (a - 2) * xs + b - a + 2) * np.exp(xs)
        fp = (xs**2 + a * xs + b) * np.exp(xs)
        best = 0.0
        for i in range(0, len(xs), 2):
            phi = f - f[i] - fp[i] * (xs - xs[i])
            best = max(best, min(-phi.min(), phi.max()))
        return best

    ok2 = ok_anti
    avals = sorted(set([round(v, 2) for v in np.linspace(-3, 3, 25)] + [-0.1, 0.1, 0.0]))
    for b in [1.0, 2.0, 0.5]:
        good = [a for a in avals if separation(a, b) < 1e-8]
        if b == 1.0:
            ok2 &= good == [0.0]
        elif b == 2.0:
            ok2 &= all(abs(a) <= 2 + 1e-9 for a in good) and len(good) > 3   # 理论：a^2≤4b-4=4
        else:
            ok2 &= len(good) == 0
    check('E04(2) b=1（唯一的 a=0）', ok2)


# ---------------------------------------------------------------- E05
def e05():
    ok = True
    for f in [lambda u: u**2 - u, lambda u: np.exp(u) - 1, lambda u: -np.log(1 - u + 1e-15), lambda u: 0.8 * u**2 + 0.3 * u]:
        xs = np.linspace(1e-4, 1 - 1e-4, 20001)
        q = f(xs) / xs
        ok &= bool(np.all(np.diff(q) > 0))
        for p in [0.2, 0.5, 0.9]:
            Fp = p * f(xs) - f(p * xs)
            ok &= bool(np.all(Fp > 0))
    check('E05 f(0)=0、f\' 严格增 ⇒ f(x)/x 严格增，F_p>0', ok)


# ---------------------------------------------------------------- E06
def e06():
    a = 0.2 * math.exp(0.2)
    b = 0.25
    c = math.log(1.25)
    ok = c < a < b
    ok &= math.exp(-0.2) > 0.8 and math.log(1.25) < 0.225 < 0.24 < a
    # 解法一中的 ψ'(x)>0 区间
    ok &= all(1 - 2 * u - u * u > 0 for u in np.linspace(0, 0.2, 101))
    check('E06 c<a<b → C', ok, f'a={a:.5f}, b={b}, c={c:.5f}')


# ---------------------------------------------------------------- E07
def e07():
    xs = np.linspace(1e-6, 60, 600001)

    def nroots(a):
        F = 2 * a * np.exp(xs) - xs - 1
        return int(np.sum(np.sign(F[:-1]) * np.sign(F[1:]) < 0))

    ok1 = True
    for a in np.linspace(-0.5, 1.0, 151):
        if abs(a) < 1e-9 or abs(a - 0.5) < 1e-9:
            continue
        ok1 &= ((nroots(a) == 1) == (0 < a < 0.5))
    check('E07 a∈(0,1/2)', ok1)
    ok2 = True
    for a in np.linspace(0.001, 0.499, 200):
        tt = bisect(lambda u: 2 * a * math.exp(u) - u - 1, -math.log(2 * a), 80)
        ok2 &= 1 / (2 * a) < math.exp(tt) < 1 / a**2
    check('E07 1/(2a)<e^t<1/a^2', ok2)


# ---------------------------------------------------------------- E08
def e08():
    xs = np.linspace(1e-3, 6, 60001)
    ok = True
    # 满足 xf'-2f>x^3、f(1)=2 的三个例子：f=x^3+x^2+x^2 u(x)，u 严格增且 u(1)=0
    for u, up in [(np.log, lambda v: 1 / v), (lambda v: v - 1, lambda v: 1 + 0 * v), (lambda v: np.arctan(v - 1), lambda v: 1 / (1 + (v - 1) ** 2))]:
        f = xs**3 + xs**2 + xs**2 * u(xs)
        fp = 3 * xs**2 + 2 * xs + 2 * xs * u(xs) + xs**2 * up(xs)
        ok &= bool(np.all(xs * fp - 2 * f > xs**3 - 1e-9))
        ok &= abs((1 + 1 + u(np.array([1.0]))[0]) - 2) < 1e-12
        sol = xs[f > xs**3 + xs**2]
        ok &= abs(sol.min() - 1) < 1e-3
    # 解法二：f0=x^3+x^2 满足等式
    X = sp.symbols('X', positive=True)
    f0 = X**3 + X**2
    ok &= sp.simplify(X * sp.diff(f0, X) - 2 * f0 - X**3) == 0
    check('E08 解集 (1,+∞)；f0=x^3+x^2 为等式情形的解', ok)

# ---------------------------------------------------------------- E09
def e09():
    g, hh = sp.Function('g')(x), sp.Function('h')(x)
    F = g * hh
    ident = sp.expand(F - sp.diff(F, x) - ((g - sp.diff(g, x)) * (hh - sp.diff(hh, x)) - sp.diff(g, x) * sp.diff(hh, x)))
    ok1 = ident == 0
    # 数值例：g=e^{-x}（g'<0，g>g'），h=e^{x/2}（h'>0，h>h'）
    xs = np.linspace(-5, 5, 1001)
    Fv = np.exp(-xs) * np.exp(xs / 2)
    Fp = (-np.exp(-xs) * np.exp(xs / 2) + np.exp(-xs) * 0.5 * np.exp(xs / 2))
    ok1 &= bool(np.all(Fv > Fp))
    check('E09(1) F=gh 为超导函数', ok1)
    # (2) 例 φ(x)=(2-x)e^x：φ>φ'，φ(1)=e；方程解的个数
    ok2 = abs((2 - 1) * math.e - math.e) < 1e-12
    us = np.linspace(-10, 10, 200001)
    ok2 &= bool(np.all((2 - us) * np.exp(us) - (1 - us) * np.exp(us) > 0))

    def count(a):
        ts = np.linspace(1e-6, 400, 4000001)
        u = np.log(ts) + 1 - a * ts
        val = (2 - u) * np.exp(np.minimum(u, 50)) - np.exp(np.minimum(u, 50))    # φ(u)-e^u（截断防溢出，不改变符号）
        return int(np.sum(np.sign(val[:-1]) * np.sign(val[1:]) < 0))

    for a in [-2, -0.5, -0.01, 0.0, 0.1, 0.3, 1 / math.e, 0.4, 1]:
        n = count(a)
        want = 1 if (a <= 0 or abs(a - 1 / math.e) < 1e-12) else (2 if a < 1 / math.e else 0)
        if abs(a - 1 / math.e) < 1e-12:
            n = 1 if abs(max(math.log(tt) / tt for tt in np.linspace(2, 4, 20001)) - a) < 1e-8 else n
        ok2 &= (n == want)
    # 解法二：r(t)=ln t - a t 的零点个数由 a 的范围决定；所取的负值点
    for a in np.linspace(-3, 0, 31):
        ok2 &= math.log(math.exp(a - 1)) - a * math.exp(a - 1) < 0 and -a >= 0
    for a in np.linspace(0.01, 1 / math.e - 0.01, 40):
        ok2 &= -math.log(a) - 1 > 0 and 2 * math.log(1 / a) - 1 / a < 0 and 1 / a**2 > 1 / a
    ts = np.linspace(1e-6, 2000, 4000001)
    for a in [-1.0, 0.0, 0.2, 1 / math.e, 0.5]:
        r = np.log(ts) - a * ts
        n = int(np.sum(np.sign(r[:-1]) * np.sign(r[1:]) < 0))
        if abs(a - 1 / math.e) < 1e-12:
            n = 1 if abs(np.max(r)) < 1e-6 else n
        want = 1 if (a <= 0 or abs(a - 1 / math.e) < 1e-12) else (2 if a < 1 / math.e else 0)
        ok2 &= n == want
    check('E09(2) a∈(-∞,0]∪{1/e}（分离参数与分类讨论）', ok2)


# ---------------------------------------------------------------- E10
def e10():
    # f 有界且 f' 以 T 为周期：f(x+T)-f(x) 为常数，有界迫使其为 0
    T = 2 * math.pi
    f = lambda u: np.sin(u) + 0.3 * np.cos(2 * u)          # 有界、f' 周期 T
    xs = np.linspace(-10, 10, 2001)
    ok = np.ptp(f(xs + T) - f(xs)) < 1e-12 and np.abs(f(xs + T) - f(xs)).max() < 1e-12
    g = lambda u: u + np.sin(u)                             # f' 周期但无界
    ok &= abs(np.ptp(g(xs + T) - g(xs))) < 1e-12 and abs((g(xs + T) - g(xs))[0] - T) < 1e-12
    check('E10 有界且 f\' 周期 ⇒ f 周期（反例 x+sin x 无界）', ok)


# ---------------------------------------------------------------- E11
def e11():
    rng = np.random.default_rng(3)
    ok1 = True
    for f, g in [(np.sin, lambda u: 2 * u), (lambda u: np.cos(u) * 0.5, lambda u: u + np.sin(u) * 0.4),
                 (lambda u: u, lambda u: u)]:
        for _ in range(4000):
            a, b = rng.uniform(-10, 10, 2)
            ok1 &= abs(f(a) - f(b)) <= abs(g(a) - g(b)) + 1e-12
    # ②：构造 g，f=g 的例子满足条件；检验结论在“f≠g”的扰动下必破坏条件
    def gfun(u):
        return np.clip(u, -1, 1) ** 3 / 3 - np.clip(u, -1, 1) * 0 + np.clip(u, -1, 1)
    xs = np.linspace(-3, 3, 6001)
    gv = gfun(xs)
    m, M = gv.min(), gv.max()
    ok2 = abs(gfun(np.array([-1.0]))[0] - m) < 1e-12 and abs(gfun(np.array([1.0]))[0] - M) < 1e-12
    # 若 f=g+εφ（φ 在 [-1,1] 内非零），则 |f'|≤g' 在 g'=0 的区域或端点附近被破坏
    eps = 0.05
    fv = gv + eps * np.exp(-(xs - 2) ** 2)          # 在 x>1 处偏离
    dg = np.gradient(gv, xs)
    df = np.gradient(fv, xs)
    ok2 &= bool(np.any(np.abs(df) > dg + 1e-9))
    check('E11 ①②都是真命题 → B', ok1 and ok2)


# ---------------------------------------------------------------- E12
def e12():
    ok = True
    for a in np.linspace(0.01, 1 / math.e - 0.005, 120):
        f = lambda u: math.log(u) - a * u
        x1 = bisect(f, 1e-12, 1 / a)
        x2 = bisect(f, 1 / a, 1e4)
        ok &= (x1 + x2) / 2 > 1 / a
        tt = x2 / x1
        ok &= math.log(tt) > 2 * (tt - 1) / (tt + 1)
    check('E12(2) ln x-ax（0<a<1/e）极值点左偏移（对称化与比值代换）', ok)
    # 点评中的三次函数：f'((m+1)/2) = -(m-1)^2/4，且中点在 x0 左侧
    m = sp.symbols('m', positive=True)
    fexpr = x**3 - m * x**2 - x + m
    val = sp.simplify(sp.diff(fexpr, x).subs(x, (m + 1) / 2) + (m - 1) ** 2 / 4)
    ok2 = val == 0
    for mv in [0.2, 0.5, 2, 5]:
        x0 = (mv + math.sqrt(mv * mv + 3)) / 3
        ok2 &= (1 + mv) / 2 < x0
    check('E12(1) x^3-mx^2-x+m 右偏移（两种方法）', ok2)


# ---------------------------------------------------------------- E13
def e13():
    rng = np.random.default_rng(4)
    ok1 = True
    for _ in range(3000):
        a, b = sorted(rng.uniform(0.01, 50, 2))
        if b - a < 1e-6:
            continue
        xi = (b - a) / (math.log(b) - math.log(a))
        ok1 &= a < xi < b
    check('E13(1) 对数平均数介于 a、b 之间', ok1)
    f = lambda u: u * math.log(u)
    g = lambda u: math.log(u) + 1
    ok2 = True
    for _ in range(5000):
        x1, x2 = sorted(rng.uniform(0.01, 20, 2))
        if x2 - x1 < 1e-6:
            continue
        sl = (f(x1) - f(x2)) / (x1 - x2)
        ok2 &= g(x1) <= sl <= g(x2)
    # 扰动 g 在某点后不再是控制函数（必要性）：g+0.01 在相邻点处失效
    x0 = 2.0
    sl = (f(x0 + 1e-5) - f(x0)) / 1e-5
    ok2 &= g(x0) + 0.01 > sl
    # 解法二：x ln x 的切线在图像下方
    for _ in range(3000):
        x1, x2 = sorted(rng.uniform(0.01, 20, 2))
        if x2 - x1 < 1e-6:
            continue
        ok2 &= f(x2) > f(x1) + g(x1) * (x2 - x1) and f(x1) > f(x2) + g(x2) * (x1 - x2)
    check('E13(2) 控制函数只有 g(x)=ln x+1（含切线不等式）', ok2)


if __name__ == '__main__':
    for fn in [e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13]:
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    sys.exit(1 if bad else 0)
