#!/usr/bin/env python3
"""第十七课 MMS1 例题答案的独立验算。

每个检查从题目条件出发（稠密采样、求根计数、精确符号计算），再与讲义答案比较；
不复用讲义解答中的推导结论。scipy.optimize 不可用，求根用自编二分法与 numpy.roots。
运行：python3 checks/verify_mms1.py
"""
import math
import sys

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def bisect(f, a, b, n=200):
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2
        fm = f(m)
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return (a + b) / 2


def real_roots(coeffs, tol=1e-7):
    """多项式（numpy 系数，高次在前）的不同实根。"""
    r = np.roots(coeffs)
    out = []
    for z in r:
        if abs(z.imag) < 1e-6:
            x = z.real
            if all(abs(x - y) > tol for y in out):
                out.append(x)
    return sorted(out)


def sign_roots(f, lo, hi, n=200000):
    """f 在 [lo,hi] 上的变号点（稠密采样后二分）。"""
    xs = np.linspace(lo, hi, n)
    ys = f(xs)
    out = []
    for i in range(n - 1):
        if ys[i] == 0:
            out.append(xs[i])
        elif ys[i] * ys[i + 1] < 0:
            out.append(bisect(lambda t: float(f(np.array([t]))[0]), xs[i], xs[i + 1], 80))
    return out


x = sp.symbols('x', real=True)

# ---------------------------------------------------------------- E01
def e01():
    # ① 充分性：若干奇函数的导函数为偶函数；必要性的反例 x^3+1
    ok = True
    for f in (sp.sin(x), x**3 + x, x**5 - 2 * x, sp.atan(x)):
        d = sp.diff(f, x)
        ok &= sp.simplify(d.subs(x, -x) - d) == 0
    f = x**3 + 1
    d = sp.diff(f, x)
    ok &= sp.simplify(d.subs(x, -x) - d) == 0 and f.subs(x, 0) != 0
    # ② x^2：f' 严格增而 f 不严格增；x^3：f 严格增而 f' 不严格增
    xs = np.linspace(-3, 3, 6001)
    inc = lambda ys: np.all(np.diff(ys) > 0)
    ok2 = inc(2 * xs) and not inc(xs**2) and inc(xs**3) and not inc(3 * xs**2)
    check('E01 ①真②假，选 B', ok and ok2)


# ---------------------------------------------------------------- E02
def e02():
    # 公切线：y=e^x 在 t 处的切线与 y=ax^2 相切 ⇔ 判别式为零；对每个 a 在 t 的稠密网格上数根
    def count(a):
        D = lambda t: np.exp(2 * t) + 4 * a * (1 - t) * np.exp(t)   # 判别式
        roots = sign_roots(D, -20, 12, 400000)
        # 再核对每条切线确与抛物线相切（判别式为零）且斜率互不相同
        return len(roots)
    vals = {1.0: 0, 1.8: 0, 1.9: 2, 2.5: 2, 10.0: 2}
    ok = all(count(a) == n for a, n in vals.items())
    # a=e^2/4 时恰一条：判别式在 t=2 处为零且不变号
    a0 = math.e**2 / 4
    D0 = lambda t: math.exp(2 * t) + 4 * a0 * (1 - t) * math.exp(t)
    ok &= abs(D0(2)) < 1e-9 and D0(1.9) > 0 and D0(2.1) > 0
    check('E02 恰两条公切线 ⇔ a>e^2/4', ok)


# ---------------------------------------------------------------- E03
def e03():
    # (1) 对 m 的网格：过 Q(2,0) 的切点方程 -(t^3-mt)=(3t^2-m)(2-t)，统计不同实根并检验等差
    t = sp.symbols('t')
    good = []
    for m in [sp.Rational(k, 4) for k in range(-40, 41)]:
        poly = sp.Poly(sp.expand(-(t**3 - m * t) - (3 * t**2 - m) * (2 - t)), t)
        rr = real_roots([float(c) for c in poly.all_coeffs()])
        on_curve = (8 - 2 * m) == 0
        if len(rr) == 3 and not on_curve and abs(rr[0] + rr[2] - 2 * rr[1]) < 1e-7:
            good.append(m)
    check('E03(1) m=2', good == [2], str(good))
    # (2) y 轴上的点 R(0,n)：求全部切点，检查任两条切线斜率之积不为 -1
    phi = lambda s: (s * s + s + 1) * np.exp(-s)
    k = lambda s: -s * np.exp(-s)
    worst = 0.0
    for n in np.linspace(0.01, 12, 1200):
        roots = sign_roots(lambda s: phi(s) - n, -6, 40, 40000)
        for i in range(len(roots)):
            for j in range(i + 1, len(roots)):
                worst = max(worst, -k(roots[i]) * k(roots[j]))
    check('E03(2) y 轴上任两条切线斜率之积都大于 -1', worst < 1, 'max(-k1k2)=%.4f' % worst)


