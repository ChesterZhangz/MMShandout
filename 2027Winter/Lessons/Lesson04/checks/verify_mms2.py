#!/usr/bin/env python3
"""第四课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、枚举、精确符号计算、构造满足条件的函数），
再与讲义答案比较；端点、取等与存在性单独检查。不复用讲义解答中的换元结论。
运行（在 2027Winter 目录下）：python3 Lessons/Lesson04/checks/verify_mms2.py
"""
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


E = math.e


# ---------------------------------------------------------------- E01
def e01():
    # a_n=1+(n-1)(t-1)，b_n=t^(n-1)；由数列直接计算 a_6+b_6，与 t>2 比较（t≠0）
    ok = True
    for t in np.linspace(-6, 6, 120001):
        if abs(t) < 1e-12 or abs(t - 2) < 1e-4:
            continue
        a6 = 1 + 5 * (t - 1)
        b6 = t ** 5
        if (a6 + b6 > 38) != (t > 2):
            ok = False
            print('  E01 mismatch t =', t)
            break
    edge = (1 + 5 * (2 - 1)) + 2 ** 5 == 38          # t=2 时取等，不满足 >
    T = sp.symbols('t', real=True)
    roots = sp.real_roots(sp.Poly(T ** 5 + 5 * T - 42, T))      # 唯一实根 2，左负右正
    sol = sp.Interval.open(2, sp.oo) if roots == [2] and (T ** 5 + 5 * T - 42).subs(T, 3) > 0 else None
    quartic = sp.expand((T ** 2 + T) ** 2 + 3 * (T + sp.Rational(4, 3)) ** 2 + sp.Rational(47, 3)
                        - (T ** 4 + 2 * T ** 3 + 4 * T ** 2 + 8 * T + 21)) == 0
    fac = sp.expand((T - 2) * (T ** 4 + 2 * T ** 3 + 4 * T ** 2 + 8 * T + 21) - (T ** 5 + 5 * T - 42)) == 0
    check('E01 t∈(2,+∞)', ok and edge and sol == sp.Interval.open(2, sp.oo), str(sol))
    check('E01 点评：因式分解与四次因式配方恒正', quartic and fac)


# ---------------------------------------------------------------- E02
def e02():
    # sin(2x-1)+sin x>1-3x：稠密采样与 x>1/3 比较；F'(x)>0 的下界
    ok = True
    for x in np.linspace(-20, 20, 400001):
        if abs(x - 1 / 3) < 1e-6:
            continue
        if (math.sin(2 * x - 1) + math.sin(x) > 1 - 3 * x) != (x > 1 / 3):
            ok = False
            print('  E02 mismatch x =', x)
            break
    xs = np.linspace(-60, 60, 1200001)
    fp = 2 * np.cos(2 * xs - 1) + np.cos(xs) + 3
    edge = abs(math.sin(-1 / 3) + math.sin(1 / 3)) < 1e-15
    check('E02 解集 (1/3,+∞)', ok and edge)
    check('E02 解法二：F\'(x)>0（采样最小值）', fp.min() > 0, 'min F\'=%.4g' % fp.min())


# ---------------------------------------------------------------- E03
def e03():
    # 对大量 b 数值解出 a（h 严格增，二分），检验 b<a<2b，且其余选项不成立
    h = lambda t: 3 ** t + math.log(t, 3)
    ok = True
    for b in np.concatenate([np.linspace(1e-3, 0.1, 200), np.linspace(0.1, 6, 600)]):
        c = 9 ** b + math.log(b, 3)
        lo, hi = 1e-300, 50.0
        for _ in range(300):
            mid = (lo + hi) / 2
            if h(mid) < c:
                lo = mid
            else:
                hi = mid
        a = (lo + hi) / 2
        if not (b < a < 2 * b):
            ok = False
            print('  E03 mismatch b =', b, a)
            break
    check('E03 b<a<2b（选 C），A、B、D 均不成立', ok)


