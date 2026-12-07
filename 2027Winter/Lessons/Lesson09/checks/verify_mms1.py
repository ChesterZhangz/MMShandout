#!/usr/bin/env python3
"""第九课 MMS1（切比雪夫多项式）例题答案与要点结论的独立验算。

每个检查只从题目条件出发（稠密采样、线性规划、精确符号计算、高精度数值），
再与讲义答案比较；不复用讲义解答中的推导结论。运行（在 2027Winter/ 下）：
    python3 Lessons/Lesson09/checks/verify_mms1.py
"""
import math
import sys
from fractions import Fraction as Fr

import mpmath as mp
import numpy as np
import sympy as sp

RESULTS = []
mp.mp.dps = 50


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x, t, c, th = sp.symbols('x t c theta', real=True)


def T(n, var=x):
    a, b = sp.Integer(1), var
    if n == 0:
        return a
    for _ in range(n - 1):
        a, b = b, sp.expand(2 * var * b - a)
    return b


def U(n, var=x):
    a, b = sp.Integer(1), 2 * var
    if n == 0:
        return a
    for _ in range(n - 1):
        a, b = b, sp.expand(2 * var * b - a)
    return b


def Tnum(n, v):
    a, b = 1.0, v
    if n == 0:
        return np.ones_like(v)
    for _ in range(n - 1):
        a, b = b, 2 * v * b - a
    return b


