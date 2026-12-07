#!/usr/bin/env python3
"""第三课 MMS2 例题答案的独立验算。

每个检查都从题设出发做数值或符号计算，再与讲义答案比较。
运行：python3 checks/verify_mms2.py
"""
import math
import numpy as np
import sympy as sp

RESULTS = []


def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond), detail))


def strictly_inc(ys):
    return bool(np.all(np.diff(ys) > 0))


def strictly_dec(ys):
    return bool(np.all(np.diff(ys) < 0))


# 例1：y=f(2x-1) 的定义域为 [0,2]
def ex01():
    D = (min(2 * 0 - 1, 2 * 2 - 1), max(2 * 0 - 1, 2 * 2 - 1))       # 2x-1 在 [0,2] 上的值域
    inD = lambda u: D[0] <= u <= D[1]
    xs = np.round(np.arange(-12, 12.0005, 0.0005), 4)
    s1 = [x for x in xs if x >= 0 and inD(math.sqrt(x))]
    check('例1(1) f 的定义域为[-1,3]', D == (-1, 3))
    check('例1(2) f(sqrt x) 的定义域为[0,9]', abs(min(s1)) < 1e-9 and abs(max(s1) - 9) < 1e-9 and len(s1) == 18001)
    s2 = [x for x in xs if inD(x * x) and inD(x - 2)]
    check('例1(2) f(x^2)+f(x-2) 的定义域为[1,sqrt3]', abs(min(s2) - 1) < 1e-9 and abs(max(s2) - math.sqrt(3)) < 5e-4)


# 例2：奇函数，x>0 时 f=2^x+9/(2^x+1)
def ex02():
    xs = np.linspace(1e-6, 30, 600001)
    v = 2.0**xs + 9 / (2.0**xs + 1)
    check('例2 x>0 时最小值为5，在 x=1 取得', abs(v.min() - 5) < 1e-8 and abs(xs[np.argmin(v)] - 1) < 1e-3)
    check('例2 x>0 时值域无上界、包含[5,+inf)', v.max() > 1e8 and np.all(np.diff(v[xs >= 1]) > 0))
    check('例2 (0,5) 中的数取不到', np.all(v >= 5 - 1e-12))


# 例3：F(x)=sqrt(2-|x^2-1|)
def ex03():
    xs = np.linspace(-3, 3, 600001)
    dom = xs[2 - np.abs(xs**2 - 1) >= 0]
    check('例3 定义域为[-sqrt3,sqrt3]', abs(dom.min() + math.sqrt(3)) < 1e-4 and abs(dom.max() - math.sqrt(3)) < 1e-4)
    F = lambda x: np.sqrt(2 - np.abs(x**2 - 1))
    s3 = math.sqrt(3)
    ok = strictly_inc(F(np.linspace(-s3, -1, 2001))) and strictly_dec(F(np.linspace(-1, 0, 2001)))
    ok &= strictly_inc(F(np.linspace(0, 1, 2001))) and strictly_dec(F(np.linspace(1, s3, 2001)))
    check('例3 增区间[-sqrt3,-1]、[0,1]，减区间[-1,0]、[1,sqrt3]', ok)
    check('例3 跨过分界点不再单调', not strictly_inc(F(np.linspace(-1.5, 0.5, 2001))) and not strictly_dec(F(np.linspace(-0.5, 1.5, 2001))))


# 例4：3^x + a/(3^x+1) 在 (0,+inf) 内严格增
def ex05():
    xs = np.linspace(1e-6, 6, 20001)
    good = [a for a in np.round(np.arange(-5, 10.0001, 0.01), 2) if strictly_inc(3.0**xs + a / (3.0**xs + 1))]
    check('例4 a<=4', abs(max(good) - 4) < 1e-9 and min(good) == -5, f'max={max(good)}')


# 例5：f(xy)=f(x)+f(y)，x>1 时 f>0，f(2)=1；以 f=log2 x 为满足题设的函数
def ex06():
    f = lambda x: math.log2(x)
    rng = np.random.default_rng(2)
    ok = all(abs(f(x * y) - f(x) - f(y)) < 1e-9 for x, y in rng.uniform(0.01, 50, (500, 2)))
    check('例5 log2 x 满足题设', ok and f(2) == 1 and f(1.5) > 0)
    xs = np.round(np.arange(3.0005, 10, 0.0005), 4)
    sol = [x for x in xs if f(x) + f(x - 3) <= 2 + 1e-12]
    check('例5(2) 解集为(3,4]', abs(max(sol) - 4) < 1e-9 and abs(min(sol) - 3.0005) < 1e-9)
    # 另一满足题设的函数 2log2 x - log2 2... 取 f=log_2 x 的正倍数 c log2 x 只在 c=1 时 f(2)=1；检验(1)中 f(1)=0
    check('例5(1) f(1)=0', f(1) == 0)