# ---------------------------------------------------------------- E04
def e04():
    # 由递推式逐项数值求 a_{n+1}（二分），检验严格增 ⇔ t>0
    h = lambda x: x + 2 ** x

    def nxt(a):
        c = 2 * a + 2 ** a
        lo, hi = -200.0, 200.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if h(mid) < c:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    ok = True
    for t in np.linspace(-3, 3, 241):
        a = [t]
        for _ in range(12):
            a.append(nxt(a[-1]))
        inc = all(a[i + 1] - a[i] > 1e-12 for i in range(12))
        if abs(t) < 1e-12:
            inc_expect = False
        else:
            inc_expect = t > 0
        if inc != inc_expect:
            ok = False
            print('  E04 mismatch t =', t, a[:4])
            break
    const = abs(nxt(0.0)) < 1e-9
    check('E04 严格增 ⇔ t∈(0,+∞)（t=0 为常数列）', ok and const)


# ---------------------------------------------------------------- E05
def e05():
    xs = np.linspace(-30, 30, 600001) + 1e-5 * math.pi           # 网格避开整数点，零点不落在格点上
    ok = True
    for m in np.round(np.arange(-2, 10.0001, 0.05), 6):
        if abs(m - 4) < 1e-9:
            continue
        F = 2.0 ** xs + 2.0 ** (2 - xs) - m
        n = int(np.sum(np.sign(F[:-1]) * np.sign(F[1:]) < 0))
        if (n == 2) != (m > 4):
            ok = False
            print('  E05 mismatch m =', m, n)
    # m=4：最小值 0 只在 x=1 处取到，只有一个零点
    F4 = 2.0 ** xs + 2.0 ** (2 - xs) - 4
    one = abs(F4.min()) < 1e-8 and abs(xs[F4.argmin()] - 1) < 1e-3 and np.sum(F4 < 1e-8) < 50
    check('E05 m∈(4,+∞)（m=4 时只有一个零点）', ok and one)


# ---------------------------------------------------------------- E06
def e06():
    # f(x)=x^2+a cos x+a^2-12：在一列 a 上数零点（变号与切点），只有 a=-4 恰有一个零点
    xs = np.linspace(-40, 40, 800001)
    found = []
    for a in [x / 4 for x in range(-40, 41)] + [3.0, -4.0]:
        f = xs ** 2 + a * np.cos(xs) + a * a - 12
        sign = np.sum(np.sign(f[:-1]) * np.sign(f[1:]) < 0)
        zero_touch = np.sum(np.abs(f) < 1e-9)
        if f.min() > 1e-9:
            n = 0
        else:
            n = sign + (1 if (f.min() > -1e-9 and sign == 0) else 0)
        if n == 1:
            found.append(a)
    a3 = (math.pi ** 2 / 4 - 3 < 0) and (math.pi ** 2 - 6 > 0)
    check('E06 恰有一个零点 ⇔ a=-4', sorted(set(found)) == [-4.0], str(sorted(set(found))))
    check('E06 a=3 时 f(π/2)<0<f(π)', a3)


# ---------------------------------------------------------------- E07
def e07():
    check('E07(1) sin(4π/3)≠sin(π/3)，π/3∉M_π', abs(math.sin(4 * math.pi / 3) - math.sin(math.pi / 3)) > 1)
    X = sp.symbols('x', real=True)

    def nonempty(a):
        # 按 x、x+a 所在的段穷举四种组合，精确求解后检查所在段
        pieces = [(X + 2, lambda v: v < 0), (sp.sqrt(X), lambda v: v >= 0)]
        for e1, c1 in pieces:            # f(x)
            for e2, c2 in pieces:        # f(x+a)
                eq = sp.Eq(e2.subs(X, X + a), e1)
                try:
                    sols = sp.solve(eq, X)
                except NotImplementedError:
                    sols = []
                for s in sols:
                    if s.is_real and c1(s) and c2(s + a) and sp.simplify(e2.subs(X, s + a) - e1.subs(X, s)) == 0:
                        return True
        return False
    ok = True
    for k in range(1, 141):
        a = sp.Rational(k, 20)                 # a∈(0,7]
        if nonempty(a) != (sp.Rational(7, 4) <= a < 4):
            ok = False
            print('  E07 mismatch a =', a)
    edges = nonempty(sp.Rational(7, 4)) and not nonempty(sp.Integer(4)) \
        and nonempty(4 - sp.Rational(1, 1000)) and not nonempty(sp.Rational(7, 4) - sp.Rational(1, 1000))
    check('E07(2) a∈[7/4,4)（a=7/4 可取，a=4 不可取）', ok and edges)


