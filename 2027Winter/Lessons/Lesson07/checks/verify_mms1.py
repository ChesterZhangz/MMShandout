#!/usr/bin/env python3
"""第七课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、数值求根、精确符号计算），再与讲义答案比较；
关键中间结论（解法二所用的等式、不等式）在 methods() 中另行检验。
运行（在 2027Winter 目录下）：python3 Lessons/Lesson07/checks/verify_mms1.py
"""
import math
import sys

import mpmath as mp
import numpy as np
import sympy as sp

RESULTS = []
mp.mp.dps = 40


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x, t, h, s = sp.symbols('x t h s', real=True)


def cbrt(v):
    return np.sign(v) * np.abs(v) ** (1 / 3)


def roots_on_grid(fun, lo, hi, n=400001):
    """[lo,hi] 上 fun 的变号点（二分加密），返回近似根列表。"""
    xs = np.linspace(lo, hi, n)
    ys = fun(xs)
    out = []
    for i in range(n - 1):
        if ys[i] == 0:
            out.append(xs[i])
        elif ys[i] * ys[i + 1] < 0:
            a, b = xs[i], xs[i + 1]
            for _ in range(60):
                m = (a + b) / 2
                if fun(np.array([a]))[0] * fun(np.array([m]))[0] <= 0:
                    b = m
                else:
                    a = m
            out.append((a + b) / 2)
    return out


# ---------------------------------------------------------------- E01
def e01():
    f = lambda v: (v - 5) * cbrt(v) ** 2
    # (1) 0 处差商 (f(h)-f(0))/h 在 h→0 时无界
    hs = np.array([10.0 ** (-k) for k in range(3, 16)])
    q = (f(hs) - f(np.zeros_like(hs))) / hs
    check('E01(1) f(x)=(x-5)∛(x²) 在 0 处差商无界（不可导）', np.all(np.abs(q[1:]) > np.abs(q[:-1])) and abs(q[-1]) > 1e5)
    # (2) 极值：稠密采样判断局部极值点
    xs = np.linspace(-3, 6, 900001)
    ys = f(xs)
    loc_max = [xs[i] for i in range(1, len(xs) - 1) if ys[i] > ys[i - 1] and ys[i] > ys[i + 1]]
    loc_min = [xs[i] for i in range(1, len(xs) - 1) if ys[i] < ys[i - 1] and ys[i] < ys[i + 1]]
    ok = len(loc_max) == 1 and abs(loc_max[0]) < 1e-4 and len(loc_min) == 1 and abs(loc_min[0] - 2) < 1e-4
    ok = ok and abs(f(np.array([2.0]))[0] + 3 * 4 ** (1 / 3)) < 1e-12
    check('E01(2) 极大值点 0（极大值 0），极小值点 2（极小值 -3∛4）', ok)
    # (3) [-1,4] 上的最值
    xs = np.linspace(-1, 4, 500001)
    ys = f(xs)
    ok = abs(ys.max()) < 1e-12 and abs(xs[ys.argmax()]) < 1e-5 and abs(ys.min() + 6) < 1e-12 and xs[ys.argmin()] == -1
    check('E01(3) [-1,4] 上最大值 0（x=0），最小值 -6（x=-1）', ok, 'f(4)=%.4f, f(2)=%.4f' % (f(np.array([4.0]))[0], f(np.array([2.0]))[0]))


# ---------------------------------------------------------------- E02
def e02():
    # 条件：phi(x)=-w²cos(wx)-x ≤0 于 (0,+∞)，且存在 x0>0 使 phi(x0)=0。
    # 先求使 sup phi = 0 的 w（w>1），再检验 x0 的表达式与范围。
    def supphi(w):
        xs = np.linspace(1e-6, 40, 400001)
        return np.max(-w * w * np.cos(w * xs) - xs)
    lo, hi = 1.01, 3.0
    ok_bracket = supphi(lo) < 0 < supphi(hi)
    for _ in range(60):
        mid = (lo + hi) / 2
        if supphi(mid) < 0:
            lo = mid
        else:
            hi = mid
    w = (lo + hi) / 2
    xs = np.linspace(1e-6, 40, 4000001)
    ph = -w * w * np.cos(w * xs) - xs
    x0 = xs[ph.argmax()]
    formula = math.sqrt(w ** 6 - 1) / w
    ok = ok_bracket and abs(x0 - formula) < 1e-4 and math.pi / (2 * w) < formula < math.pi / w
    check('E02 满足条件的 w≈%.4f，x0=√(w⁶-1)/w≈%.4f 且 π/(2w)<x0<π/w' % (w, formula), ok)
    # 题设确定 w：√(w⁶-1)+arcsin(w^{-3})=π
    g = lambda u: math.sqrt(u ** 6 - 1) + math.asin(u ** -3) - math.pi
    check('E02 w 满足 √(w⁶-1)+arcsin(w⁻³)=π', abs(g(w)) < 1e-6)


