#!/usr/bin/env python3
"""第十七课 MMS2 例题答案的独立验算。

每个检查从题目条件出发（稠密采样、求根计数、精确符号计算），再与讲义答案比较。
scipy.optimize 不可用，求根用自编二分法与 numpy.roots。
运行：python3 checks/verify_mms2.py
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


def real_roots(coeffs, tol=1e-6):
    r = np.roots(coeffs)
    out = []
    for z in r:
        if abs(z.imag) < 1e-6:
            if all(abs(z.real - y) > tol for y in out):
                out.append(z.real)
    return sorted(out)


x = sp.symbols('x', real=True)
xp = sp.symbols('x', positive=True)

# ---------------------------------------------------------------- E01
def e01():
    f = x**3 + 1
    d = sp.diff(f, x)
    ok1 = sp.simplify(d.subs(x, -x) - d) == 0 and f.subs(x, 0) != 0     # ① 的反例
    g = x + sp.sin(x)
    dg = sp.diff(g, x)
    ok2 = sp.simplify(dg.subs(x, x + 2 * sp.pi) - dg) == 0
    xs = np.linspace(-10, 10, 2001)
    gv = lambda t: t + np.sin(t)
    # 对任意 T≠0，g(x+T)-g(x) 不恒为零
    ok2 &= all(np.max(np.abs(gv(xs + T) - gv(xs))) > 1e-3 for T in np.linspace(-30, 30, 6001) if abs(T) > 1e-6)
    check('E01 ①②都是假命题，选 D', ok1 and ok2)


# ---------------------------------------------------------------- E02
def e02():
    y = (2 * xp)**(2 * xp)
    d = sp.diff(y, xp)
    ok = sp.simplify(d - 2 * (2 * xp)**(2 * xp) * (sp.log(2 * xp) + 1)) == 0
    ok &= sp.simplify(sp.exp(xp * sp.log(xp)) - xp**xp) == 0          # g=f∘h
    xs = np.linspace(1e-6, 3, 3000001)
    ys = np.exp(2 * xs * np.log(2 * xs))
    i = int(np.argmin(ys))
    ok &= abs(xs[i] - 1 / (2 * math.e)) < 1e-5 and abs(ys[i] - math.exp(-1 / math.e)) < 1e-10
    check('E02 y\'=2(2x)^{2x}(ln2x+1)，最小值 e^{-1/e}', ok)


# ---------------------------------------------------------------- E03
def e03():
    # 过 P(2,8/3) 的切线：切点 t 满足 8/3 - t^3/3 = t^2(2-t)
    t = sp.symbols('t')
    rr = sp.solve(sp.Eq(sp.Rational(8, 3) - t**3 / 3, t**2 * (2 - t)), t)   # 精确求根（含二重根）
    slopes = sorted(set(sp.simplify(r**2) for r in rr))
    check('E03 斜率 1 或 4', slopes == [1, 4], str(slopes))


# ---------------------------------------------------------------- E04
def e04():
    # (1) 圆心 (a,0) 过 (1,1)，圆的切线斜率 -(1-a)/1 = 2
    a_vals = [a for a in np.linspace(-10, 10, 20001) if abs(a - 1) > 1e-9 and abs(-(1 - a) - 2) < 1e-9]
    check('E04(1) a=3', len(a_vals) == 1 and abs(a_vals[0] - 3) < 1e-6)
    # (2) 公共点处导数相等：2x+2=1/(x+1)，再由函数值相等求 a
    x0 = bisect(lambda t: 2 * t + 2 - 1 / (t + 1), -0.99, 5)
    a = math.log(x0 + 1) - x0 * x0 - 2 * x0
    check('E04(2) a=1/2-ln2/2', abs(a - (0.5 - 0.5 * math.log(2))) < 1e-12, 'a=%.12f' % a)


# ---------------------------------------------------------------- E05
def e05():
    # 题图按 f'(x)=(x+3)(x+1)(x-1)/4 重绘；在稠密网格上解 f'(x)/x<0
    xs = np.linspace(-10, 10, 2000001)
    xs = xs[np.abs(xs) > 1e-9]
    fp = (xs + 3) * (xs + 1) * (xs - 1) / 4
    sel = fp / xs < 0
    expect = ((xs > -3) & (xs < -1)) | ((xs > 0) & (xs < 1))
    check('E05 解集 (-3,-1)∪(0,1)，选 C', np.array_equal(sel, expect))


# ---------------------------------------------------------------- E06
def e06():
    f0 = sp.log(xp) - xp
    ok = f0.subs(xp, 1) == -1 and sp.diff(f0, xp).subs(xp, 1) == 0
    check('E06(1) 切线 y=-1', ok)
    xs = np.linspace(1e-4, 20, 400001)
    ok2 = True
    for a in (0, 0.25, 0.5, 0.9, 1):
        fp = 1 / xs - (a + 1) + a * xs
        if a == 0:
            ok2 &= np.all(fp[xs < 1 - 1e-6] > 0) and np.all(fp[xs > 1 + 1e-6] < 0)
        elif a < 1:
            r = 1 / a
            ok2 &= np.all(fp[(xs < 1 - 1e-6) | (xs > r + 1e-6)] > 0) and np.all(fp[(xs > 1 + 1e-6) & (xs < r - 1e-6)] < 0)
        else:
            ok2 &= np.all(fp >= 0)
    check('E06(2) 单调区间', ok2)


# ---------------------------------------------------------------- E07
def e07():
    xs = np.linspace(1e-6, math.pi - 1e-6, 200001)
    ok = True
    for a in (0.1, 0.5, 0.9, 0.999, 1.0, 1.001, 1.5, 3, 7):
        fv = np.sin(a * xs) - a * np.sin(xs)
        inc = np.all(np.diff(fv) > 0)
        ok &= inc == (a < 1)
    check('E07 a∈(0,1)', ok)


# ---------------------------------------------------------------- E08
def e08():
    xs = np.linspace(-30, 30, 600001) + 1.234e-6
    ok = True
    for a in (-5, 0, 0.5, 0.99, 1, 1.01, 3):
        yp = -(xs**2 - 2 * xs + a) * np.exp(-xs)
        s = np.sign(yp)
        has_min = np.any((s[:-1] < 0) & (s[1:] > 0))
        ok &= has_min == (a < 1)
    check('E08 a∈(-∞,1)', ok)


# ---------------------------------------------------------------- E09
def e09():
    g = sp.E * xp - sp.log(xp)
    pts = sp.solve(sp.Eq(sp.diff(g, xp), 0), xp)
    ok = len(pts) == 1 and sp.simplify(pts[0] - 1 / sp.E) == 0 and sp.simplify(g.subs(xp, pts[0]) - 2) == 0
    check('E09(1) 切点 (1/e,2)', ok)

    def mins(a):
        xs = np.linspace(-20, 20, 400001)
        fmin = np.min(np.exp(xs) - a * xs)
        ys = np.linspace(1e-5, 60, 600001)
        gmin = np.min(a * ys - np.log(ys))
        return fmin, gmin
    As = np.linspace(0.05, 6, 1191)
    diffs = [mins(a)[0] - mins(a)[1] for a in As]
    sols = [As[i] for i in range(len(As) - 1) if diffs[i] == 0 or diffs[i] * diffs[i + 1] < 0]
    check('E09(2) a=1', len(sols) == 1 and abs(sols[0] - 1) < 0.006, str(sols))


# ---------------------------------------------------------------- E10
def e10():
    def is_valley(m):
        xs = np.linspace(2, 4, 200001)
        yp = 2 * (xs - 1) - m / (xs - 1)
        s = np.sign(yp)
        # [2,4] 内先减后增，且转折点在 (2,4) 内部
        changes = np.where((s[:-1] < 0) & (s[1:] > 0))[0]
        return len(changes) == 1 and s[0] < 0 and s[-1] > 0
    ok = all(is_valley(m) == (2 < m < 18) for m in (0.5, 1.9, 2, 2.1, 10, 17.9, 18, 18.5, 30))
    check('E10 m∈(2,18)', ok)


# ---------------------------------------------------------------- E11
def e11():
    ok = True
    for a in (-5, -1.5, -1.42, -1.41, -1, 0, 0.5, 1.41, 1.415, 2, 9):
        n = len(real_roots([a, -3, 0, 2])) if a != 0 else 2
        ok &= (n == 1) == (abs(a) > math.sqrt(2))
    check('E11 a∈(-∞,-√2)∪(√2,+∞)', ok)


# ---------------------------------------------------------------- E12
def e12():
    a = sp.symbols('a')
    F = x**3 - a * x**2 - a * x
    sol = sp.solve(sp.Eq(sp.diff(F, x).subs(x, 1), 0), a)
    ok = sol == [1]
    xs = np.linspace(0.9, 1.1, 3)
    ok &= (3 * 0.9**2 - 2 * 0.9 - 1) < 0 < (3 * 1.1**2 - 2 * 1.1 - 1)
    for m in (-1.2, -1, -0.99, 0, 0.18, 5 / 27, 0.19, 1):
        n = len(real_roots([1, -1, -1, -m]))
        ok &= (n == 3) == (-1 < m < 5 / 27 - 1e-12)
    check('E12 a=1，m∈(-1,5/27)', ok)


# ---------------------------------------------------------------- E13
def e13():
    xs = np.linspace(1e-4, 50, 500001)
    ok = True
    for m in (-3, -0.5, 0.5, 2, 9):
        Hp = -2 * m / xs**3 + 2 / xs
        s = np.sign(Hp)
        mins = xs[1:][(s[:-1] < 0) & (s[1:] > 0)]
        maxs = xs[1:][(s[:-1] > 0) & (s[1:] < 0)]
        if m < 0:
            ok &= len(mins) == 0 and len(maxs) == 0
        else:
            ok &= len(mins) == 1 and len(maxs) == 0 and abs(mins[0] - math.sqrt(m)) < 1e-3
    check('E13(1) m<0 无极值点；m>0 极小值点 √m', ok)
    ts = np.linspace(1e-5, 1, 1000001)
    holds = lambda a: np.all(a / ts**2 + np.log(ts) >= a - 1e-12)
    ok2 = holds(0.5) and holds(0.7) and holds(5) and not holds(0.49) and not holds(0) and not holds(-1)
    check('E13(2) a≥1/2', ok2)



# ---------------------------------------------------------------- 第二种方法
def methods():
    k = sp.symbols('k')
    # E03 解法二：h(x)=x^3/3-k(x-2)-8/3=(x-2)(x^2+2x+4-3k)/3；重根 ⇔ k=4 或 k=1
    h = x**3 / 3 - k * (x - 2) - sp.Rational(8, 3)
    ok = sp.expand(h - (x - 2) * (x**2 + 2 * x + 4 - 3 * k) / 3) == 0
    disc = sp.discriminant(sp.Poly(h, x).as_expr(), x)
    ok &= sorted(sp.solve(sp.Eq(disc, 0), k)) == [1, 4]
    check('E03 解法二 重根 ⇔ k∈{1,4}', ok)
    # E04(1) 解法二：|2a-1|/√5=√((1-a)^2+1) 只有 a=3
    a = sp.symbols('a', real=True)
    sol = sp.solve(sp.Eq((2 * a - 1)**2, 5 * ((1 - a)**2 + 1)), a)
    check('E04(1) 解法二 a=3', sol == [3])
    # E08 解法二：-(x^2-2x+a)=(2x-x^2)-a，p(x)=2x-x^2 的最大值为 1
    ok = sp.expand(-(x**2 - 2 * x + a) - ((2 * x - x**2) - a)) == 0
    ok &= sp.maximum(2 * x - x**2, x) == 1
    check('E08 解法二 分离参数', ok)
    # E10 解法二：y\'=2(x-1)-m/(x-1) 在 (1,+∞) 上严格增；y\'(2)<0<y\'(4) ⇔ 2<m<18
    xs = np.linspace(1.001, 10, 100001)
    ok = all(np.all(np.diff(2 * (xs - 1) - m / (xs - 1)) > 0) for m in (0.5, 3, 17, 40))
    ok &= all(((2 - m < 0) and (6 - m / 3 > 0)) == (2 < m < 18) for m in (1, 2, 2.01, 10, 17.99, 18, 30))
    check('E10 解法二 端点导数符号', ok)


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
    fn()

bad = [n for n, ok in RESULTS if not ok]
print('%d checks, %d failed' % (len(RESULTS), len(bad)))
sys.exit(1 if bad else 0)