# 例6：y=x^2+|lg(x+sqrt(x^2+1))|+1 的对称性
def ex07():
    f = lambda x: x * x + abs(math.log10(x + math.sqrt(x * x + 1))) + 1
    xs = np.linspace(-20, 20, 2001)
    check('例6 偶函数，图像关于 y 轴对称（选C）', all(abs(f(x) - f(-x)) < 1e-10 for x in xs) and abs(f(0)) > 0)


# 例7：f=(2^x+a)/(2^x-1)
def ex08():
    x, a = sp.symbols('x a', real=True)
    f = (2**x + a) / (2**x - 1)
    expr = sp.simplify((f.subs(x, -x) + f) * (2**x - 1))
    sol = sp.solve(sp.Eq(expr.subs(x, 1), 0), a)
    check('例7(1) 奇函数时 a=1', sol == [1] and sp.simplify((f.subs(x, -x) + f).subs(a, 1)) == 0)
    a2 = sp.solve(sp.Eq(f.subs({x: 2}), a), a)
    check('例7(2) f(2)=a 得 a=2', a2 == [2])
    g = lambda t: (2**t + 2) / (2**t - 1)
    xs = np.round(np.arange(-8, 8.0001, 0.001), 3)
    sol = [t for t in xs if t != 0 and g(t) > 2]
    check('例7(2) 解集为(0,2)', abs(min(sol) - 0.001) < 1e-9 and abs(max(sol) - 1.999) < 1e-9 and len(sol) == 1999)


# 例8（新）：2025黄浦一模 T9，g(x)=x^3 (x>=0)，(-x)^3 (x<0)，解 g(x)<-x
def ex09():
    g = lambda x: x**3 if x >= 0 else (-x)**3
    xs = np.round(np.arange(-5, 5.00001, 0.0005), 4)
    sol = [x for x in xs if g(x) < -x]
    ok = abs(min(sol) + 0.9995) < 1e-9 and abs(max(sol) + 0.0005) < 1e-9 and len(sol) == 1999
    x = sp.symbols('x', real=True)
    s1 = sp.solve_univariate_inequality(x**3 < -x, x, relational=False).intersect(sp.Interval(0, sp.oo))
    s2 = sp.solve_univariate_inequality(-x**3 < -x, x, relational=False).intersect(sp.Interval.open(-sp.oo, 0))
    check('例8 解集为(-1,0)（分段求解取并集）', ok and s1 == sp.S.EmptySet and s2 == sp.Interval.open(-1, 0))
    ts = np.linspace(1e-4, 5, 50001)
    check('例8 解法二 t^3<t（t>0）⇔ 0<t<1', bool(np.all((ts**3 < ts) == (ts < 1))))


# 例9：(2a-1)x+3a (x<1)，a^x (x>=1) 严格减
def ex10():
    xs = np.concatenate([np.linspace(-6, 1, 7001, endpoint=False), np.linspace(1, 8, 3001)])
    def dec(a):
        ys = np.where(xs < 1, (2 * a - 1) * xs + 3 * a, a**xs)
        return strictly_dec(ys)
    good = [a for a in np.round(np.arange(0.001, 3, 0.001), 3) if a != 1 and dec(a)]
    check('例9 a∈[1/4,1/2)', abs(min(good) - 0.25) < 1e-9 and abs(max(good) - 0.499) < 1e-9, f'{min(good)}..{max(good)}')


# 例10：0<a<2 时存在最小值
def ex11():
    xl = np.linspace(-50, 2, 52001)
    xr = 2 + np.logspace(-9, 2, 50001)          # x>2，第一个样本最靠近 2
    def has_min(a):
        L = (a - 2) * xl + 4 * a + 1
        R = 2 * a**(xr - 1)
        lmin = L.min()
        rmin = R.min()
        r_att = np.argmin(R) not in (0, len(R) - 1) or abs(R.max() - R.min()) < 1e-12
        if rmin < lmin - 1e-9:
            return bool(r_att)
        return True
    good = [a for a in np.round(np.arange(0.005, 2, 0.005), 3) if has_min(a)]
    check('例10 a∈(0,1/2]∪{1}', max(g for g in good if g < 1) == 0.5 and 1.0 in good
          and all(g <= 0.5 or g == 1.0 for g in good), f'{good[-3:]}')