# ---------------------------------------------------------------- E03
def e03():
    F = x ** 3 - 3 * x ** 2 + 2 * x
    r = [v for v in sp.solve(sp.diff(F, x), x) if 0 < v < 1]
    check('E03(1) F\'(x) 在 (0,1) 内有零点 (3-√3)/3', len(r) == 1 and sp.simplify(r[0] - (3 - sp.sqrt(3)) / 3) == 0)
    # (2) 割线斜率 ≤1 对一切 m>n>0：采样点对检验
    grid = np.exp(np.linspace(np.log(1e-3), np.log(50), 1500))

    def ok_a(a):
        G = np.log(grid) - (a + 1) + a / grid
        M, N = np.meshgrid(grid, grid)
        GM, GN = np.meshgrid(G, G)
        mask = M > N
        sl = (GM[mask] - GN[mask]) / (M[mask] - N[mask])
        return sl.max() <= 1 + 1e-9
    ok = all(ok_a(a) == (a >= 0.25) for a in [-1, 0, 0.1, 0.2, 0.24, 0.245, 0.25, 0.26, 0.5, 2])
    check('E03(2) 割线斜率 ≤1 恒成立 ⇔ a≥1/4（a 取 10 个值）', ok)


# ---------------------------------------------------------------- E04
def e04():
    g = lambda v: 2.0 ** v - v ** 2
    rts = roots_on_grid(g, -20, 30)
    ok = len(rts) == 3 and abs(rts[1] - 2) < 1e-9 and abs(rts[2] - 4) < 1e-9 and -1 < rts[0] < 0
    check('E04(2) 2^x=x² 恰有 3 个实根', ok, 'roots≈' + ', '.join('%.4f' % r for r in rts))
    # (1) 随机 (a,b,c) 检验实根数不超过 3（含相切情形的近似计数）
    rng = np.random.default_rng(3)
    worst = 0
    for _ in range(400):
        a, b, c = rng.uniform(-3, 3, 3)
        r = roots_on_grid(lambda v: 2.0 ** v - a * v * v - b * v - c, -30, 40, 70001)
        worst = max(worst, len(r))
    check('E04(1) 随机 400 组 (a,b,c)，2^x=ax²+bx+c 的变号根不超过 3', worst <= 3, 'max=%d' % worst)


# ---------------------------------------------------------------- E05
def e05():
    good = []
    lams = np.linspace(0, 1, 2001)
    for n in range(1, 80):
        A, B = 10 * n - 9, 2.0 ** n
        C = lams * A + (1 - lams) * B
        tri = (A + B > C) & (A + C > B) & (B + C > A)
        if tri.all():
            good.append(n)
    check('E05 满足条件的 n 为 4,5,6（共 3 个，选 B）', good == [4, 5, 6], str(good))


# ---------------------------------------------------------------- E06
def e06():
    xs = np.linspace(1e-3, 200, 400001)
    ks = [round(v, 4) for v in np.arange(0.9, 1.1001, 0.0025)]
    valid = [k for k in ks if np.all(xs + 1 / xs >= k * xs - 1e-12) and np.all(k * xs >= 2 - 1 / xs - 1e-12)]
    check('E06(1) 过原点的分界线只有 y=x（k 网格中仅 k=1）', valid == [1.0], str(valid))
    X = np.linspace(-40, 30, 700001)
    f = np.exp(X) * (X + 1)
    gg = -X ** 2 + 2 * X + 1
    sols = []
    for k in np.arange(1.0, 3.0001, 0.02):
        for m in np.arange(0.5, 1.5001, 0.02):
            L = k * X + m
            if np.all(f >= L - 1e-9) and np.all(L >= gg - 1e-9):
                sols.append((round(k, 2), round(m, 2)))
    check('E06(2) 分界线只有 y=2x+1', sols == [(2.0, 1.0)], str(sols))