# ------------------------------------------------------------ 要点结论
def conclusions():
    thv = np.linspace(-7, 7, 2001)
    ok = all(np.allclose(Tnum(n, np.cos(thv)), np.cos(n * thv), atol=1e-9) for n in range(11))
    ok = ok and all(sp.Poly(T(n), x).LC() == 2**(n - 1) and sp.Poly(T(n), x).degree() == n for n in range(1, 12))
    ok = ok and all(sp.expand(T(n).subs(x, -x) - (-1)**n * T(n)) == 0 for n in range(12))
    check('结论1（1）（2）（3）：T_n(cosθ)=cos nθ，首项系数 2^{n-1}，奇偶性', ok)
    ok = all(sp.expand(T(m).subs(x, T(n)) - T(m * n)) == 0 for m in range(0, 6) for n in range(0, 6))
    check('结论1（4）：T_m(T_n(x))=T_{mn}(x)（m,n≤5，多项式恒等）', ok)
    ok = True
    for n in range(0, 9):
        f = sp.lambdify(th, U(n, sp.cos(th)) * sp.sin(th) - sp.sin((n + 1) * th))
        ok = ok and np.allclose(f(thv), 0, atol=1e-8) and sp.Poly(U(n), x).LC() == 2**n
    for n in (1, 3, 5, 7, 9):
        f = sp.lambdify(th, sp.sin(n * th) - (-1)**((n - 1) // 2) * T(n, sp.sin(th)))
        ok = ok and np.allclose(f(thv), 0, atol=1e-8)
    check('结论2：sin(n+1)θ=sinθ·U_n(cosθ)；n 为奇数时 sin nθ=(-1)^{(n-1)/2}T_n(sinθ)', ok)
    ok = True
    xs = np.linspace(-1, 1, 200001)
    for n in range(1, 10):
        vals = Tnum(n, xs)
        ok = ok and np.max(np.abs(vals)) <= 1 + 1e-12
        roots = np.sort(np.real(np.roots(sp.Poly(T(n), x).all_coeffs())))
        want = np.sort([math.cos((2 * k - 1) * math.pi / (2 * n)) for k in range(1, n + 1)])
        ok = ok and np.allclose(roots, want, atol=1e-8)
        eta = [math.cos(k * math.pi / n) for k in range(n + 1)]
        ok = ok and all(abs(float(Tnum(n, np.array(e))) - (-1)**k) < 1e-9 for k, e in enumerate(eta))
        # |T_n|=1 只在交错点处：离交错点较远的采样点上 |T_n|<1
        far = np.min(np.abs(xs[:, None] - np.array(eta)[None, :]), axis=1) > 1e-3
        ok = ok and np.max(np.abs(vals[far])) < 1 - 1e-7
    check('结论3：[-1,1] 上 |T_n|≤1，零点 cos((2k-1)π/2n)，|T_n|=1 当且仅当 x=cos(kπ/n)，T_n(η_k)=(-1)^k', ok)
    ok = True
    for n in range(1, 7):
        for alpha in (0.3, 1.0, 2.0, 3.0):
            r = np.sort(np.real(np.roots(sp.Poly(T(n) - sp.cos(alpha), x).all_coeffs())))
            want = np.sort([math.cos((alpha + 2 * k * math.pi) / n) for k in range(n)])
            ok = ok and np.allclose(r, want, atol=1e-7) and np.min(np.diff(want)) > 1e-6 if n > 1 else ok
    tv = np.linspace(0.05, 3.0, 400)
    for n in range(1, 7):
        lhs = np.prod([np.cos(2**k * tv) for k in range(n)], axis=0)
        ok = ok and np.allclose(lhs, np.sin(2**n * tv) / (2**n * np.sin(tv)), atol=1e-9)
    check('结论4（1）（3）：T_n(x)=cosα 的 n 个不同根；二倍角连乘公式', ok)
    ok = True
    for tval in (Fr(3, 2), Fr(-5, 7), Fr(4), Fr(1, 3)):
        X = (tval + 1 / tval) / 2
        for n in range(0, 10):
            ok = ok and (tval**n + tval**(-n) == 2 * Fr(str(T(n).subs(x, sp.Rational(X.numerator, X.denominator)))))
            ok = ok and (tval**(n + 1) - tval**(-(n + 1)) == (tval - 1 / tval) * Fr(str(U(n).subs(x, sp.Rational(X.numerator, X.denominator)))))
    for xv in (1.0, 1.3, 2.5, -1.7, -4.0):
        for n in range(0, 9):
            closed = ((xv + math.sqrt(xv * xv - 1))**n + (xv - math.sqrt(xv * xv - 1))**n) / 2
            ok = ok and abs(closed - float(Tnum(n, np.array(xv)))) < 1e-8 * max(1, abs(closed))
    ok = ok and all(float(Tnum(n, np.array(v))) > 1 for n in range(1, 10) for v in np.linspace(1.0001, 5, 50))
    check('结论5：t^n+t^{-n}=2T_n(x)，t^{n+1}-t^{-n-1}=(t-1/t)U_n(x)；|x|≥1 的表达式；x>1 时 T_n>1', ok)
    xv = np.linspace(-4, 4, 801)
    ok = np.allclose(np.cosh(xv)**2 - np.sinh(xv)**2, 1)
    ok = ok and all(np.allclose(Tnum(n, np.cosh(xv)), np.cosh(n * xv), rtol=1e-9) for n in range(8))
    for n in range(0, 7):
        f = sp.lambdify(x, sp.sinh(x) * U(n, sp.cosh(x)) - sp.sinh((n + 1) * x))
        ok = ok and np.allclose(f(xv), 0, atol=1e-6 * np.cosh(8 * 4))
    ok = ok and np.allclose(np.cosh(2 * xv), 1 + 2 * np.sinh(xv)**2) and np.all(np.diff(np.cosh(xv[xv >= 0])) > 0)
    for cv in (Fr(1, 3), Fr(-3, 2), Fr(1), Fr(-1), Fr(5, 4)):
        for a0, a1 in ((Fr(2), Fr(-1)), (Fr(0), Fr(1)), (Fr(3), Fr(7, 2))):
            seq = [a0, a1]
            for _ in range(15):
                seq.append(2 * cv * seq[-1] - seq[-2])
            cs = sp.Rational(cv.numerator, cv.denominator)
            for n in range(1, 16):
                rhs = a0 * Fr(str(T(n, cs))) + (a1 - cv * a0) * Fr(str(U(n - 1, cs)))
                ok = ok and rhs == seq[n]
    check('结论6：cosh、sinh 的恒等式与单调性；递推 a_{n+1}=2ca_n-a_{n-1} 的解 a_0T_n(c)+(a_1-ca_0)U_{n-1}(c)（例2）', ok)
    ok = True
    rng = np.random.default_rng(1)
    grid = np.cos(np.linspace(0, math.pi, 4001))
    for n in range(1, 7):
        for _ in range(300):
            coef = np.concatenate([[1.0], rng.normal(0, 2, n)])
            ok = ok and np.max(np.abs(np.polyval(coef, grid))) >= 2.0**(1 - n) - 1e-12
        cheb = np.array([float(v) for v in sp.Poly(T(n), x).all_coeffs()]) / 2**(n - 1)
        ok = ok and abs(np.max(np.abs(np.polyval(cheb, grid))) - 2.0**(1 - n)) < 1e-12
    check('结论7（3）：首项系数为 1 的 n 次多项式 M(p)≥2^{1-n}，2^{1-n}T_n 取等号（随机检验）', ok)
    # 例10 所引秋季第二课结论：随机函数值表 g，max|g-a|=max{M-a,a-m}，最小值 (M-m)/2 只在中点取得；|g+b|≤r 的可行 b
    ok = True
    for _ in range(200):
        gv = rng.normal(0, 3, 50)
        M, m = gv.max(), gv.min()
        av = np.linspace(m - 2, M + 2, 801)
        dev = np.max(np.abs(gv[None, :] - av[:, None]), axis=1)
        ok = ok and np.allclose(dev, np.maximum(M - av, av - m)) and abs(dev.min() - (M - m) / 2) < (M - m) / 400 + 1e-12
        r = rng.uniform(0, 6)
        bv = np.linspace(-15, 15, 3001)
        feas = np.all(np.abs(gv[None, :] + bv[:, None]) <= r + 1e-12, axis=1)
        want = (bv >= -r - m - 1e-12) & (bv <= r - M + 1e-12) & (M - m <= 2 * r + 1e-12)
        ok = ok and np.array_equal(feas, want)
    check('例10 所引秋季第二课结论：max|g+b|≥(M-m)/2，|g+b|≤r 可行当且仅当 -r-m≤b≤r-M（随机检验）', ok)


# ------------------------------------------------------------ E01
def e01():
    tt = np.linspace(-1, 1, 200001)
    X = 3 * tt - 4 * tt**3
    Y = 2 * tt * np.sqrt(1 - tt**2)
    tht = np.arcsin(tt)
    check('E01 t=sinθ 时 x=sin3θ，y=sin2θ', np.allclose(X, np.sin(3 * tht)) and np.allclose(Y, np.sin(2 * tht)))
    T_ = sp.symbols('T_', real=True)
    xs = sp.solve(sp.Eq(3 * T_ - 4 * T_**3, 0), T_)
    ys = sp.solve(sp.Eq(2 * T_ * sp.sqrt(1 - T_**2), 0), T_)
    pts = set()
    for r in list(xs) + list(ys):
        if -1 <= r <= 1:
            pts.add((sp.nsimplify(3 * r - 4 * r**3), sp.nsimplify(sp.simplify(2 * r * sp.sqrt(1 - r**2)))))
    want = {(1, 0), (0, 0), (-1, 0), (0, sp.sqrt(3) / 2), (0, -sp.sqrt(3) / 2)}
    check('E01 与坐标轴的全部公共点 (±1,0)、(0,±√3/2)、O', pts == want, str(pts))
    key = {sp.Rational(1, 2): (1, sp.sqrt(3) / 2), sp.sqrt(2) / 2: (sp.sqrt(2) / 2, 1),
           sp.sqrt(3) / 2: (0, sp.sqrt(3) / 2), sp.Integer(1): (-1, 0), sp.Integer(-1): (1, 0)}
    ok = all(sp.simplify(3 * k - 4 * k**3 - v[0]) == 0 and sp.simplify(2 * k * sp.sqrt(1 - k**2) - v[1]) == 0 for k, v in key.items())
    ok = ok and abs(X.max() - 1) < 1e-9 and abs(Y.max() - 1) < 1e-9 and abs(tt[np.argmax(Y)] - math.sqrt(2) / 2) < 1e-4
    check('E01 A(1,√3/2)、最高点 B(√2/2,1)、C(0,√3/2)、D(-1,0)、E(1,0)；|x|,|y|≤1', ok)
    ok = np.allclose(3 * (-tt) - 4 * (-tt)**3, -X) and np.allclose(2 * (-tt) * np.sqrt(1 - tt**2), -Y)
    near0 = (np.abs(X) + np.abs(Y)) < 1e-6
    ok = ok and np.all(np.abs(tt[near0]) < 1e-6)
    seg1 = (tt > 1e-6) & (tt < math.sqrt(3) / 2 - 1e-6)
    seg2 = (tt > math.sqrt(3) / 2 + 1e-6) & (tt < 1 - 1e-6)
    ok = ok and np.all(X[seg1] > 0) and np.all(Y[seg1] > 0) and np.all(X[seg2] < 0) and np.all(Y[seg2] > 0)
    check('E01 关于原点对称；只在 t=0 时过原点；各段所在象限', ok)
    # 原点处切线：t→0 时 y/x→2/3
    sm = tt[(np.abs(tt) > 1e-6) & (np.abs(tt) < 1e-3)]
    ratio = (2 * sm * np.sqrt(1 - sm**2)) / (3 * sm - 4 * sm**3)
    check('E01 原点处切线斜率 2/3', np.allclose(ratio, 2 / 3, atol=1e-5))
    # 不自交：参数相距较远的两点距离有正的下界
    th2 = np.linspace(-math.pi / 2, math.pi / 2, 3001)
    P = np.stack([np.sin(3 * th2), np.sin(2 * th2)], 1)
    D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    idx = np.arange(len(th2))
    far = np.abs(th2[:, None] - th2[None, :]) > 0.2
    check('E01 曲线不自交（参数差>0.2 的点对距离 >0.1）', D[far].min() > 0.1, '%.4f' % D[far].min())


# ------------------------------------------------------------ E02（2022新高考Ⅱ卷·T8）
def e02():
    # 由赋值独立推出整数点的值：f(0)=2，f(k+1)=f(k)-f(k-1)
    f = {0: Fr(2), 1: Fr(1)}
    for k in range(1, 30):
        f[k + 1] = f[k] - f[k - 1]
    s = sum(f[k] for k in range(1, 23))
    check('E02 由递推得 Σ_{k=1}^{22} f(k)=-3（选 A），周期 6', s == -3 and all(f[k + 6] == f[k] for k in range(0, 24))
          and [f[k] for k in range(7)] == [2, 1, -1, -2, -1, 1, 2])
    rng = np.random.default_rng(5)
    X, Y = rng.uniform(-20, 20, 5000), rng.uniform(-20, 20, 5000)
    F = lambda v: 2 * np.cos(np.pi * v / 3)
    ok = np.allclose(F(X + Y) + F(X - Y), F(X) * F(Y)) and abs(F(1) - 1) < 1e-12
    ok = ok and all(abs(float(f[k]) - 2 * float(T(k).subs(x, sp.Rational(1, 2)))) < 1e-12 for k in range(12))
    check('E02 f(x)=2cos(πx/3) 满足方程与 f(1)=1；f(k)=2T_k(1/2)', ok)
    # 点评：f(1)=2cosθ 时 f(k)=2cos kθ；y=x 得 f(2x)=f(x)^2-2
    ok = True
    for c1 in (0.3, -1.4, 1.9):
        g = [2.0, c1]
        for _ in range(12):
            g.append(c1 * g[-1] - g[-2])
        thv = math.acos(c1 / 2)
        ok = ok and np.allclose(g, [2 * math.cos(k * thv) for k in range(len(g))])
    ok = ok and np.allclose(F(2 * X), F(X)**2 - 2)
    check('E02 点评：f(1)=2cosθ 时 f(k)=2cos kθ；f(2x)=f(x)²-2', ok)


# ------------------------------------------------------------ E03（2018全国Ⅰ卷理·T16）
def e03():
    xs = np.linspace(0, 2 * math.pi, 2000001)
    fv = 2 * np.sin(xs) + np.sin(2 * xs)
    xm = xs[np.argmin(fv)]
    check('E03 2sin x+sin2x 的最小值为 -3√3/2，在 x=5π/3 处取得', abs(fv.min() + 3 * math.sqrt(3) / 2) < 1e-10
          and abs(xm - 5 * math.pi / 3) < 1e-5)
    X = sp.symbols('X', real=True)
    fx = 2 * sp.sin(X) + sp.sin(2 * X)
    ok = sp.simplify(sp.diff(fx, X) - 2 * (2 * sp.cos(X) - 1) * (sp.cos(X) + 1)) == 0
    ok = ok and sp.simplify(fx.subs(X, 5 * sp.pi / 3) + 3 * sp.sqrt(3) / 2) == 0
    cv = np.linspace(-1, 1, 200001)
    q = 4 * (1 - cv**2) * (1 + cv)**2
    ok = ok and abs(q.max() - 27 / 4) < 1e-9 and abs(cv[np.argmax(q)] - 0.5) < 1e-4
    check('E03 f\'=2(2cos x-1)(cos x+1)；f²=4(1-c²)(1+c)² 的最大值 27/4 在 c=1/2', ok)


# ------------------------------------------------------------ E04
def e04():
    d = lambda deg: mp.cos(mp.pi * deg / 180)
    prod = d(20) * d(40) * d(80)
    rec = 1 / d(40) + 1 / d(80) - 1 / d(20)
    check('E04（1）cos20°cos40°cos80°=1/8', abs(prod - mp.mpf(1) / 8) < mp.mpf(10)**-45)
    check('E04（2）1/cos40°+1/cos80°-1/cos20°=6', abs(rec - 6) < mp.mpf(10)**-45)
    ok = all(abs(8 * d(a)**3 - 6 * d(a) - 1) < mp.mpf(10)**-45 for a in (20, 140, 260))
    check('E04 解法二：cos20°、cos140°、cos260° 是 8x³-6x-1=0 的根', ok)


# ------------------------------------------------------------ E05
def e05():
    check('E05 T_4-T_3=(x-1)(8x³+4x²-4x-1)', sp.expand(T(4) - T(3) - (x - 1) * (8 * x**3 + 4 * x**2 - 4 * x - 1)) == 0)
    cs = [mp.cos(2 * k * mp.pi / 7) for k in (1, 2, 3)]
    ok = all(abs(8 * v**3 + 4 * v**2 - 4 * v - 1) < mp.mpf(10)**-45 for v in cs) and len(set(mp.nstr(v, 30) for v in cs)) == 3
    check('E05（1）cos(2kπ/7)（k=1,2,3）是三个不同的根', ok)
    s = sum(cs)
    p = mp.cos(mp.pi / 7) * mp.cos(2 * mp.pi / 7) * mp.cos(3 * mp.pi / 7)
    check('E05（2）和 = -1/2，cos(π/7)cos(2π/7)cos(3π/7)=1/8',
          abs(s + mp.mpf(1) / 2) < mp.mpf(10)**-45 and abs(p - mp.mpf(1) / 8) < mp.mpf(10)**-45)


# ------------------------------------------------------------ E06
def e06():
    sols = sp.solve(sp.Eq(t + 1 / t, 3), t)
    ok = len(sols) == 2 and all(sp.simplify(s**5 + s**-5 - 123) == 0 for s in sols)
    check('E06（1）t+1/t=3 的两个解都使 t^5+t^{-5}=123', ok)
    ok = True
    xs = [Fr(1) + Fr(k, 40) for k in range(1, 400)]
    for n in range(1, 13):
        Tn = sp.Poly(T(n), x).all_coeffs()
        for xv in xs:
            val = sum(Fr(int(cf)) * xv**(len(Tn) - 1 - i) for i, cf in enumerate(Tn))
            diff = val - 1 - n * n * (xv - 1)
            ok = ok and (diff > 0 if n >= 2 else diff == 0)
        ok = ok and sp.Poly(T(n), x).eval(1) == 1
    check('E06（2）x≥1 时 T_n(x)≥1+n²(x-1)（n≤12，精确有理数；n≥2 时 x>1 严格）', ok)


# ------------------------------------------------------------ E07
def e07():
    xs = np.linspace(0, 6, 600001)
    def mn(a):
        return np.min(np.cosh(2 * xs) - a * np.sinh(xs))
    av = np.linspace(-5, 5, 2001)
    m = np.array([mn(a) for a in av])
    hits = av[np.abs(m - 0.25) < 0.01]
    check('E07（1）最小值为 1/4 的 a 只在 √6 附近', len(hits) > 0 and np.all(np.abs(hits - math.sqrt(6)) < 0.02))
    a = mp.sqrt(6)
    s0 = a / 4
    x0 = mp.asinh(s0)
    check('E07（1）a=√6 时在 x=arsinh(√6/4)≥0 处取最小值 1/4', abs(mp.cosh(2 * x0) - a * mp.sinh(x0) - mp.mpf(1) / 4) < mp.mpf(10)**-40
          and abs(mn(math.sqrt(6)) - 0.25) < 1e-9)
    ok = True
    for xv in [mp.mpf(k) / 200 for k in range(1, 4001)]:
        ok = ok and (mp.cosh(xv) - mp.cos(xv) - xv * xv) > 0
    check('E07（2）m=1 时 cosh x-cos x-x²>0（0<x≤20，50 位精度）', ok)
    ok = True
    for eps in (mp.mpf('0.001'), mp.mpf('0.01'), mp.mpf('0.5')):
        mm = 1 + eps
        found = any((mp.cosh(xv) - mp.cos(xv) - mm * xv * xv) < 0 for xv in [mp.mpf(k) / 1000 for k in range(1, 3000)])
        ok = ok and found
    ratio = [(mp.cosh(xv) - mp.cos(xv)) / (xv * xv) for xv in [mp.mpf(10)**(-k) for k in range(1, 8)]]
    ok = ok and abs(ratio[-1] - 1) < mp.mpf(10)**-20 and all(r > 1 for r in ratio)
    check('E07（2）m>1 时不等式在 0 附近不成立；inf (cosh x-cos x)/x²=1 取不到，故 m≤1', ok)


GRID = np.cos(np.linspace(0, math.pi, 401))


def simplex_max(cvec, A, b):
    """单纯形法（Bland 规则）：max c·z，A z≤b，z 为自由变量，要求 b≥0（原点可行）。"""
    m, n = A.shape
    Tb = np.zeros((m + 1, 2 * n + m + 1))
    Tb[:m, :n], Tb[:m, n:2 * n] = A, -A
    Tb[:m, 2 * n:2 * n + m] = np.eye(m)
    Tb[:m, -1] = b
    Tb[m, :n], Tb[m, n:2 * n] = -cvec, cvec
    basis = list(range(2 * n, 2 * n + m))
    for _ in range(20000):
        neg = np.where(Tb[m, :-1] < -1e-11)[0]
        if len(neg) == 0:
            break
        col = neg[0]
        colv = Tb[:m, col]
        pos = np.where(colv > 1e-11)[0]
        ratios = Tb[pos, -1] / colv[pos]
        rmin = ratios.min()
        cand = pos[np.abs(ratios - rmin) <= 1e-12 * max(1, abs(rmin))]
        row = min(cand, key=lambda r: basis[r])
        Tb[row] /= Tb[row, col]
        for r in range(m + 1):
            if r != row and Tb[r, col] != 0:
                Tb[r] -= Tb[r, col] * Tb[row]
        basis[row] = col
    z = np.zeros(2 * n + m)
    for r, bv in enumerate(basis):
        z[bv] = Tb[r, -1]
    return Tb[m, -1], z[:n] - z[n:2 * n]


def lp_max(obj, n=2):
    """在 |p(x)|≤1（x 取 GRID）下最大化 obj·coef，coef=(a_n,…,a_0)。GRID 含端点 ±1。"""
    V = np.vander(GRID, n + 1)
    return simplex_max(np.array(obj, float), np.vstack([V, -V]), np.ones(2 * len(GRID)))


# ------------------------------------------------------------ E08（2015浙江卷理·T18）
XS = np.linspace(-1, 1, 2001)


def Mab(A, B):
    """[-1,1] 上 |x²+ax+b| 的最大值：端点与顶点（在区间内时）处取得。"""
    m = np.maximum(np.abs(1 + A + B), np.abs(1 - A + B))
    v = -A / 2
    return np.where(np.abs(v) <= 1, np.maximum(m, np.abs(B - A * A / 4)), m)


def e08():
    rng = np.random.default_rng(7)
    A = rng.uniform(2, 8, 200000) * rng.choice([-1, 1], 200000)
    B = rng.uniform(-30, 30, 200000)
    M = Mab(A, B)
    dense = np.max(np.abs(XS[None, :]**2 + A[:2000, None] * XS[None, :] + B[:2000, None]), axis=1)
    check('E08 M(a,b) 的顶点公式与稠密采样一致', np.allclose(dense, M[:2000], atol=1e-6))
    a2 = np.concatenate([np.full(4001, 2.0), np.full(4001, -2.0)])
    b2 = np.concatenate([np.linspace(-20, 20, 4001)] * 2)
    check('E08（1）|a|≥2 时 M(a,b)≥2（随机与 |a|=2 的网格），|a|=2 时最小值 2', M.min() >= 2 - 1e-12
          and abs(Mab(a2, b2).min() - 2) < 1e-9)
    av = np.arange(-4, 4 + 1e-9, 0.005)
    bv = np.arange(-4, 4 + 1e-9, 0.005)
    AA, BB = np.meshgrid(av, bv, indexing='ij')
    MM = Mab(AA, BB)
    S = np.abs(AA) + np.abs(BB)
    feas = MM <= 2 + 1e-12
    best = S[feas].max()
    pts = set(zip(np.round(AA[feas & (S > best - 1e-9)], 6), np.round(BB[feas & (S > best - 1e-9)], 6)))
    check('E08（2）M(a,b)≤2 时 |a|+|b| 的最大值 3，只在 (a,b)=(±2,-1) 取得', abs(best - 3) < 1e-9
          and pts == {(2.0, -1.0), (-2.0, -1.0)}, str(pts))
    check('E08 点评：min M(a,b)=1/2，在 x²-1/2 处取得', abs(MM.min() - 0.5) < 1e-9
          and abs(Mab(np.array(0.0), np.array(-0.5)) - 0.5) < 1e-12)


# ------------------------------------------------------------ E09
def e09():
    ok = True
    for n in range(1, 7):
        lead, _ = lp_max([1] + [0] * n, n=n)
        # 网格上的约束少于区间上的约束，LP 值不小于真值且随网格加密收敛
        ok = ok and 2**(n - 1) - 1e-6 <= lead <= 2**(n - 1) * (1 + 2e-3)
        for x0 in (1.2, 2.0, -1.5, 3.0):
            v, _ = lp_max(list(np.vander([x0], n + 1)[0]), n=n)
            tv = abs(float(Tnum(n, np.array(x0))))
            ok = ok and tv - 1e-6 <= v <= tv * (1 + 2e-3)
    check('E09（1）（2）LP：x^n 项系数最大为 2^{n-1}，区间外 p(x0) 最大为 |T_n(x0)|（n≤6）', ok)
    v, sol = lp_max(list(np.vander([2.0], 4)[0]), n=3)
    check('E09（3）n=3 时 p(2) 的最大值 26，由 T_3=4x³-3x 取到', abs(v - 26) < 1e-3 and np.allclose(sol, [4, 0, -3, 0], atol=1e-2)
          and T(3).subs(x, 2) == 26)


# ------------------------------------------------------------ E10（2014浙江卷理·T22（2））
def e10():
    xs = np.linspace(-1, 1, 20001)
    av = np.arange(-2, 3 + 1e-9, 0.001)
    lo, hi, feas_a = [], [], []
    for a in av:
        fv = xs**3 + 3 * np.abs(xs - a)
        M, m = fv.max(), fv.min()
        if M - m <= 4 + 1e-9:
            feas_a.append(a)
            lo.append(3 * a - 2 - m)
            hi.append(3 * a + 2 - M)
    feas_a, lo, hi = np.array(feas_a), np.array(lo), np.array(hi)
    check('E10 可行的 a 为 a≥0', abs(feas_a.min()) < 1e-9 and len(feas_a) == np.sum(av >= -1e-9))
    # 3a+b 的值集：各区间 [lo,hi] 的并，在 [-2.5,0.5] 的网格上判断
    sv = np.linspace(-2.5, 0.5, 3001)
    cover = np.array([np.any((lo <= s + 2e-3) & (s - 2e-3 <= hi)) for s in sv])
    check('E10 3a+b 的取值范围为 [-2,0]', abs(lo.min() + 2) < 1e-6 and abs(hi.max()) < 1e-6
          and np.all(cover[(sv >= -2) & (sv <= 0)]) and not np.any(cover[(sv < -2.01) | (sv > 0.01)]))
    # 直接检验端点：a=0,b=-2 与 a=1,b=-3 满足 [f+b]²≤4
    ok = np.max((xs**3 + 3 * np.abs(xs) - 2)**2) <= 4 + 1e-12 and np.max((xs**3 + 3 * np.abs(xs - 1) - 3)**2) <= 4 + 1e-12
    # 构造：s∈[-2,0]，a=(s+2)/6，b=3a-2
    for s in np.linspace(-2, 0, 41):
        a = (s + 2) / 6
        ok = ok and np.max((xs**3 + 3 * np.abs(xs - a) + 3 * a - 2)**2) <= 4 + 1e-9
    ok = ok and sp.expand(2 * T(3, x / 2) - (x**3 - 3 * x)) == 0
    ok = ok and abs(np.max(np.abs(np.linspace(-2, 2, 40001)**3 - 3 * np.linspace(-2, 2, 40001))) - 2) < 1e-12
    check('E10 端点取到、构造 a=(s+2)/6，b=3a-2 可行；x³-3x=2T_3(x/2)，[-2,2] 上最大偏差 2', ok)


# ------------------------------------------------------------ 第二种解法与解析中的关键等式
def methods():
    check('E04 解法一：8sin20°cos20°cos40°cos80°=sin160°',
          abs(8 * mp.sin(mp.pi / 9) * mp.cos(mp.pi / 9) * mp.cos(2 * mp.pi / 9) * mp.cos(4 * mp.pi / 9) - mp.sin(8 * mp.pi / 9)) < mp.mpf(10)**-45)
    s = sum(2 * mp.sin(mp.pi / 7) * mp.cos(2 * k * mp.pi / 7) for k in (1, 2, 3))
    p = mp.cos(mp.pi / 7) * mp.cos(2 * mp.pi / 7) * mp.cos(4 * mp.pi / 7)
    check('E05 解法二：裂项和 = -sin(π/7)，cos(π/7)cos(2π/7)cos(4π/7)=-1/8',
          abs(s + mp.sin(mp.pi / 7)) < mp.mpf(10)**-45 and abs(p + mp.mpf(1) / 8) < mp.mpf(10)**-45)
    S = sp.symbols('S', positive=True)
    ok = all(sp.simplify(S**n - S**-n - (S - 1 / S) * sum(S**(n - 1 - 2 * j) for j in range(n))) == 0 for n in range(1, 10))
    ok = ok and 2 * T(5).subs(x, sp.Rational(3, 2)) == 123
    seqs = [2, 3]
    for _ in range(4):
        seqs.append(3 * seqs[-1] - seqs[-2])
    check('E06 解法一：s_k 依次为 2,3,7,18,47,123；解法二 2T_5(3/2)=123；s^n-s^{-n} 的因式分解',
          ok and seqs == [2, 3, 7, 18, 47, 123])
    xv = np.linspace(-6, 6, 2001)
    check('E07：cosh x+cos x-2m=2-2m+2(sinh²(x/2)-sin²(x/2))',
          np.allclose(np.cosh(xv) + np.cos(xv), 2 + 2 * (np.sinh(xv / 2)**2 - np.sin(xv / 2)**2)))
    a, b, cc = sp.symbols('a b cc')
    F = lambda v: a * v**2 + b * v + cc
    ok = sp.expand(F(2) - (3 * F(1) - 3 * F(0) + F(-1))) == 0
    G = lambda v: v**2 + a * v + b
    ok = ok and sp.expand(a + b - (G(1) - 1)) == 0 and sp.expand(a - b - (1 - G(-1))) == 0
    ok = ok and sp.expand((x + 1)**2 - 2 - 2 * T(2, (x + 1) / 2)) == 0
    check('E08、E09 点评：a+b=f(1)-1，a-b=1-f(-1)；(x+1)²-2=2T_2((x+1)/2)；f(2)=3f(1)-3f(0)+f(-1)', ok)
    ok = True
    for nn in range(2, 6):
        lead, _ = lp_max([1] + [0] * nn, n=nn)
        ok = ok and lead >= 2**(nn - 1) - 1e-6
    v2, _ = lp_max([4, 2, 1])
    check('E09 受阻中的估计：|a|≤2，|b|≤1，|c|≤1 给出 11，而 max|p(2)|=7', abs(v2 - 7) < 1e-3 and 2 * 4 + 2 + 1 == 11 and ok)


if __name__ == '__main__':
    for fn in (conclusions, e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