# 例11：f(x+1)-2 为奇函数，f 在[1,+inf)严格增；取 f(x)=2+(x-1)^3 与 f(x)=2+(x-1)
def ex12():
    for f in (lambda x: 2 + (x - 1)**3, lambda x: 2 + (x - 1), lambda x: 2 + np.arctan(x - 1)):
        g = lambda x: f(x + 1) - 2
        xs = np.linspace(-5, 5, 101)
        assert all(abs(g(-x) + g(x)) < 1e-12 for x in xs)
        check('例11(1) f(1)=2，七项和为14', abs(f(1) - 2) < 1e-12 and abs(sum(f(k) for k in range(-2, 5)) - 14) < 1e-9)
        ts = np.round(np.arange(-10, 10.0001, 0.001), 3)
        sol = [t for t in ts if f(t) + f(t - 3) > 4 + 1e-12]
        check('例11(2) 解集为(5/2,+inf)', abs(min(sol) - 2.501) < 1e-9 and max(sol) == 10.0)


# 例12：x^3+ax^2-2x 的奇偶性与对称中心
def ex13():
    x, a, t = sp.symbols('x a t', real=True)
    f = x**3 + a * x**2 - 2 * x
    check('例12(1) a=0 时为奇函数', sp.simplify((f.subs(x, -x) + f).subs(a, 0)) == 0)
    check('例12(1) a≠0 时 f(1)≠f(-1)，f(1)+f(-1)=2a', sp.simplify(f.subs(x, 1) - f.subs(x, -1)) == -2
          and sp.simplify(f.subs(x, 1) + f.subs(x, -1) - 2 * a) == 0)
    m = -a / 3
    n = sp.Rational(2, 27) * a**3 + sp.Rational(2, 3) * a
    check('例12(2) 对称中心 (-a/3, 2a^3/27+2a/3)', sp.simplify(f.subs(x, m + t) + f.subs(x, m - t) - 2 * n) == 0)
    mm = sp.symbols('m', real=True)
    s = sp.expand(f.subs(x, mm + t) + f.subs(x, mm - t))
    check('例12(2) 与 t 无关当且仅当 m=-a/3', sp.solve(sp.Eq(s.coeff(t, 2), 0), mm) == [-a / 3])


# 例13 2021杨浦一模 T8 改编：偶函数，x>=0 时 f=2^x-1，解 f(2x-1)<f(x+1)
def ex14():
    from fractions import Fraction as Fr
    def f(x):
        # 由题设直接定义：x>=0 时 2^x-1，x<0 时取 f(-x)（偶函数）
        return 2.0**x - 1 if x >= 0 else 2.0**(-x) - 1
    xs = np.round(np.arange(-6, 6.0001, 0.001), 3)
    sol = [x for x in xs if f(2 * x - 1) < f(x + 1)]
    check('例13 解集为(0,2)', abs(min(sol) - 0.001) < 1e-9 and abs(max(sol) - 1.999) < 1e-9
          and len(sol) == 1999, f'{min(sol)}..{max(sol)}, n={len(sol)}')
    check('例13 端点 0、2 不在解集内', not f(-1) < f(1) and not f(3) < f(3))
    x = -1
    check('例13 x=-1 满足 2x-1<x+1 但不满足原不等式', 2 * x - 1 < x + 1 and not f(2 * x - 1) < f(x + 1) and f(-3) == 7)


# 例14：f=3x+sin x 定义在(-1,1)，f(1-a^2)+f(1-a)<0
def ex15():
    f = lambda x: 3 * x + math.sin(x)
    inD = lambda u: -1 < u < 1
    as_ = np.round(np.arange(-3, 3.0001, 0.0005), 4)
    sol = [a for a in as_ if inD(1 - a * a) and inD(1 - a) and f(1 - a * a) + f(1 - a) < 0]
    check('例14 解集为(1,sqrt2)', abs(min(sol) - 1.0005) < 1e-9 and abs(max(sol) - 1.414) < 1e-3)
    a = sp.symbols('a', real=True)
    loose = sp.solve_univariate_inequality(1 - a**2 < a - 1, a, relational=False)
    check('例14 忽略定义域时得到 a<-2 或 a>1', loose == sp.Union(sp.Interval.open(-sp.oo, -2), sp.Interval.open(1, sp.oo)))