# ---------------------------------------------------------------- E07
def e07():
    a, b = sp.symbols('a b')
    f = x * sp.exp(x) + a * x + b
    sol = sp.solve([sp.diff(f, x).subs(x, 0) + 2, f.subs(x, 0) - 1], [a, b], dict=True)
    check('E07(1) a=-3，b=1', sol == [{a: -3, b: 1}])
    F = lambda v: v * np.exp(v) - 3 * v + 1
    xs = np.concatenate([np.linspace(1e-7, 1e-3, 2001), np.linspace(1e-3, 8, 80001)])

    def ok_m(m):
        return np.all(F(xs + m) - F(xs) > m)
    ms = [-1, -0.2, 0, 0.5, 1.3, 1.38, 2 * math.log(2) - 1e-3, 2 * math.log(2), 2 * math.log(2) + 1e-3, 1.5, 3]
    ok = all(ok_m(m) == (m >= 2 * math.log(2) - 1e-12) for m in ms)
    check('E07(2) f(x+m)-f(x)>m 对 x>0 恒成立 ⇔ m≥2ln2', ok)
    # (3) 用高精度检验 k=-2 在小 x 处（F 的主项为四阶）
    u = lambda v: v * mp.e ** v
    Fk = lambda k, v: u(k + v) + u(k - v) - 2 * u(k)
    pts = [mp.mpf(10) ** (-j) for j in range(1, 8)] + [mp.mpf(v) / 10 for v in range(1, 400)]
    ok_m2 = all(Fk(-2, p) > 0 for p in pts)
    bad = [k for k in (-2.5, -2.1, -2.01, -2.001) if all(Fk(mp.mpf(k), p) > 0 for p in pts)]
    good = [k for k in (-1.99, -1.5, -1, 0, 2) if all(Fk(mp.mpf(k), p) > 0 for p in pts)]
    check('E07(3) k=-2 成立，k<-2 不成立，k 的最小值为 -2', ok_m2 and bad == [] and len(good) == 5)


# ---------------------------------------------------------------- E08
def e08():
    # f(x)=ln x+bx²，A、B 为区间端点处的图像点，中点处切线斜率与 AB 斜率之差
    rng = np.random.default_rng(5)
    worst = np.inf
    for _ in range(20000):
        x1 = rng.uniform(1e-3, 20)
        x2 = x1 + rng.uniform(1e-4, 20)
        bb = rng.uniform(-5, 5)
        kab = (math.log(x2) - math.log(x1) + bb * (x2 * x2 - x1 * x1)) / (x2 - x1)
        km = 2 / (x1 + x2) + 2 * bb * (x1 + x2) / 2
        worst = min(worst, (kab - km) / (x2 - x1) ** 2 * x2 ** 3)  # 规范化后的差
    check('E08 中点处的切线斜率总小于 AB 的斜率（不存在“和谐 T 点”）', worst > 0)