# ---------------------------------------------------------------- E08
def e08():
    xs = np.linspace(-40, 40, 800001)
    res = {}
    for name, a in [('A', .5), ('B', 1.0), ('C', 1.5), ('D', 2.0)]:
        f = (xs + 2) / (np.exp(xs) + a)
        res[name] = f.max()
    ok = abs(res['B'] - 1) < 1e-9 and all(abs(res[k] - 1) > 1e-3 for k in 'ACD')
    f0 = (xs + 2) * np.exp(-xs)
    m0 = f0[(xs > -10) & (xs < 10)].max()
    neg = ((xs + 2) / (np.exp(xs) - .5))[xs < -5].max() > 30     # a<0 时 x→-∞ 处无界
    check('E08 a=1（选 B）', ok, str({k: round(v, 6) for k, v in res.items()}))
    check('E08 点评：a=0 时最大值为 e，a<0 时无最大值', abs(m0 - E) < 1e-6 and neg)


# ---------------------------------------------------------------- E09
def e09():
    A, B, x = sp.symbols('a b x', real=True)
    f = x ** 2 + (A ** 2 + B ** 2 - 1) * x + A ** 2 + 2 * A * B - B ** 2
    even = sp.expand(f.subs(x, -x) - f) == sp.expand(-2 * (A ** 2 + B ** 2 - 1) * x)
    th = np.linspace(0, 2 * np.pi, 2000001)
    a, b = np.cos(th), np.sin(th)
    val = a ** 2 - b ** 2 + 2 * a * b
    check('E09 偶函数 ⇔ a²+b²=1；f(0) 的最大值 √2', even and abs(val.max() - math.sqrt(2)) < 1e-9
          and abs(th[val.argmax()] - math.pi / 8) < 1e-5)


# ---------------------------------------------------------------- E10
def e10():
    x1 = np.linspace(0, 50, 500001)
    x2 = -np.logspace(-6, 4, 500001)
    v = np.concatenate([x1 ** 2 - x1, x2 + 1 / x2])
    gap = not np.any((v > -2 + 1e-9) & (v < -0.25 - 1e-9))
    ok1 = gap and abs((x1 ** 2 - x1).min() + 0.25) < 1e-9 and abs((x2 + 1 / x2).max() + 2) < 1e-6
    check('E10(1) 值域 (-∞,-2]∪[-1/4,+∞)', ok1)
    ph = np.linspace(1e-7, math.pi / 4 - 1e-7, 400001)
    s, c = np.sin(ph), np.cos(ph)
    ok2 = True
    for a in np.round(np.arange(0.5, 2.0001, 0.005), 6):
        if min(abs(a - 1), abs(a - math.sqrt(2))) < 3e-3:
            continue
        D = (s ** 2 - a * s) - (c ** 2 - a * c)          # 两个自变量都在 [0,+∞) 段
        exist = bool(np.any(np.sign(D[:-1]) * np.sign(D[1:]) < 0)) or bool(np.any(D == 0))
        if exist != (1 < a < math.sqrt(2)):
            ok2 = False
            print('  E10 mismatch a =', a)
    # 端点：a=1、a=√2 时 D 在开区间内同号（不为零）
    ph2 = np.linspace(1e-4, math.pi / 4 - 1e-4, 200001)
    s2, c2 = np.sin(ph2), np.cos(ph2)
    D1 = (s2 ** 2 - s2) - (c2 ** 2 - c2)
    D2 = (s2 ** 2 - math.sqrt(2) * s2) - (c2 ** 2 - math.sqrt(2) * c2)
    e1 = bool(np.all(D1 < 0) or np.all(D1 > 0))
    e2 = bool(np.all(D2 < 0) or np.all(D2 > 0))
    check('E10(2) a∈(1,√2)，端点取不到', ok2 and e1 and e2)