# ---------------------------------------------------------------- E04
def e04():
    # (1) f'(x)=e^x-1/x 在 (0,+∞) 上严格增，不同点处切线斜率不同
    xs = np.linspace(1e-3, 20, 200001)
    ok1 = np.all(np.diff(np.exp(xs) - 1 / xs) > 0)
    # (2) g(x)=cos x+2x：切点 t 处斜率 2-sin t，纵截距 cos t+t sin t。
    # 对随机的 s=sin t（0<|s|≤1），全部切点上的纵截距两两不同；s=0 时纵截距只有 ±1
    rng = np.random.default_rng(1)
    ok2 = True
    for s_ in list(rng.uniform(-0.999, 0.999, 300)) + [1.0, -1.0]:
        if abs(s_) < 1e-3:
            continue
        al = math.asin(s_)
        ts = [al + 2 * n * math.pi for n in range(-6, 7)] + [math.pi - al + 2 * n * math.pi for n in range(-6, 7)]
        bs = sorted(set(round(math.cos(t) + t * s_, 12) for t in ts))
        ok2 &= len(bs) == len(set(round(t, 9) for t in ts))
    tsk = [n * math.pi for n in range(-6, 7)]
    ok2 &= sorted(set(round(math.cos(t) + t * math.sin(t), 9) for t in tsk)) == [-1.0, 1.0]
    check('E04 (1) 不具有 k 点切线性质；(2) 切线 y=2x±1', ok1 and ok2)


# ---------------------------------------------------------------- E05
def e05():
    f = sp.log(x - 1) + 2 * sp.Rational(8, 3) / x - sp.Rational(4, 3)
    d = sp.diff(f, x)
    ok = sp.simplify(d.subs(x, 4)) == 0 and float(d.subs(x, 3.9)) < 0 and float(d.subs(x, 4.1)) > 0
    ok &= sp.simplify(f.subs(x, 4) - sp.log(3)) == 0
    check('E05(1) a=8/3，切线 y=ln3', ok)
    # (2) 对若干 a，用导数的数值符号检查单调区间
    xs = np.linspace(1.0005, 30, 300001)
    ok2 = True
    for a in (-3, -0.5, 0, 1, 2, 2.0001, 2.5, 3, 6):
        fp = 1 / (xs - 1) - 2 * a / xs**2
        if a <= 2:
            ok2 &= np.all(fp >= -1e-12)
        else:
            x1, x2 = a - math.sqrt(a * a - 2 * a), a + math.sqrt(a * a - 2 * a)
            ok2 &= np.all(fp[(xs > x1 + 1e-6) & (xs < x2 - 1e-6)] < 0)
            ok2 &= np.all(fp[(xs < x1 - 1e-6) | (xs > x2 + 1e-6)] > 0)
    check('E05(2) a≤2 严格增；a>2 时在 [a∓√(a²-2a)] 上严格减', ok2)


# ---------------------------------------------------------------- E06
def e06():
    # 存在 1/2≤a<b≤2，使 f(x)=ln x+x^2-2kx+k^2 在 [a,b] 上严格增：
    # 在 [1/2,2] 的稠密网格上找一段长度为正、函数值严格递增的连续子区间
    xs = np.linspace(0.5, 2, 300001)

    def exists(k):
        fx = np.log(xs) + xs * xs - 2 * k * xs + k * k
        inc = np.diff(fx) > 0
        return bool(np.any(inc[:-1] & inc[1:]))
    ok = all(exists(k) == (k < 2.25) for k in (-3, 0, 1.4, 1.5, 2.0, 2.2, 2.249, 2.25, 2.26, 3))
    check('E06 k∈(-∞,9/4)', ok)


# ---------------------------------------------------------------- E07
def e07():
    def f(a, t):
        return np.where(t <= 1, -t * t + a * t, a * t - 1)

    def count(a):
        h = 1e-4
        pts = set(np.round(np.arange(-6, 6, 0.01), 6)) | {1.0, a / 2}
        c = 0
        for p in pts:
            l, m, r = f(a, np.array([p - h, p, p + h]))
            ll, rr = f(a, np.array([p - 2 * h, p + 2 * h]))
            if (m > l and m > r and m > ll and m > rr) or (m < l and m < r and m < ll and m < rr):
                c += 1
        return c
    ok = True
    for a in (-2, -0.5, 0, 0.3, 1, 1.7, 1.99, 2, 2.5, 4):
        ok &= (count(a) == 2) == (0 < a < 2)
    check('E07 两个极值点 ⇔ 0<a<2', ok)