# 例15：f=(1-2^x)/(1+2^x)
def ex16():
    f = lambda x: (1 - 2.0**x) / (1 + 2.0**x)
    xs = np.linspace(-30, 30, 60001)
    check('例15(1) 严格减', strictly_dec(f(xs)))
    ts = np.linspace(-10, 10, 20001)
    good = [k for k in np.round(np.arange(-3, 2.0001, 0.001), 3) if np.all(f(ts**2 - 2 * ts) + f(ts**2 - k) < 0)]
    check('例15(2) k<-1/2', abs(max(good) + 0.501) < 1e-9 and min(good) == -3.0, f'max k={max(good)}')


# 解法二等新增推导中的数值与恒等式
def ex_methods():
    import math as _m
    xs = np.linspace(1e-4, 8, 200001)
    fx = 2**xs + 9 / (2**xs + 1)
    check('例2 解法二 x>0 时最小值 5 在 x=1 处取得', abs(fx.min() - 5) < 1e-6 and abs(xs[np.argmin(fx)] - 1) < 1e-3)
    xs = np.linspace(-_m.sqrt(3), _m.sqrt(3), 600001)
    u = 2 - np.abs(xs**2 - 1)
    du = np.diff(u)
    seg = lambda lo, hi: (xs[:-1] >= lo) & (xs[1:] <= hi)
    ok = (np.all(du[seg(-_m.sqrt(3), -1)] > 0) and np.all(du[seg(-1, 0)] < 0)
          and np.all(du[seg(0, 1)] > 0) and np.all(du[seg(1, _m.sqrt(3))] < 0))
    check('例3 解法二 u=2-|x^2-1| 的单调区间', ok)
    ss = np.linspace(2, 40, 200001)[1:]
    good = [A for A in np.round(np.arange(-3, 9.001, 0.05), 2) if np.all(np.diff(ss + A / ss) > 0)]
    check('例4 解法二 s+a/s 在 (2,+inf) 上严格增当且仅当 a<=4', abs(max(good) - 4) < 1e-9, f'max a={max(good)}')
    F = lambda x: x * x + abs(_m.log10(x + _m.sqrt(x * x + 1))) + 1
    check('例6 解法二 f(0)=1，f(1)>=2', abs(F(0) - 1) < 1e-12 and F(1) >= 2)
    a = sp.symbols('a'); x = sp.symbols('x')
    f8 = (2**x + a) / (2**x - 1)
    check('例7(1) 解法二 f(1)=a+2，f(-1)=-(1+2a)，候选值 a=1',
          sp.simplify(f8.subs(x, 1) - (a + 2)) == 0 and sp.simplify(f8.subs(x, -1) + (1 + 2 * a)) == 0
          and sp.solve(sp.Eq(f8.subs(x, -1), -f8.subs(x, 1)), a) == [1])
    f12 = lambda t: 2 + (t - 1)**3 / 8
    ts = np.linspace(-10, 10, 20001)
    sol = ts[f12(ts) + f12(ts - 3) > 4]
    check('例11(2) 示例函数的解集为 (5/2,+inf)', abs(sol.min() - 2.5) < 2e-3 and abs(f12(ts) + f12(2 - ts) - 4).max() < 1e-9)
    m, n, t = sp.symbols('m n t')
    G = (t + m)**3 + a * (t + m)**2 - 2 * (t + m) - n
    check('例12(2) 解法二 G(t)+G(-t)=2(3m+a)t^2+2(m^3+am^2-2m-n)',
          sp.expand(G + G.subs(t, -t) - (2 * (3 * m + a) * t**2 + 2 * (m**3 + a * m**2 - 2 * m - n))) == 0)
    k = sp.symbols('k')
    check('例15(2) 解法二 判别式 4+8k<0 当且仅当 k<-1/2', sp.solve(sp.Lt(4 + 8 * k, 0), k) == sp.Lt(k, -sp.Rational(1, 2)) or sp.solve(4 + 8 * k, k) == [-sp.Rational(1, 2)])


if __name__ == '__main__':
    for fn in (ex01, ex02, ex03, ex05, ex06, ex07, ex08, ex09, ex10, ex11, ex12, ex13, ex14, ex15, ex16, ex_methods):
        fn()
    bad = [r for r in RESULTS if not r[1]]
    for name, ok, detail in RESULTS:
        print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    raise SystemExit(1 if bad else 0)