# ---------------------------------------------------------------- E11
def e11():
    Bv = math.acos(0.75)
    As = np.linspace(1e-6, math.pi - Bv - 1e-6, 2000001)
    Cs = math.pi - Bv - As
    G = np.cos(As + Cs) ** 2 + np.sin(As) * np.sin(Cs) - 1
    idx = np.where(np.sign(G[:-1]) * np.sign(G[1:]) < 0)[0]
    sols = [As[i] for i in idx]
    ok = len(sols) == 2
    per = []
    for A in sols:
        C = math.pi - Bv - A
        obtuse = max(A, C) > math.pi / 2
        ok = ok and obtuse
        # 由正弦定理取 a=sinA，再按面积缩放
        a, b, c = math.sin(A), math.sin(Bv), math.sin(C)
        S = 0.5 * a * c * math.sin(Bv)
        k = math.sqrt((math.sqrt(7) / 4) / S)
        per.append(k * (a + b + c))
    ok = ok and all(abs(p - (3 + math.sqrt(2))) < 1e-5 for p in per)
    cosC = (1 + 2 - 4) / (2 * math.sqrt(2))
    check('E11 两个解均为钝角三角形，周长 3+√2', ok, str([round(p, 6) for p in per]))
    check('E11 c=2a 时 cosC=-√2/4', abs(cosC + math.sqrt(2) / 4) < 1e-12)


# ---------------------------------------------------------------- E12
def e12():
    a2, b2, X, Y = sp.symbols('a2 b2 X Y', positive=True)
    # 四个焦点共圆：圆心为原点，c1^2=a2-1 与 c2^2=(b2+2)-b2 相等
    A2 = sp.solve(sp.Eq(a2 - 1, (b2 + 2) - b2), a2)[0]
    sol = sp.solve([sp.Eq(X / A2 + Y, 1), sp.Eq(Y / (b2 + 2) + X / b2, 1)], [X, Y], dict=True)[0]
    B2 = sp.solve(sp.Eq(sol[X] + sol[Y], 2), b2)
    ok = A2 == 3 and B2 == [sp.sqrt(3)]
    # 数值检验：b²=√3 时两椭圆的交点与四个焦点都在 x²+y²=2 上
    bb = math.sqrt(3)
    M = np.array([[1 / 3, 1], [1 / bb, 1 / (bb + 2)]])
    XY = np.linalg.solve(M, [1, 1])
    pts = [(sx * math.sqrt(XY[0]), sy * math.sqrt(XY[1])) for sx in (1, -1) for sy in (1, -1)]
    pts += [(math.sqrt(2), 0), (-math.sqrt(2), 0), (0, math.sqrt(2)), (0, -math.sqrt(2))]
    on = all(abs(px * px + py * py - 2) < 1e-12 for px, py in pts)
    check('E12 b²=√3（a²=3，八点在 x²+y²=2 上）', ok and on, str(B2))


# ---------------------------------------------------------------- E13
def e13():
    # 以 M(m,0)、N(0,n) 为变量：A 关于 MN 的对称点 E 须在 DC 上（y=360，0≤x≤600）
    best = (1e18, None)
    for m in np.linspace(1, 600, 60000):
        # 直线 x/m+y/n=1，A 的对称点 E=2·(m n²,m² n)/(m²+n²)；E_y=360 关于 n 单调，二分求 n
        def ey(n):
            return 2 * m * m * n / (m * m + n * n)
        # E_y 在 (0, min(m,360)] 上严格增（n=m 时取最大值 m），右端仍小于 360 时无解
        top = min(m, 360.0)
        if ey(top) < 360:
            continue
        lo, hi = 1e-9, top
        for _ in range(80):
            mid = (lo + hi) / 2
            if ey(mid) < 360:
                lo = mid
            else:
                hi = mid
        n = hi
        ex = 2 * m * n * n / (m * m + n * n)
        if 0 <= ex <= 600 and n <= 360:
            L = math.hypot(m, n)
            if L < best[0]:
                best = (L, (m, n, ex))
    L = best[0]
    check('E13 MN 的最小值 270√3≈467.65，保留整数为 468', abs(L - 270 * math.sqrt(3)) < 1e-2 and round(L) == 468,
          '%.4f at m,n,E_x=%s' % (L, tuple(round(v, 2) for v in best[1])))