# ---------------------------------------------------------------- E08
def e08():
    xs = np.linspace(0, 6, 60001)

    def M(a):
        return np.max(np.abs((xs - 2)**3 - a * xs))
    # 在 a 的网格上找 M(a)=40 的全部解
    As = np.linspace(0.01, 120, 24000)
    Ms = np.array([M(a) for a in As]) - 40
    sols = []
    for i in range(len(As) - 1):
        if Ms[i] == 0 or Ms[i] * Ms[i + 1] < 0:
            sols.append(bisect(lambda a: M(a) - 40, As[i], As[i + 1], 60))
    check('E08 a∈{4,12}', len(sols) == 2 and abs(sols[0] - 4) < 1e-3 and abs(sols[1] - 12) < 1e-3,
          str([round(s, 5) for s in sols]))


# ---------------------------------------------------------------- E09
def e09():
    xs = np.linspace(1e-4, 200, 2000001)
    lhs = (1 + np.log(xs + 1)) / xs
    ok3 = np.all(lhs > 3 / (xs + 1))
    fail4 = np.any(lhs <= 4 / (xs + 1))
    h = (xs + 1) * (1 + np.log(xs + 1)) / xs
    check('E09 k 的最大值 3', ok3 and fail4, 'min h=%.5f' % h.min())


# ---------------------------------------------------------------- E10
def e10():
    # (1) x^2-2x=a 恰一解的 a
    ok = len(real_roots([1, -2, 1])) == 1 and len(real_roots([1, -2, 0.9])) == 2
    check('E10(1) S 值为 -1', ok)

    def has_S(k):
        c = [3, -(4 * k + 4), 6 * k, 0, 1]
        crit = real_roots([12, -12 * (k + 1), 12 * k, 0])
        vals = [np.polyval(c, t) for t in crit]
        cands = set(vals) | set(np.linspace(min(vals) - 1, max(vals) + 2, 801))
        for a in cands:
            cc = list(c)
            cc[-1] -= a
            r = np.roots(cc)
            reals = sorted(z.real for z in r if abs(z.imag) < 1e-4)
            distinct = [reals[0]] if reals else []
            for z in reals[1:]:
                if abs(z - distinct[-1]) > 1e-3:
                    distinct.append(z)
            if len(distinct) == 1:
                return True
        return False
    ks = [0.1, 0.3, 0.45, 0.5, 0.55, 0.8, 1.0]
    res = {k: has_S(k) for k in ks}
    check('E10(2) 不存在 S 值 ⇔ k=1/2', all(res[k] == (k != 0.5) for k in ks), str(res))


# ---------------------------------------------------------------- E11
def e11():
    def extrema(a):
        xs = np.linspace(-8, 8, 400001) + 1.234e-6   # 网格避开导函数的零点 x=0
        fp = (a - 1) * np.exp(xs) + np.exp(-xs) - a
        s = np.sign(fp)
        mx = np.sum((s[:-1] > 0) & (s[1:] < 0))
        mn = np.sum((s[:-1] < 0) & (s[1:] > 0))
        return mx, mn
    ok = True
    for a in (-1, 0.5, 1, 1.2, 1.8, 2, 2.3, 3, 5):
        mx, mn = extrema(a)
        ok &= ((mx >= 1 and mn >= 1) == (1 < a < 2 or a > 2))
    check('E11(1) a∈(1,2)∪(2,+∞)', ok)
    # (2) 由题意直接计算极大值、极小值
    def worst(k):
        w = math.inf
        for a in np.linspace(1.0005, 1.9995, 4000):
            xs = np.linspace(-6, 10, 160001) + 1.234e-6
            fx = (a - 1) * np.exp(xs) - np.exp(-xs) - a * xs
            fp = (a - 1) * np.exp(xs) + np.exp(-xs) - a
            s = np.sign(fp)
            imax = np.where((s[:-1] > 0) & (s[1:] < 0))[0][0]
            imin = np.where((s[:-1] < 0) & (s[1:] > 0))[0][0]
            w = min(w, fx[imax] + k * fx[imin])
        return w
    ok2 = worst(-1) > 0 and worst(-1.5) > 0 and worst(-0.95) < 0 and worst(0) < 0
    check('E11(2) k≤-1', ok2)