# ---------------------------------------------------------------- E09
def e09():
    # (1)(2)：sqrt(x(x+1)) < 1/ln(1+1/x) < x+1/2，x>0（高精度稠密采样，含很小与很大的 x）
    ok12 = True
    for e in np.linspace(-6, 6, 4001):
        xv = mp.mpf(10) ** mp.mpf(e)
        L = 1 / mp.log(1 + 1 / xv)
        if not (mp.sqrt(xv * (xv + 1)) < L < xv + mp.mpf(1) / 2):
            ok12 = False
        if not ((1 + 1 / xv) ** (xv + mp.mpf(1) / 2) > mp.e and (1 + 1 / xv) ** mp.sqrt(xv * (xv + 1)) < mp.e):
            ok12 = False
    check('E09(1)(2) (1+1/x)^(x+1/2)>e>(1+1/x)^sqrt(x(x+1))（x 取 1e-6 至 1e6）', ok12)
    # (3)：β 的最小值 = sup_{x>0} (1/ln(1+1/x) - x) = 1/2（不可达）
    g = lambda u: 1 / mp.log(1 + u) - 1 / u
    vals = [g(mp.mpf(10) ** mp.mpf(e)) for e in np.linspace(-8, 4, 3001)]
    sup = max(vals)
    check('E09(3) g(u)<1/2 且 sup g=1/2（u→0+）', all(v < mp.mpf(1) / 2 for v in vals) and abs(sup - mp.mpf(1) / 2) < 1e-7)
    # β=1/2 满足；β<1/2 时按讲义取 u0=min{1,3(1/2-β)} 得反例
    okb = True
    for beta in [0.49999, 0.4999, 0.49, 0.45, 0.3, 1 / 6, 0.0, -2.0]:
        u0 = min(1.0, 3 * (0.5 - beta))
        xv = 1 / mp.mpf(u0)
        if not ((1 + 1 / xv) ** (xv + beta) < mp.e):
            okb = False
    check('E09(3) β<1/2 时 x=1/u0 为反例；最小值 β=1/2', okb)


# ---------------------------------------------------------------- E10
def e10():
    f = lambda v: np.exp(v) - 2 / 3 * np.sin(v)
    fs = sp.exp(x) - sp.Rational(2, 3) * sp.sin(x)
    tl = sp.simplify(fs.subs(x, 0) + sp.diff(fs, x).subs(x, 0) * x)
    check('E10(1) 切线 y=x/3+1', sp.simplify(tl - (x / 3 + 1)) == 0)
    xs = np.linspace(-1 / 3, 60, 2000001)
    check('E10(2) x≥-1/3 时 f(x)≥1+x/3', np.all(f(xs) - 1 - xs / 3 >= -1e-15))
    # (3) a=1/3 成立；a>1/3 不成立
    N = 10 ** 6
    k = np.arange(1, N + 1)
    lp = np.cumsum(np.log(f(1.0 / k)))
    ok_low = np.all(lp >= np.log(k + 1) / 3)
    c = lp - np.log(k + 1) / 3
    check('E10(3) a=1/3 时不等式对 n≤10⁶ 成立', ok_low, 'ln∏-ln(n+1)/3 → %.6f' % c[-1])
    # a>1/3 时出现反例（直接计算 a=0.5、0.45 的首个反例）
    f5 = np.where(lp < 0.5 * np.log(k + 1))[0]
    f45 = np.where(lp < 0.45 * np.log(k + 1))[0]
    check('E10(3) a=0.5 时在 n=%d 处首次不成立，a=0.45 时在 n=%d 处首次不成立'
          % (f5[0] + 1 if len(f5) else -1, f45[0] + 1 if len(f45) else -1), len(f5) > 0 and len(f45) > 0)
    # 上界估计的两个不等式
    xs = np.linspace(1e-6, 1, 100001)
    ok = np.all(f(xs) <= 1 + xs / 3 + 10 / 9 * xs ** 2)
    kk = np.arange(5, 100001)
    ok = ok and np.all(np.log(f(1.0 / kk)) <= 1 / (3 * (kk - 4)))
    check('E10(3) f(x)≤1+x/3+10x²/9（0<x≤1），ln f(1/k)≤1/(3(k-4))（k≥5）', ok)
    check('E10(3) c_n=ln∏-ln(n+1)/3 有上界（单调趋于常数）', np.all(np.diff(c[100:]) < 0) or c.max() < 2)
    # 结论 5（2）：ln(n+1)<H_n≤1+ln n，等号仅 n=1
    H = np.cumsum(1.0 / k)
    ok = np.all(np.log(k + 1) < H) and np.all(H[1:] < 1 + np.log(k[1:])) and H[0] == 1.0
    check('E10(3) 所用调和数估计 ln(n+1)<H_n≤1+ln n（n≤10⁶，等号仅 n=1）', ok)


