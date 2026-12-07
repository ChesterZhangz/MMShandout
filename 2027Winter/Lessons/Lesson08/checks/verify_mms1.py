#!/usr/bin/env python3
"""第八课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（枚举、稠密采样、高精度迭代、精确符号计算），再与讲义答案比较；
不复用讲义解答中的推导结论。最后复算图形注释中的坐标。
运行（在 2027Winter/ 下）：python3 Lessons/Lesson08/checks/verify_mms1.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

import mpmath as mp
import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def bisect(F, a, b, it=200):
    fa = F(a)
    for _ in range(it):
        m = (a + b) / 2
        fm = F(m)
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return (a + b) / 2


# ---------------------------------------------------------------- E01
def e01():
    """f(x)=sqrt(e^x+x-a)，曲线 y=2sin x 上存在 (x0,y0) 使 f(f(y0))=y0；答案 [1,e^2-2]。"""
    def exists(a):
        # f(f(y)) 的定义域：e^y+y-a≥0 且 e^{f(y)}+f(y)-a≥0；e^y+y 严格增，边界由二分法求出
        E = lambda y: math.exp(y) + y
        if E(-2) >= a:
            ystar = -2.0
        elif E(2) < a:
            return False
        else:
            ystar = bisect(lambda y: E(y) - a, -2.0, 2.0)
        # f(y)≥ystar（ystar≤0 时自动成立）
        need = a + max(ystar, 0.0)**2
        if E(-2) >= need:
            lo = -2.0
        elif E(2) < need:
            return False
        else:
            lo = bisect(lambda y: E(y) - need, -2.0, 2.0)
        s = np.unique(np.concatenate([np.logspace(-14, 0, 4000), np.linspace(0, 1, 40001)]))
        ys = lo + (2 - lo) * s
        ys = ys[(ys >= lo) & (ys <= 2)]
        inner = np.maximum(np.exp(ys) + ys - a, 0)
        fy = np.sqrt(inner)
        outer = np.maximum(np.exp(fy) + fy - a, 0)
        F = np.sqrt(outer) - ys
        if np.min(np.abs(F)) < 1e-9:
            return True
        return bool((F[:-1] * F[1:] < 0).any())

    hi = math.e**2 - 2
    ok = True
    for a in np.arange(-3, 9, 0.01):
        a = round(float(a), 6)
        if abs(a - 1) < 0.02 or abs(a - hi) < 0.02:
            continue
        if exists(a) != (1 <= a <= hi):
            ok = False
            print('  E01 mismatch at a =', a)
    check('E01 存在 y0 ⇔ a∈[1,e^2-2]（a 取 -3 到 9，步长 0.01）', ok)
    # 端点精确：a=1，y0=0；a=e^2-2，y0=2
    mp.mp.dps = 50
    f = lambda y, a: mp.sqrt(mp.e**y + y - a)
    e1 = abs(f(f(0, 1), 1) - 0) < 1e-30
    e2 = abs(f(f(2, mp.e**2 - 2), mp.e**2 - 2) - 2) < 1e-25
    check('E01 端点 a=1（y0=0）与 a=e^2-2（y0=2）可取到', e1 and e2)
    wrong = math.exp(-2) - 6
    check('E01 点评：误把 y0 取遍 [-2,2] 时下端点为 e^{-2}-6', abs((math.exp(-2) - 2 - 4) - wrong) < 1e-12)


# ---------------------------------------------------------------- E02
def e02():
    x, a = sp.symbols('x a')
    expr = sp.expand(a - (a - x**2)**2 - x)
    fac = sp.expand(-(x**2 + x - a) * (x**2 - x + 1 - a))
    check('E02 因式分解 f(f(x))-x=-(x^2+x-a)(x^2-x+1-a)', sp.simplify(expr - fac) == 0)
    grid = sorted(set([Fr(k, 40) for k in range(-80, 121)] + [Fr(3, 4), Fr(-1, 4)]))
    ok1 = ok2 = True
    for av in grid:
        poly = sp.Poly(expr.subs(a, sp.Rational(av.numerator, av.denominator)), x)
        roots = [r for r in sp.real_roots(poly)]
        distinct = []
        for r in roots:
            if not any(sp.simplify(r - d) == 0 for d in distinct):
                distinct.append(r)
        allfixed = all(sp.simplify(sp.Rational(av.numerator, av.denominator) - r**2 - r) == 0 for r in distinct)
        if allfixed != (av <= Fr(3, 4)):
            ok1 = False
            print('  E02(1) mismatch at a =', av)
        if (len(distinct) == 4) != (av > Fr(3, 4)):
            ok2 = False
            print('  E02(2) mismatch at a =', av, len(distinct))
    check('E02(1) 实根都是不动点 ⇔ a≤3/4（含 a<-1/4 无实根）', ok1)
    check('E02(2) 四个不同实根 ⇔ a>3/4', ok2)
    r34 = sp.Poly(expr.subs(a, sp.Rational(3, 4)), x)
    check('E02 a=3/4 时实根为 -3/2 与 1/2', set(sp.real_roots(r34)) == {sp.Rational(-3, 2), sp.Rational(1, 2)})


# ---------------------------------------------------------------- E03
def e03():
    """2008全国Ⅰ卷理·T22：f(x)=x-x ln x，0<a1<1；(2) a_n<a_{n+1}<1；(3) k≥(a1-b)/(a1 ln b) 时 a_{k+1}>b。"""
    mp.mp.dps = 40
    f = lambda v: v - v * mp.log(v)
    xs = [mp.mpf(i) / 1000 for i in range(1, 1000)]
    check('E03(1) f\'(x)=-ln x>0 于 (0,1)，f 严格增（采样）', all(f(xs[i]) < f(xs[i + 1]) for i in range(len(xs) - 1)))
    rng = random.Random(3)
    ok2 = True
    ok3 = True
    tight = []
    for _ in range(400):
        a1 = mp.mpf(rng.uniform(1e-3, 0.999))
        a = a1
        for _ in range(60):
            if 1 - a < mp.mpf(10)**-15:
                break
            b = f(a)
            if not (a < b < 1):
                ok2 = False
            a = b
        for _ in range(5):
            bb = a1 + (1 - a1) * mp.mpf(rng.uniform(0.001, 0.999))
            k = int(mp.ceil((a1 - bb) / (a1 * mp.log(bb))))
            v = a1
            for _ in range(k):
                v = f(v)
            if not v > bb:
                ok3 = False
            tight.append(k)
    check('E03(2) 随机首项 60 项内 a_n<a_{n+1}<1', ok2)
    check('E03(3) 随机 a1、b，取最小的正整数 k，a_{k+1}>b', ok3 and min(tight) >= 1)


# ---------------------------------------------------------------- E04
def e04():
    g = lambda t: 1 / (t + 1)
    alpha = (5**0.5 - 1) / 2
    check('E04 g(x)=1/(x+1) 的不动点为 (√5-1)/2', abs(g(alpha) - alpha) < 1e-15)
    rng = random.Random(8)
    xs = [rng.uniform(0, 1000) for _ in range(20000)] + [rng.uniform(0, 3) for _ in range(20000)]
    # 充分性：a=α 时，每个 x 的轨道含 [0,α] 中的点
    ok = True
    for t in xs:
        orbit = [t]
        for _ in range(3):
            orbit.append(g(orbit[-1]))
        if not any(v <= alpha + 1e-15 for v in orbit):
            ok = False
    check('E04 充分性：a=α 时每条轨道都含 [0,α] 中的点（4 万个采样点）', ok)
    # 必要性：a<α 时，指示函数 f=1_{α} 满足条件，且在 [0,a] 上恒为 0
    okn = all(abs(g(t) - alpha) > 1e-12 for t in xs if abs(t - alpha) > 1e-9)
    check('E04 必要性：x≠α 时 g(x)≠α，故 1_{α} 满足 f(x)=f(g(x))；a<α 时 [0,a] 上 f=0', okn)


# ---------------------------------------------------------------- E05
def e05():
    t, x = sp.symbols('t x', positive=True)
    tangent = sp.log(t) + (x - t) / t
    check('E05(1) 切线在 y 轴上的截距为 ln t-1', sp.simplify(tangent.subs(x, 0) - (sp.log(t) - 1)) == 0)
    grid = np.concatenate([np.linspace(1e-4, 50, 200001), [1.0]])
    diff = (np.log(grid) - 1) - (grid - 2)
    check('E05(2) ln x-1≤x-2，仅 x=1 取等', diff.max() <= 1e-15 and abs(diff[-1]) < 1e-15 and (np.abs(diff) < 1e-9).sum() <= 3)
    rng = random.Random(5)
    okstop = True
    for _ in range(20000):
        a1 = rng.uniform(1e-3, 1e4)
        a, k = a1, 1
        while a > 0:
            a = math.log(a) - 1
            k += 1
        if k > a1 / 2 + 2:
            okstop = False
    check('E05(2) 作图必在有限步内停止（2 万个随机首项，项数不超过 a1/2+2）', okstop)

    psi = lambda u: mp.log(mp.log(u) - 1) - 2 * mp.log(u) + u + 1
    mp.mp.dps = 50
    t1 = mp.e**(1 + mp.e**(-10))
    check('E05(3) ψ(t1)<0，ψ(e^2)=e^2-3>0', psi(t1) < 0 and abs(psi(mp.e**2) - (mp.e**2 - 3)) < 1e-40 and psi(mp.e**2) > 0)
    t0 = bisect(psi, t1, mp.e**2)
    a1 = t0
    a2 = mp.log(a1) - 1
    a3 = mp.log(a2) - 1
    ok3 = (0 < a2 < 1) and a3 <= 0 and abs((a3 - a2) - (a2 - a1)) < mp.mpf(10)**-40
    check('E05(3) 存在 a1∈(e,e^2) 使 a1,a2,a3 成等差且 a3<0（k=3）', ok3, 'a1≈%s' % mp.nstr(a1, 8))
    # k≥4 不可能：在 a1 的网格上检验前四项不成等差（误差不能同时为 0）
    best = 1e9
    for a in np.linspace(math.e * 1.0000001, 60, 400001):
        s = [a]
        for _ in range(3):
            if s[-1] <= 0:
                break
            s.append(math.log(s[-1]) - 1)
        if len(s) == 4 and s[2] > 0:
            d = abs((s[2] - s[1]) - (s[1] - s[0])) + abs((s[3] - s[2]) - (s[2] - s[1]))
            best = min(best, d)
    check('E05(3) 项数≥4 时前四项不成等差数列（网格最小偏差远离 0）', best > 0.05, 'min=%.4f' % best)


# ---------------------------------------------------------------- E06
def e06():
    """2006湖南卷理·T19（增第（3）问）：a_{n+1}=a_n-sin a_n，0<a1<1；a_{n+1}<a_n^3/6；lim a_{n+1}/a_n^3=1/6。"""
    mp.mp.dps = 400
    rng = random.Random(6)
    ok1 = ok2 = ok3 = True
    for _ in range(60):
        a = mp.mpf(rng.uniform(1e-3, 0.999))
        for n in range(8):
            if a < mp.mpf(10)**-40:
                break
            b = a - mp.sin(a)
            if not (0 < b < a < 1):
                ok1 = False
            if not b < a**3 / 6:
                ok2 = False
            if not (mp.mpf(1) / 6 - a**2 / 120 < b / a**3 < mp.mpf(1) / 6):
                ok3 = False
            a = b
    check('E06(1) 0<a_{n+1}<a_n<1（随机首项，高精度）', ok1)
    check('E06(2) a_{n+1}<a_n^3/6', ok2)
    a = mp.mpf('0.9')
    for n in range(4):
        b = a - mp.sin(a)
        r = b / a**3
        a = b
    check('E06(3) 1/6-a_n^2/120<a_{n+1}/a_n^3<1/6，且比值趋于 1/6', ok3 and abs(r - mp.mpf(1) / 6) < mp.mpf(10)**-20, 'a_5≈%s，比值≈%s' % (mp.nstr(a, 5), mp.nstr(r, 25)))
    xs = [mp.mpf(i) / 500 for i in range(1, 2000)]
    check('E06 辅助不等式 cos x>1-x^2/2，sin x<x-x^3/6+x^5/120（x>0 采样）', all(mp.cos(x) > 1 - x**2 / 2 and mp.sin(x) < x - x**3 / 6 + x**5 / 120 for x in xs))
    mp.mp.dps = 40


# ---------------------------------------------------------------- E07
def e07():
    mp.mp.dps = 60
    f = lambda v: v**3 - v**2 + v / 2 + mp.mpf(1) / 4
    al = mp.findroot(lambda v: f(v) - v, 0.34)
    uu = lambda v: v**3 - v**2 - v / 2 + Fr(1, 4)
    roots = [r for r in np.roots([1, -1, -0.5, 0.25]) if abs(r.imag) < 1e-12 and 0 < r.real < 0.5]
    check('E07(1) f 在 (0,1/2) 内只有一个不动点', len(roots) == 1 and abs(roots[0].real - float(al)) < 1e-12, 'α≈%s' % mp.nstr(al, 8))
    check('E07 u(1/4)=5/64，u(3/8)=-13/512', uu(Fr(1, 4)) == Fr(5, 64) and uu(Fr(3, 8)) == Fr(-13, 512))
    xn, yn = mp.mpf(0), mp.mpf(1) / 2
    ok = True
    ratio_ok = True
    total = mp.mpf(0)
    sums_ok = True
    for n in range(1, 400):
        xn1, yn1 = f(xn), f(yn)
        if not (xn < xn1 < al < yn1 < yn):
            ok = False
        b, b1 = yn - xn, yn1 - xn1
        if not (0 < b1 < b / 2):
            ratio_ok = False
        total += b
        if not (0 < total < 1):
            sums_ok = False
        xn, yn = xn1, yn1
        if yn - xn < mp.mpf(10)**-55:
            break
    check('E07(1) x_n<x_{n+1}<α<y_{n+1}<y_n', ok)
    check('E07(2) 0<b_{n+1}<b_n/2，Σb_i∈(0,1)', ratio_ok and sums_ok, 'Σ→%s' % mp.nstr(total, 6))
    fp = lambda v: 3 * v * v - 2 * v + 0.5
    g = np.linspace(1e-9, 0.5 - 1e-9, 100001)
    check("E07 (0,1/2) 上 0<f'(x)<1/2；f'(α)≈0.167", (fp(g) < 0.5).all() and (fp(g) > 0).all() and abs(fp(float(al)) - 0.16704) < 1e-4)
    check('E07 点评：Σb_i 的极限约为 0.651', abs(float(total) - 0.651) < 5e-4)


# ---------------------------------------------------------------- E08
def e08():
    mp.mp.dps = 80
    h = lambda t: t + mp.log(1 + t)

    def nxt(v):
        # h 严格增，h(0)=0<v<h(v)，在 (0,v) 上二分
        lo, hi = mp.mpf(0), v
        for _ in range(400):
            m = (lo + hi) / 2
            if h(m) < v:
                lo = m
            else:
                hi = m
        return (lo + hi) / 2

    for x1, lo_f, hi_f, tag in ((mp.mpf(1) / 2, lambda n: mp.mpf(1) / 2**n, lambda n: mp.mpf(4) / (3 * 2**n), '改编 x1=1/2'),
                                (mp.mpf(1), lambda n: mp.mpf(1) / 2**(n - 1), lambda n: mp.mpf(1) / 2**(n - 2), '原题 x1=1')):
        xs = [x1]
        for _ in range(70):
            xs.append(nxt(xs[-1]))
        ok1 = all(0 < xs[i + 1] < xs[i] for i in range(len(xs) - 1))
        ok2 = all(2 * xs[i + 1] - xs[i] <= xs[i] * xs[i + 1] / 2 for i in range(len(xs) - 1))
        ok3 = all(lo_f(n) <= xs[n - 1] <= hi_f(n) for n in range(1, len(xs) + 1))
        check('E08 %s：(1)(2)(3) 对 n≤71 成立' % tag, ok1 and ok2 and ok3)
    xs = [mp.mpf(1) / 2]
    for _ in range(60):
        xs.append(nxt(xs[-1]))
    check('E08 点评：x_{n+1}/x_n→1/2', abs(xs[-1] / xs[-2] - mp.mpf(1) / 2) < 1e-15)
    T = np.linspace(1e-6, 20, 200001)
    psi = T**2 + (T + 2) * np.log1p(T) - 2 * T
    check('E08 ψ(t)=t^2+(t+2)ln(1+t)-2t>0（t>0）', (psi > 0).all())


# ---------------------------------------------------------------- E09
def e09():
    ok1 = all(math.sqrt(q * q / 4) > q * (q * q / 4) for q in np.linspace(1e-3, 1, 1000))
    check('E09(1) √x 是闭函数；对每个 q∈(0,1]，x1=q^2/4 与 0 违反压缩条件', ok1)
    # (2) 离散检验：[0,1] 上取 N+1 个格点，函数值取格点值，相邻差不超过 1/N（1-利普希茨），值域含 0 与 1
    N = 7
    sols = []
    for start in range(N + 1):
        for steps in itertools.product((-1, 0, 1), repeat=N):
            v = [start]
            okp = True
            for s in steps:
                v.append(v[-1] + s)
                if not 0 <= v[-1] <= N:
                    okp = False
                    break
            if okp and min(v) == 0 and max(v) == N:
                sols.append(tuple(v))
    want = {tuple(range(N + 1)), tuple(range(N, -1, -1))}
    check('E09(2) 格点模型中满足条件的函数只有 f(x)=x 与 f(x)=1-x', set(sols) == want, '%d 个' % len(sols))

    # (3) f(x)=|1-k/x| 在 [a,b]⊂(0,+∞) 上连续，值域为 [min,max]；f 在 (0,k] 上减、[k,+∞) 上增，
    # 故最值在端点或 x=k 处取得（负区间上 f>1，值域不可能是负区间）。闭区间即残差
    # R(a,b)=|min-a|+|max-b|=0。在 a≥0.001、b-a≥0.001 的范围内从 240 个（对数均匀分布的）初值做单纯形极小化，
    # 残差小于 1e-9 的点即为闭区间（a→0 或 b-a→0 的近似解在约束边界上残差至少约 1e-6）。
    def R(k, a, b):
        fa, fb = abs(1 - k / a), abs(1 - k / b)
        mn = 0.0 if a <= k <= b else min(fa, fb)
        return abs(mn - a) + abs(max(fa, fb) - b)

    def nelder(F, x0, step=None, it=1500):
        step = step or 0.3 * x0[0]
        pts = [np.array(x0, float), np.array(x0, float) + [step, 0], np.array(x0, float) + [0, step]]
        vals = [F(*p) for p in pts]
        for _ in range(it):
            o = np.argsort(vals); pts = [pts[i] for i in o]; vals = [vals[i] for i in o]
            c = (pts[0] + pts[1]) / 2
            xr = c + (c - pts[2]); fr = F(*xr)
            if fr < vals[0]:
                xe = c + 2 * (c - pts[2]); fe = F(*xe)
                pts[2], vals[2] = (xe, fe) if fe < fr else (xr, fr)
            elif fr < vals[1]:
                pts[2], vals[2] = xr, fr
            else:
                xc = c + .5 * (pts[2] - c); fc = F(*xc)
                if fc < vals[2]:
                    pts[2], vals[2] = xc, fc
                else:
                    pts[1] = pts[0] + .5 * (pts[1] - pts[0]); pts[2] = pts[0] + .5 * (pts[2] - pts[0])
                    vals = [F(*p) for p in pts]
        i = int(np.argmin(vals))
        return pts[i], vals[i]

    def solutions(k):
        def F(a, b):
            if a < 1e-3 or b - a < 1e-3:
                return 10.0 + abs(a) + abs(b)
            return R(k, a, b)
        found = []
        rng = random.Random(9)
        for _ in range(240):
            a0 = math.exp(rng.uniform(math.log(0.002), math.log(2.5)))
            b0 = a0 + math.exp(rng.uniform(math.log(0.01), math.log(2.5)))
            p, v = nelder(F, (a0, b0))
            if v < 1e-9 and not any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-5 for q in found):
                found.append(p)
        return found

    ok3 = True
    for k in [0.01, 0.05, 0.1, 0.2, 0.24, 0.25, 0.3, 1, 3]:
        sol = solutions(k)
        if k < 0.25:
            a0 = (1 - math.sqrt(1 - 4 * k)) / 2
            b0 = (1 + math.sqrt(1 - 4 * k)) / 2
            good = len(sol) == 1 and abs(sol[0][0] - a0) < 1e-6 and abs(sol[0][1] - b0) < 1e-6 and R(k, a0, b0) < 1e-12
        else:
            good = len(sol) == 0
        if not good:
            ok3 = False
            print('  E09(3) k=', k, [tuple(np.round(p, 6)) for p in sol])
    check('E09(3) 0<k<1/4 时 [a,b]=[(1-√(1-4k))/2,(1+√(1-4k))/2] 为唯一解，k≥1/4 时无解（单纯形搜索）', ok3)


# ---------------------------------------------------------------- E10
def e10():
    """2010全国Ⅰ卷理·T22：a1=1，a_{n+1}=c-1/a_n；(1) c=5/2 时 b_n=-(4^{n-1}+2)/3；(2) c∈(2,10/3]。"""
    a = Fr(1)
    ok = True
    for n in range(1, 40):
        if Fr(1) / (a - 2) != Fr(-(4**(n - 1) + 2), 3):
            ok = False
        a = Fr(5, 2) - 1 / a
    check('E10(1) b_n=-(4^{n-1}+2)/3（精确有理运算，n≤39）', ok)

    def good(c, N):
        a = c if isinstance(c, Fr) else mp.mpf(c)
        a = a ** 0  # 1
        for _ in range(N):
            b = c - 1 / a
            if not (a < b < 3):
                return False
            a = b
        return True
    # 精确有理运算：c=10/3 及区间内若干有理数，前 30 项都满足；区间外的有理数在有限项内失败
    inside = [Fr(201, 100), Fr(5, 2), Fr(3), Fr(33, 10), Fr(10, 3)]
    outside = [Fr(2), Fr(199, 100), Fr(1), Fr(334, 100), Fr(18, 5), Fr(39, 10), Fr(4)]
    ok_in = all(good(c, 30) for c in inside)
    ok_out = all(not good(c, 400) for c in outside)
    check('E10(2) c∈(2,10/3] 的有理样本前 30 项满足；c=2,1.99,1,3.34,3.6,3.9,4 不满足', ok_in and ok_out)
    q = lambda c: (c + math.sqrt(c * c - 4)) / 2
    check('E10(2) 较大不动点 q(10/3)=3，c>10/3 时 q>3', abs(q(10 / 3) - 3) < 1e-12 and q(3.34) > 3)
    a2 = Fr(18, 5) - 1
    check('E10 点评：c=18/5 时 a_2=13/5，a_3=209/65>3', a2 == Fr(13, 5) and Fr(18, 5) - 1 / a2 == Fr(209, 65) > 3)


# ---------------------------------------------------------------- E11
def e11():
    import math as _m
    def seq(a1, t, N):
        out = [a1]
        for _ in range(N - 1):
            d = 1 - t * out[-1]
            if abs(d) < 1e-12:
                return None
            out.append((out[-1] + t) / d)
        return out
    # (1) t=√3：a1=±√3/3 使某项无定义；其余首项各项有定义，最小正周期 3
    t = _m.sqrt(3)
    ok1 = True
    for a1 in [_m.sqrt(3) / 3, -_m.sqrt(3) / 3]:
        x = a1; undefined = False
        for _ in range(5):
            if abs(1 - t * x) < 1e-9:
                undefined = True; break
            x = (x + t) / (1 - t * x)
        ok1 = ok1 and undefined
    for a1 in [-5, -1, 0, 0.3, 1, 2, 7.5]:
        s3 = seq(a1, t, 40)
        ok1 = ok1 and s3 is not None and all(abs(s3[i + 3] - s3[i]) < 1e-6 * (1 + abs(s3[i])) for i in range(30)) \
            and abs(s3[1] - s3[0]) > 1e-6 and abs(s3[2] - s3[0]) > 1e-6
    check('E11(1) t=√3：a1≠±√3/3，最小正周期 3', ok1)
    # (2) 枚举 α=pπ/q（q≤40），最小正周期为 12 的 t 恰为 2±√3；θ1=π/24 时各项有定义
    found = set()
    for q in range(1, 41):
        for p_ in range(1, q):
            if _m.gcd(p_, q) != 1 or not (0 < p_ / q < 0.5):
                continue
            if q == 12:
                found.add(round(_m.tan(p_ * _m.pi / q), 9))
    ok2 = found == {round(2 - _m.sqrt(3), 9), round(2 + _m.sqrt(3), 9)}
    for tv in [2 - _m.sqrt(3), 2 + _m.sqrt(3)]:
        sq = seq(_m.tan(_m.pi / 24), tv, 60)
        ok2 = ok2 and sq is not None
        per = [T for T in range(1, 25) if all(abs(sq[i + T] - sq[i]) < 1e-6 * (1 + abs(sq[i])) for i in range(30))]
        ok2 = ok2 and per and per[0] == 12
        ok2 = ok2 and seq(0.0, tv, 10) is None  # a1=0 时 a7 无定义
    check('E11(2) t=2±√3；θ1=π/24 时各项有定义且最小正周期 12；a1=0 不可行', ok2)


def e12():
    opts = {'A': math.sqrt(3), 'B': math.sqrt(3) / 2, 'C': math.sqrt(3) / 3, 'D': 0.0}
    good = []
    for key, y in opts.items():
        r = math.hypot(1, y)
        th = math.atan2(y, 1)
        xs = [r * math.cos(th + k * math.pi / 6) for k in range(12)]
        if all(abs(xs[i] - xs[j]) > 1e-9 for i in range(12) for j in range(i + 1, 12)):
            good.append(key)
    check('E12 只有 B（f(1)=√3/2）使 12 个点横坐标两两不同', good == ['B'])
    y = math.sqrt(3) / 2
    r = math.hypot(1, y)
    th = math.atan2(y, 1)
    xs = sorted(r * math.cos(th + k * math.pi / 6) for k in range(12))
    s3 = math.sqrt(3)
    want = sorted([1, -1, s3 / 4, -s3 / 4, .25, -.25, s3 / 2, -s3 / 2, 1.25, -1.25, 3 * s3 / 4, -3 * s3 / 4])
    check('E12 B 的 12 个横坐标为 ±1,±√3/4,±1/4,±√3/2,±5/4,±3√3/4', all(abs(p - q) < 1e-12 for p, q in zip(xs, want)))
    # 点评：旋转 2π/m（m≥3）时，极角为 π/m 的整数倍当且仅当轨道中有两点横坐标相同
    okm = True
    rng = random.Random(12)
    for m in range(3, 13):
        for t in range(0, 2 * m):
            th0 = math.pi * t / m
            xs_ = [math.cos(th0 + 2 * math.pi * k / m) for k in range(m)]
            if not any(abs(xs_[i] - xs_[j]) < 1e-9 for i in range(m) for j in range(i + 1, m)):
                okm = False
        for _ in range(200):
            th0 = rng.uniform(0, 2 * math.pi)
            if min(abs(th0 * m / math.pi - round(th0 * m / math.pi)), 1) < 1e-3:
                continue
            xs_ = [math.cos(th0 + 2 * math.pi * k / m) for k in range(m)]
            if any(abs(xs_[i] - xs_[j]) < 1e-9 for i in range(m) for j in range(i + 1, m)):
                okm = False
    check('E12 点评：旋转 2π/m（3≤m≤12）时极角为 π/m 的整数倍 ⇔ 有两点横坐标相同', okm)


# ---------------------------------------------------------------- 图形坐标
def figures():
    def orbit(f, x, n):
        s = [x]
        for _ in range(n):
            s.append(f(s[-1]))
        return [round(v, 4) for v in s]

    ok = orbit(lambda v: math.log(v) + 2, 1.0, 4) == [1.0, 2.0, 2.6931, 2.9907, 3.0955]
    ok &= round(bisect(lambda v: math.log(v) + 2 - v, 2, 5), 4) == 3.1462 and round(bisect(lambda v: math.log(v) + 2 - v, .01, 1), 4) == .1586
    ok &= orbit(lambda v: math.exp(-v), 0.0, 5) == [0.0, 1.0, .3679, .6922, .5005, .6062]
    ok &= round(bisect(lambda v: math.exp(-v) - v, 0, 1), 4) == .5671
    ok &= orbit(lambda v: 1 / (v + 1), 2.0, 4) == [2.0, .3333, .75, .5714, .6364]
    ok &= orbit(lambda v: math.log(v) - 1, 4.0, 2) == [4.0, .3863, -1.9512]
    cub = lambda v: v**3 - v**2 + v / 2 + .25
    ok &= orbit(cub, 0.0, 3) == [0.0, .25, .3281, .3417] and orbit(cub, .5, 3) == [.5, .375, .3496, .3453]
    cw = lambda v: 10 / 3 - 1 / v
    ok &= orbit(cw, 1.0, 3) == [1.0, 2.3333, 2.9048, 2.9891]
    ok &= round(cw(.3), 4) == 0 and round(cw(3.6), 4) == 3.0556
    r = math.sqrt(7) / 2
    th = math.atan2(math.sqrt(3) / 2, 1)
    pts = [(round(r * math.cos(th + k * math.pi / 6), 3), round(r * math.sin(th + k * math.pi / 6), 3)) for k in range(6)]
    ok &= pts == [(1.0, .866), (.433, 1.25), (-.25, 1.299), (-.866, 1.0), (-1.25, .433), (-1.299, -.25)]
    check('图形注释中的坐标', ok)


def main():
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, figures):
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print('%d checks, %d failed' % (len(RESULTS), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