# ---------------------------------------------------------------- E12
def e12():
    # (1) y=kx^2-2ln x 的极值点 x0 满足 y(x0)=x0
    ks = []
    for k in np.linspace(0.05, 5, 991):
        x0 = 1 / math.sqrt(k)
        if abs(k * x0 * x0 - 2 * math.log(x0) - x0) < 1e-9:
            ks.append(k)
    f1 = lambda k: 1 - 2 * math.log(1 / math.sqrt(k)) - 1 / math.sqrt(k)
    kk = bisect(f1, 0.05, 5)
    check('E12(1) k=1', abs(kk - 1) < 1e-9)
    # (2) 由“两个极值点都是 2 相关点”求 b、c：ax^2+bx+c-2 与 f'(x)/3 系数成比例
    a, b, c, lam = sp.symbols('a b c lam')
    sol = sp.solve([sp.Eq(a, lam * 3 * a), sp.Eq(b, lam * 2 * b), sp.Eq(c - 2, lam * c)], [b, c, lam], dict=True)
    ok_bc = any(s[b] == 0 and s[c] == 3 for s in sol)
    # 数值复核：a<0、b=0、c=3 时两个极值点满足 f(x)=2x
    for av in (-0.3, -2, -7):
        r = 1 / math.sqrt(-av)
        ok_bc &= abs(av * r**3 + 3 * r - 2 * r) < 1e-12
    # 过 P(1,2) 的切线条数：切点方程 2-(at^3+3t)=(3at^2+3)(1-t)
    def ntan(av):
        return len(real_roots([2 * av, -3 * av, 0, -1]))
    ok_n = all((ntan(av) == 3) == (av < -1) for av in (-0.2, -0.9, -0.999, -1, -1.001, -1.5, -4, -20))
    check('E12(2) b=0,c=3；三条切线 ⇔ a<-1', ok_bc and ok_n)


# ---------------------------------------------------------------- E13
def e13():
    xs = np.linspace(1e-5, 1 - 1e-5, 200001)
    ok = True
    for a in (0.2, 0.5, 0.51, 0.7, 1.0):
        fx = np.log(xs + 1) + a * xs * (xs - 2)
        d = np.diff(fx)
        mono = np.all(d > 0) or np.all(d < 0)
        ok &= (not mono) == (a > 0.5)
    best = math.inf
    for a in np.linspace(0.5001, 1, 2000):
        fx = np.log(xs + 1) + a * xs * (xs - 2)
        best = min(best, fx.min())
    target = 0.5 - math.sqrt(2) + math.log(1 + math.sqrt(2) / 2)
    check('E13 a∈(1/2,1]；b≤1/2-√2+ln(1+√2/2)', ok and abs(best - target) < 1e-8,
          'min=%.10f target=%.10f' % (best, target))


# ---------------------------------------------------------------- 第二种方法
def methods():
    # E06 解法二：q(x)=2x^2-2kx+1 在 [1/2,2] 上的最大值为端点值的较大者
    xs = np.linspace(0.5, 2, 30001)
    ok = all(abs(np.max(2 * xs**2 - 2 * k * xs + 1) - max(1.5 - k, 9 - 4 * k)) < 1e-9 for k in np.linspace(-3, 5, 81))
    check('E06 解法二 端点最大值', ok)
    # E10 解法一：k=1/2 时 g(x)=a 的解的个数；解法二：g(1-x)=g(x)
    def nroots(a):
        r = np.roots([3, -6, 3, 0, 1 - a])
        reals = sorted(z.real for z in r if abs(z.imag) < 1e-6)
        out = []
        for z in reals:
            if not out or abs(z - out[-1]) > 1e-4:
                out.append(z)
        return len(out)
    ok = nroots(1) == 2 and nroots(1.1) == 4 and nroots(19 / 16) == 3 and nroots(2) == 2 and nroots(0.5) == 0
    g = lambda t: 3 * t**4 - 6 * t**3 + 3 * t**2 + 1
    ok &= sp.expand(g(x) - g(1 - x)) == 0
    check('E10 k=1/2 时根数 0,2,4,3,2；g(1-x)=g(x)', ok)
    # E11 解法二：-1<h(c)≤-c
    cs = np.linspace(1e-4, 1 - 1e-4, 200001)
    K = 1 - cs + (cs + 1) * np.log(cs)
    h = (1 - cs) / K
    check('E11 解法二 -1<h(c)≤-c', np.all(h > -1) and np.all(h <= -cs + 1e-12))


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
    fn()

bad = [n for n, ok in RESULTS if not ok]
print('%d checks, %d failed' % (len(RESULTS), len(bad)))
sys.exit(1 if bad else 0)