# ---------------------------------------------------------------- E14
def e14():
    ok = True
    for k in range(-300, 601):
        d = Fr(k, 600)
        S = [Fr(n * (n - 1), 2) * d for n in range(1, 400)]
        cnt = sum(1 for s in S if 0 < s < 1)
        if (cnt >= 2) != (0 < d < Fr(1, 3)):
            ok = False
            print('  E14 mismatch d =', d, cnt)
    check('E14 d∈(0,1/3)（d=1/3 时只有 S_2 属于 (0,1)）', ok)


# ---------------------------------------------------------------- E15
def e15():
    # 在满足 2a1+3a11=20 的大量 (a1,d) 上计算 S13
    ok = True
    for d in np.linspace(-5, 5, 1001):
        a1 = (20 - 30 * d) / 5
        S13 = sum(a1 + k * d for k in range(13))
        if abs(2 * a1 + 3 * (a1 + 10 * d) - 20) > 1e-9 or abs(S13 - 52) > 1e-8:
            ok = False
            print('  E15 mismatch', a1, d, S13)
            break
    check('E15 S_13=52（1001 个满足条件的数列）', ok)


# ---------------------------------------------------------------- E16
def e16():
    rng = np.random.default_rng(16)
    ok = True
    cnt = 0
    while cnt < 3000:
        a1 = Fr(int(rng.integers(-400, 401)), int(rng.integers(1, 20)))
        dd = Fr(int(rng.integers(-60, 61)), int(rng.integers(1, 20)))
        S = lambda n: n * a1 + Fr(n * (n - 1), 2) * dd
        if (S(8) - S(7)) * (S(9) - S(7)) >= 0:
            continue
        cnt += 1
        ms = [m for m in range(1, 2000) if S(m) * S(m + 1) < 0]
        if ms != [15]:
            ok = False
            print('  E16 mismatch', a1, dd, ms[:5])
            break
    a1, d = sp.symbols('a1 d')
    S = lambda n: n * a1 + sp.Rational(n * (n - 1), 2) * d
    a = lambda n: a1 + (n - 1) * d
    prop = sp.expand(S(15) - 15 * a(8)) == 0 and sp.expand(S(16) - 8 * (a(8) + a(9))) == 0
    check('E16 m=15（3000 个满足条件的数列，m 唯一）', ok)
    check('E16 S_15=15a_8，S_16=8(a_8+a_9)', prop)
    # 思路中的反例：a_8=1，d=-3 满足条件，但 S_8=92、S_9=90 同号（m=8 是误答）
    d0 = -3
    a10 = 1 - 7 * d0
    S0 = lambda n: n * a10 + n * (n - 1) // 2 * d0
    a0 = lambda n: a10 + (n - 1) * d0
    check('E16 思路反例：a_8(a_8+a_9)<0 而 S_8=92，S_9=90',
          a0(8) * (a0(8) + a0(9)) < 0 and S0(8) == 92 and S0(9) == 90)
    # E07 思路：平方后的方程 x^2+3x+4-a=0
    x, aa = sp.symbols('x a')
    check('E07 思路：(x+2)^2-(x+a)=x^2+3x+4-a',
          sp.expand((x + 2) ** 2 - (x + aa) - (x ** 2 + 3 * x + 4 - aa)) == 0)


def main():
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, e15, e16):
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print('\n%d checks, %d failed' % (len(RESULTS), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