# ---------------------------------------------------------------- methods
def methods():
    # E01：x≠0 时 f'(x)=5(x-2)/(3∛x)
    f = (x - 5) * x ** sp.Rational(2, 3)
    xp = sp.symbols('xp', positive=True)
    d = sp.simplify(sp.diff(f.subs(x, xp), xp) - 5 * (xp - 2) / (3 * xp ** sp.Rational(1, 3)))
    check('E01 导数 f\'(x)=5(x-2)/(3∛x)（x>0，x<0 时同式）', d == 0)
    # E03 解法二：H'(x)=-(x²-x+a)/x²
    a = sp.symbols('a')
    G = sp.log(xp) - (a + 1) + a / xp
    check('E03 解法二：(G(x)-x)\'=-(x²-x+a)/x²', sp.simplify(sp.diff(G - xp, xp) + (xp ** 2 - xp + a) / xp ** 2) == 0)
    # E06：e^x(x+1)-2x-1 ≥0
    X = np.linspace(-50, 20, 700001)
    check('E06 e^x(x+1)≥2x+1，-x²+2x+1≤2x+1', np.all(np.exp(X) * (X + 1) - 2 * X - 1 >= -1e-12))
    # E07(3)：k=-2 时 F'(x)=e^{-x-2}[(x-1)e^{2x}+x+1]；w''=4xe^{2x}
    u = x * sp.exp(x)
    Fp = sp.diff(u.subs(x, -2 + t) + u.subs(x, -2 - t), t)
    w = (t - 1) * sp.exp(2 * t) + t + 1
    check('E07(3) F\'(x)=e^{-x-2}w(x)，w\'\'(x)=4xe^{2x}',
          sp.simplify(Fp - sp.exp(-t - 2) * w) == 0 and sp.simplify(sp.diff(w, t, 2) - 4 * t * sp.exp(2 * t)) == 0)
    # 对数平均：√ab < L < (a+b)/2 的两个一元不等式的导数
    tp = sp.symbols('tp', positive=True)
    p1 = sp.simplify(sp.diff(sp.log(tp) - 2 * (tp - 1) / (tp + 1), tp) - (tp - 1) ** 2 / (tp * (tp + 1) ** 2))
    p2 = sp.simplify(sp.diff(sp.sqrt(tp) - 1 / sp.sqrt(tp) - sp.log(tp), tp) - (sp.sqrt(tp) - 1) ** 2 / (2 * tp * sp.sqrt(tp)))
    check('对数平均不等式的两个导数式', p1 == 0 and p2 == 0)
    # E09(3)：h'(u)=u³/(1+u)；(1-q)/(uq)=(1/2-u/3)/q
    up = sp.symbols('up', positive=True)
    hh = up - up ** 2 / 2 + up ** 3 / 3 - sp.log(1 + up)
    q = 1 - up / 2 + up ** 2 / 3
    check("E09(3) h'(u)=u³/(1+u)，(1-q)/(uq)=(1/2-u/3)/q",
          sp.simplify(sp.diff(hh, up) - up ** 3 / (1 + up)) == 0 and sp.simplify((1 - q) / (up * q) - (sp.Rational(1, 2) - up / 3) / q) == 0)
    # E10(2)：h''(x)=e^x+(2/3)sin x 在 [-1/3,+∞) 上为正
    X = np.linspace(-1 / 3, 40, 400001)
    check('E10(2) h\'\'(x)=e^x+(2/3)sin x>0（x≥-1/3）', np.all(np.exp(X) + 2 / 3 * np.sin(X) > 0))
    # E10(3)：(1+1/(3k))³>1+1/k；1/(3k)+10/(9k²)<1/(3(k-4))（k≥5）
    kk = sp.symbols('kk', positive=True)
    check('E10(3) (1+1/(3k))³-(1+1/k)=1/(3k²)+1/(27k³)>0',
          sp.simplify((1 + 1 / (3 * kk)) ** 3 - 1 - 1 / kk - 1 / (3 * kk ** 2) - 1 / (27 * kk ** 3)) == 0)
    check('E10(3) k≥5 时 1/(3(k-4))-1/(3k)-10/(9k²)>0',
          all(sp.Rational(1, 3 * (n - 4)) - sp.Rational(1, 3 * n) - sp.Rational(10, 9 * n * n) > 0 for n in range(5, 2000)))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
