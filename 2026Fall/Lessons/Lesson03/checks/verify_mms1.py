#!/usr/bin/env python3
"""第三课 MMS1 例题答案的独立验算。

每个检查都从题设出发做数值或符号计算，再与讲义答案比较；不以讲义推导出的
中间结论作为前提。运行：python3 checks/verify_mms1.py
"""
import math
import itertools
import numpy as np
import sympy as sp

RESULTS = []


def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond), detail))


def bisect(fun, lo, hi, it=200):
    flo = fun(lo)
    for _ in range(it):
        mid = (lo + hi) / 2
        fm = fun(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


# 例1 控江 T12：f(x)=x^3+2023x，f(1/2-3a)+f(1/2-b)=0，求 (a^2+b^2+a)/(ab) 的最小值
def ex01():
    f = lambda x: x**3 + 2023 * x
    best = (1e9, None)
    for a in np.linspace(1e-4, 0.3333, 4000):
        g = lambda b: f(0.5 - 3 * a) + f(0.5 - b)
        if g(1e-9) * g(5) > 0:
            continue
        b = bisect(g, 1e-9, 5)
        if b <= 0:
            continue
        val = (a * a + b * b + a) / (a * b)
        best = min(best, (val, (a, b)))
    val, (a, b) = best
    check('例1 最小值为5', abs(val - 5) < 1e-4, f'min≈{val:.6f} at a≈{a:.4f}, b≈{b:.4f}')
    check('例1 取等点 a=1/5,b=2/5', abs(a - 0.2) < 2e-3 and abs(b - 0.4) < 4e-3)
    a, b = sp.Rational(1, 5), sp.Rational(2, 5)
    x = sp.symbols('x')
    F = x**3 + 2023 * x
    exact = F.subs(x, sp.Rational(1, 2) - 3 * a) + F.subs(x, sp.Rational(1, 2) - b)
    check('例1 取等点满足条件且目标为5', exact == 0 and (a**2 + b**2 + a) / (a * b) == 5)


# 例2 七宝 T15：取满足题设的若干偶函数，求解集
def ex02():
    ms = np.round(np.arange(-4, 4.0001, 0.001), 3)
    for H in (lambda t: abs(t) - 2, lambda t: abs(t)**3 - 8, lambda t: np.arctan(abs(t)) - math.atan(2)):
        f = lambda t: 2 * t * t + H(t)
        # 题设检验：偶函数、差商条件、f(2)=8
        xs = np.random.default_rng(1).uniform(0, 5, (2000, 2))
        dq_ok = all((f(p) - f(q)) / (p - q) > 2 * (p + q) for p, q in xs if abs(p - q) > 1e-9)
        assert dq_ok and abs(f(2) - 8) < 1e-12 and abs(f(-1.7) - f(1.7)) < 1e-12
        s = ms[[f(m * m + m) <= 2 * (m * m + m)**2 + 1e-12 for m in ms]]
        check('例2 解集为[-2,1]（选A）', abs(s.min() + 2) < 1e-9 and abs(s.max() - 1) < 1e-9
              and len(s) == int(round(3 / 0.001)) + 1, f'{s.min()}..{s.max()}')


# 例3 2021长宁二模 T10：f 为奇函数且在(-inf,0]上严格减，g=xf(x)
def ex03():
    for f in (lambda x: -x, lambda x: -x**3 - x, lambda x: -np.arctan(x), lambda x: -np.sinh(x)):
        g = lambda x: x * f(x)
        xs = np.linspace(1, 2, 401)
        good = [a for a in np.round(np.arange(-4, 4.0001, 0.01), 2)
                if all(g(2 + x) <= g(a * x) + 1e-12 for x in xs)]
        check('例3 a 的范围为[-2,2]', abs(min(good) + 2) < 1e-9 and abs(max(good) - 2) < 1e-9,
              f'{min(good)}..{max(good)}')
    # 非严格单调时答案不确定：f 在[-5,5]上恒为0（仍为奇函数、减函数）
    f = lambda x: -np.sign(x) * max(abs(x) - 5, 0)
    g = lambda x: x * f(x)
    xs = np.linspace(1, 2, 401)
    good = [a for a in np.round(np.arange(-4, 4.0001, 0.01), 2) if all(g(2 + x) <= g(a * x) + 1e-12 for x in xs)]
    check('例3 原题“单调递减”若取非严格义，答案随函数改变', abs(max(good) - 2.5) < 1e-9, f'max a={max(good)}')


# 例4 2022长宁一模 T20
def ex04():
    f = lambda x: 1 / (2**x + 1)
    xs = np.linspace(-10, 10, 20001)
    check('例4(1) f 严格减', np.all(np.diff(f(xs)) < 0))
    x, a, b, t = sp.symbols('x a b t', real=True)
    fx = 1 / (2**x + 1)
    expr = sp.simplify(fx.subs(x, x) + fx.subs(x, -x))
    check('例4(2) f(x)+f(-x)=1', sp.simplify(expr - 1) == 0)
    # 对称中心唯一：f(a+x)+f(a-x) 与 x 无关 => a=0
    u = sp.symbols('u', positive=True)
    tt = sp.symbols('tt', positive=True)
    ident = sp.together(1 / (u * tt + 1) + tt / (u + tt) - 2 / (u + 1))
    num = sp.factor(sp.numer(ident))
    check('例4(2) 恒等式分子为 u(u-1)(t-1)^2 的倍数', sp.simplify(num / (u * (u - 1) * (tt - 1)**2)).is_number, str(num))
    # (3) 直接按题设搜索：存在 m，对任意 x1∈[1,n] 存在 x2∈[1,3/2] 使 f(1-m x1)+f(x1 x2)=1
    def feasible(n):
        x1s = np.linspace(1, n, 120)
        for m in np.linspace(0, 4, 801):
            ok = True
            for x1 in x1s:
                h = lambda x2: f(1 - m * x1) + f(x1 * x2) - 1
                if h(1) * h(1.5) > 1e-15:
                    ok = False
                    break
            if ok:
                return True
        return False
    check('例4(3) n=2 可行', feasible(2.0))
    check('例4(3) n=2.05 不可行', not feasible(2.05))
    # 量词次序：m 可随 x1 变化时，任意 n 均可
    n = 10.0
    ok_all = all(abs(f(1 - (1 + 1 / x1) * x1) + f(x1 * 1) - 1) < 1e-12 for x1 in np.linspace(1, n, 50))
    check('例4(3) 若 m 可依赖 x1，则对 n=10 也成立（原题设需改写）', ok_all)


# 例5 2023嘉定二模 T21
def ex05():
    x = sp.symbols('x', real=True)
    f = x + 2 * sp.sin(x)
    check('例5(1) f(pi+x)+f(pi-x)=2pi', sp.simplify(f.subs(x, sp.pi + x) + f.subs(x, sp.pi - x) - 2 * sp.pi) == 0)
    F = lambda t: t + 2 * np.sin(t)
    rng = np.random.default_rng(3)
    ok = True
    for _ in range(200):
        d = rng.uniform(-1, 1)
        a1 = math.pi - 99 * d / 2   # 使 S100=100pi
        seq = a1 + d * np.arange(100)
        ok &= abs(seq.sum() - 100 * math.pi) < 1e-9 and abs(F(seq).sum() - 100 * math.pi) < 1e-8
    check('例5(2) S100=100pi 时 T100=100pi（随机等差数列）', ok)
    t0 = bisect(lambda t: F(t) - math.pi, math.pi / 3, math.pi / 2)
    check('例5(2) 反例：t0∈(pi/3,pi/2)，常数列 T100=100pi 而 S100≠100pi',
          abs(100 * F(t0) - 100 * math.pi) < 1e-9 and abs(100 * t0 - 100 * math.pi) > 1, f't0≈{t0:.4f}')
    check('例5 h(pi/3)<0<h(pi/2)', math.sqrt(3) - 2 * math.pi / 3 < 0 < 2 - math.pi / 2)


# 例6 原创：x+a/x (1<=x<2)，ax+1 (x>=2) 严格增
def ex06():
    def inc(a):
        xs = np.concatenate([np.linspace(1, 2, 4001, endpoint=False), np.linspace(2, 8, 2001)])
        ys = np.where(xs < 2, xs + a / xs, a * xs + 1)
        return np.all(np.diff(ys) > 0)
    good = [a for a in np.round(np.arange(-1, 2.0001, 0.001), 3) if inc(a)]
    check('例6 a∈[2/3,1]', abs(min(good) - 0.667) < 2e-3 and abs(max(good) - 1) < 1e-9, f'{min(good)}..{max(good)}')
    check('例6 a=2/3 精确可取', inc(2 / 3))


# 例7 2021黄浦二模 T12：最小值为 2a
def ex07():
    xl = -np.logspace(-9, 3, 200001)          # 由 -1e-9 到 -1000，第一个样本最靠近 0
    xr = np.concatenate([[0, 2], np.linspace(0, 60, 120001)])

    def fmin(a):
        """返回 (最小值或 None, 下确界)；左段在最靠近 0 的样本处最小时视为取不到。"""
        left = xl**2 - a * xl + a / 2 + 1
        right = np.abs(xr + a) + np.abs(xr - 2)
        lmin, rmin = left.min(), right.min()
        left_attained = np.argmin(left) != 0
        if lmin < rmin and not left_attained:
            return None, lmin
        return min(lmin, rmin), min(lmin, rmin)
    sols, near_inf = [], []
    for a in np.round(np.arange(-12, 6.0001, 0.001), 3):
        m, inf = fmin(a)
        if m is not None and abs(m - 2 * a) < 2e-3:
            sols.append(a)
        if m is None and abs(inf - 2 * a) < 2e-3:
            near_inf.append(a)
    target = -3 - math.sqrt(13)
    check('例7 数值解集中于 -3-sqrt13', len(sols) > 0 and all(abs(s - target) < 5e-3 for s in sols), f'{sols[:2]}...{sols[-2:]}')
    check('例7 a=2/3 时下界恰为 2a 但取不到（无最小值）', len(near_inf) > 0 and all(abs(s - 2 / 3) < 5e-3 for s in near_inf),
          f'{near_inf[:2]}...{near_inf[-2:]}')
    a = target
    xv = a / 2
    check('例7 a=-3-sqrt13 时左段最小值=2a 且 <= |a+2|', abs(xv**2 - a * xv + a / 2 + 1 - 2 * a) < 1e-12 and 2 * a <= abs(a + 2))
    # a>=0 时无最小值：x->0^- 的极限 a/2+1 小于右段最小值 a+2 且取不到
    for a in (0, 0.5, 3):
        q = lambda x: x * x - a * x + a / 2 + 1
        check(f'例7 a={a} 无最小值', a / 2 + 1 < a + 2 and all(q(-10**-k) > a / 2 + 1 for k in range(1, 8))
              and q(-1e-7) < a + 2)


# 例8 2024青浦一模 T10：值域为 R
def ex08():
    def covers(a):
        # 右段值域 [1,+inf)；检查左段对 y<1 是否有 x<0 的解（解二次方程）
        for y in np.linspace(-60, 0.999, 400):
            # x + a/x + 3a = y  <=>  x^2 + (3a-y)x + a = 0
            B, C = 3 * a - y, a
            D = B * B - 4 * C
            if D < 0:
                return False
            r = [(-B - math.sqrt(D)) / 2, (-B + math.sqrt(D)) / 2]
            if not any(v < 0 for v in r):
                return False
        return True
    good = [a for a in np.round(np.arange(-3, 3.0001, 0.005), 3) if covers(a)]
    neg = [a for a in good if a < 0]
    pos = [a for a in good if a >= 0]
    check('例8 a<0 全部满足', len(neg) == 600)
    check('例8 a>=0 时恰为 a>=1', abs(min(pos) - 1) < 1e-9 and all(a >= 1 for a in pos), f'min pos={min(pos)}')
    # 直接按函数取值抽样复核 a=-1、a=1 两种情形左段的值域
    xs = -np.logspace(-6, 4, 200001)
    lneg = xs - 1 / xs - 3
    lpos = xs + 1 / xs + 3
    check('例8 a=-1 时左段值无上下界；a=1 时左段最大值为1', lneg.min() < -1e3 and lneg.max() > 1e3
          and abs(lpos.max() - 1) < 1e-6)


# 例9 2024松江一模 T11：x f(x+2)=(x+2)f(x)+2，f 偶，求 f(2023)
def ex09():
    from fractions import Fraction as Fr
    # 由 x=-1 与偶性：-f(1)=f(-1)+2=f(1)+2
    f1 = sp.solve(sp.Eq(-sp.Symbol('y'), sp.Symbol('y') + 2), sp.Symbol('y'))[0]
    val = Fr(int(f1))
    k = 1
    while k < 2023:
        val = (Fr(k + 2) * val + 2) / Fr(k)   # x=k: k f(k+2)=(k+2) f(k)+2
        k += 2
    check('例9 f(2023)=-1', val == -1, str(val))
    xx = sp.symbols('x')
    check('例9 f≡-1 满足全部条件', sp.simplify(xx * (-1) - ((xx + 2) * (-1) + 2)) == 0)


# 例10 2024虹口二模 T21
def ex10():
    rng = np.random.default_rng(5)
    P = lambda f, x1, x2: (f(x1) + f(x2)) / (x1 + x2) > 0
    check('例10(1) e^x 不具有性质P', not P(np.exp, 1.0, -2.0))
    g = lambda x: x**3 + x
    pts = rng.uniform(-5, 5, (20000, 2))
    check('例10(1) x^3+x 具有性质P', all(P(g, a, b) for a, b in pts if abs(a + b) > 1e-9))
    # 连续性不可去：f(x)=x+1(x>0)，1/2(x=0)，x-1(x<0) 严格增、具有性质P，但不是奇函数
    h = lambda x: x + 1 if x > 0 else (0.5 if x == 0 else x - 1)
    pts = list(rng.uniform(-3, 3, (20000, 2))) + [(0.0, v) for v in np.linspace(-3, 3, 601) if v != 0]
    okP = all(P(h, a, b) for a, b in pts if abs(a + b) > 1e-12)
    xs = np.linspace(-3, 3, 6001)
    inc = all(h(xs[i]) < h(xs[i + 1]) for i in range(len(xs) - 1))
    check('例10(2) 去掉连续性的反例：性质P且严格增，但 f(0)≠0', okP and inc and h(0.0) != 0)


# 例11 2025静安一模 T21
def ex11():
    xs = np.linspace(0, 1, 201)
    f = lambda x: 3.0**x
    ok = all(f(x) >= 1 for x in xs) and f(1) == 3
    ok &= all(f(x + y) >= f(x) + f(y) - 1 - 1e-12 for x in xs for y in xs if x + y <= 1)
    check('例11(1) 3^x 为 U 型函数', ok)
    # 另取 U 型函数 2x+1 与 3^x，检验(2)(3)
    for F in (lambda x: 2 * x + 1, f, lambda x: 1 + 2 * x**2):
        isU = all(F(x) >= 1 for x in xs) and abs(F(1) - 3) < 1e-12 and all(
            F(x + y) >= F(x) + F(y) - 1 - 1e-12 for x in xs for y in xs if x + y <= 1)
        if not isU:
            continue
        mono = all(F(xs[i]) <= F(xs[i + 1]) for i in range(len(xs) - 1))
        bound = all(F(1 / 3**n) <= 2 / 3**n + 1 + 1e-12 for n in range(1, 12))
        check('例11(2)(3) 对具体 U 型函数成立', mono and bound)
    # f(1)=3 而 f(1/3)>5/3 的函数不是 U 型函数（与(3)的结论一致）
    G = lambda x: 3 * x**0.5
    check('例11 违反(3)结论的函数确实不满足条件①②', not (all(G(x) >= 1 for x in xs)))


# 例12 2020上海高考 T11
def ex12():
    # 必要性：x0=0、1 处两种取值相同
    check('例12 0、1 是 x 与 x^2 相等的全部点', set(sp.solve(sp.Symbol('x')**2 - sp.Symbol('x'))) == {0, 1})
    ok = True
    for a in (-3.5, -1, -0.2, 0.3, 0.999, 1.001, 2, 7):
        fa = lambda x, a=a: a * a if x == a else x
        xs = list(np.linspace(-10, 10, 2001)) + [a]
        ok &= all(fa(x) in (x, x * x) for x in xs) and all(fa(x) != a for x in xs)
    check('例12 a∉{0,1} 时构造 f 满足两个条件', ok)


# 例14 2020上海高考 T16：q1、q2 都是 p 的充分条件
def ex13():
    xs = np.linspace(-10, 10, 4001)
    def p_holds(f, a):
        return bool(np.all(f(xs + a) < f(xs) + f(a)))
    # 满足 q1 的若干函数：严格减且恒正；取 a=1
    for f in (lambda x: np.exp(-x), lambda x: 1 / (1 + np.exp(x)), lambda x: 2 - x / (1 + np.abs(x))):
        assert np.all(np.diff(f(xs)) < 0) and np.all(f(xs) > 0)
        check('例14 q1 => p（取 a=1）', p_holds(f, 1.0))
    # 满足 q2 的若干函数：严格增且 f(x0)=0, x0<0；取 a=x0
    for f, x0 in ((lambda x: x + 2, -2.0), (lambda x: x**3 + 1, -1.0), (lambda x: np.exp(x) - np.exp(-0.5), -0.5)):
        assert np.all(np.diff(f(xs)) > 0) and abs(f(x0)) < 1e-12
        check('例14 q2 => p（取 a=x0）', p_holds(f, x0))
    # 非严格增时的反例：x<=0 时 0，x>0 时 x；对一切 a≠0，p 不成立
    g = lambda x: np.where(x > 0, x, 0.0)
    grid = [a for a in np.linspace(-10, 10, 2001) if abs(a) > 1e-9]
    check('例14 原题取非严格义时 q2 不是 p 的充分条件', g(-1.0) == 0 and not any(p_holds(g, a) for a in grid))

# 例13 2022金山二模 T16：等均函数的个数为 2
def ex14():
    rng = np.random.default_rng(7)
    okx = all(abs((x1 - x1) - ((x1 + 1) - (x1 + 1))) < 1e-12 and abs((x1 + 1) + x1) > 1e-9
              for x1 in rng.uniform(-5, 5, 200))
    check('例13 f=x 满足(2)（取 x2=x1+1）', okx)
    ok = True
    for x1 in rng.uniform(-5, 5, 200):
        if abs(x1) < 1e-3:
            continue
        x2 = 2 / x1
        ok &= abs((2 / x1 - x1) - (x2 - 2 / x2)) < 1e-9 and abs(x2 + x1) > 1e-9
    check('例13 f=2/x 满足(2)', ok)
    t = np.linspace(-20, 20, 400001)
    check('例13 t-sin t 严格增 => sin x 不满足(2)', np.all(np.diff(t - np.sin(t)) > 0))
    dom = lambda x: x != -1
    check('例13 |(x-1)/(x+1)| 的定义域不关于原点对称', dom(1) and not dom(-1))


# 解法二等新增推导中的数值与恒等式
def ex_methods():
    a = sp.symbols('a', positive=True); k = sp.symbols('k')
    expr = sp.expand(k * (a - 3 * a**2) - (10 * a**2 - 5 * a + 1))
    check('例1 解法二 方程为 (10+3k)a^2-(5+k)a+1=0', sp.expand(expr + (10 + 3 * k) * a**2 - (5 + k) * a + 1) == 0)
    check('例1 解法二 判别式 (k-5)(k+3)', sp.expand((5 + k)**2 - 4 * (10 + 3 * k) - (k - 5) * (k + 3)) == 0)
    aa = np.linspace(1e-4, 1 / 3 - 1e-4, 20001)
    kk = (10 * aa**2 - 5 * aa + 1) / (aa - 3 * aa**2)
    check('例1 解法二 目标式在 (0,1/3) 上不小于 5', kk.min() > 5 - 1e-9, f'min={kk.min():.6f}')
    for f in (lambda t: 3 * t * t - 4, lambda t: 2 * t * t + abs(t)**3 - 8):
        check('例2 解法二 f(6)>72（取 x1=6,x2=2）', f(6) > 72 and (f(6) - f(2)) / 4 > 16)
    xs = np.linspace(1, 2, 2001)
    ok = all((np.max((abs(A) - 1) * xs - 2) <= 1e-12) == ((abs(A) - 3 <= 0) and (2 * abs(A) - 4 <= 0))
             for A in np.round(np.arange(-4, 4.001, 0.01), 2))
    check('例3 解法二 一次函数在 [1,2] 上的最大值在端点处取得', ok)
    f = lambda x: 1 / (2**x + 1)
    ts = np.linspace(-6, 6, 241)
    spread = [np.ptp(f(ts) + f(2 * A - ts)) for A in np.linspace(-2, 2, 81)]
    check('例4(2) 解法二 只有 a=0 时 f(x)+f(2a-x) 为常数', min(spread) < 1e-12 and sorted(spread)[1] > 1e-3)
    x = sp.symbols('x')
    g = x - 2 * sp.sin(x)
    check('例5(1) 解法二 g(x)=x-2sin x 为奇函数', sp.simplify(g.subs(x, -x) + g) == 0
          and sp.simplify((x + sp.pi + 2 * sp.sin(x + sp.pi)) - sp.pi - g) == 0)
    q = lambda x, a: x * x - a * x + a / 2 + 1
    check('例7 解法二 a=2 时 f(-1/2)=13/4<4', abs(q(-0.5, 2) - 3.25) < 1e-12)
    ok = True
    for A in (0.5, 1, 2, 5):
        xs = np.linspace(-30, -1e-3, 300001)
        y = xs + A / xs + 3 * A
        ok &= abs(y.max() - (3 * A - 2 * math.sqrt(A))) < 1e-6
    check('例8 解法二 a>0 时左段最大值为 3a-2sqrt a', ok)
    F = sp.Function('F')
    rel = x * (F(x + 2) + 1) - (x + 2) * (F(x) + 1) - (x * F(x + 2) - (x + 2) * F(x) - 2)
    check('例9 解法二 关系式等价于 x[f(x+2)+1]=(x+2)[f(x)+1]', sp.simplify(rel) == 0)
    rng = np.random.default_rng(3)
    ok = True
    for c in rng.uniform(-6, 6, 200):
        r = np.roots([1, c, -2])
        ok &= np.all(np.isreal(r)) and abs(r[0] - r[1]) > 1e-9
    t = np.linspace(-50, 50, 1000001)
    check('例13 解法二 斜率为 1 的直线与 y=2/x 有两个公共点，与 y=sin x 只有一个', ok and np.all(np.diff(t - np.sin(t)) > 0))


if __name__ == '__main__':
    for fn in (ex01, ex02, ex03, ex04, ex05, ex06, ex07, ex08, ex09, ex10, ex11, ex12, ex13, ex14, ex_methods):
        fn()
    bad = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    raise SystemExit(1 if bad else 0)
