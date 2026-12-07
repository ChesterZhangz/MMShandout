#!/usr/bin/env python3
"""第六课 分类讨论思想（MMS2）例题答案的独立验算。

每个检查从题目条件出发（枚举、稠密采样、精确符号计算），再与讲义答案比较，
含端点、取等与存在性。运行（在 2027Winter 目录下）：
    python3 Lessons/Lesson06/checks/verify_mms2.py
"""
import itertools
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01
def e01():
    # √(x+3) > x+1 的解集：精确求解与稠密采样
    X = sp.symbols('X', real=True)
    sol = sp.solveset(sp.sqrt(X + 3) > X + 1, X, sp.S.Reals)
    xs = np.linspace(-3, 6, 900001)
    lhs = np.sqrt(xs + 3) > xs + 1
    rhs = xs < 1
    near = np.abs(xs - 1) < 1e-6
    ok = np.all((lhs == rhs) | near)
    lost = sp.solveset(X + 3 > (X + 1)**2, X, sp.S.Reals)
    check('E01 解集 [-3,1)', sol == sp.Interval.Ropen(-3, 1) and bool(ok))
    check('E01 点评：直接平方得 (-2,1)，丢失 [-3,-2]', lost == sp.Interval.open(-2, 1))


# ---------------------------------------------------------------- E02
def e02():
    # f(x)=2sin(ax+θ)，a∈Z，0≤θ<2π，偶函数，在 (0,π/3) 上严格增；求 θ 与 f(2π/3)
    xs = np.linspace(-3, 3, 601)
    inc = np.linspace(1e-4, math.pi / 3 - 1e-4, 4001)
    thetas = sorted(set([k * math.pi / 360 for k in range(720)]))
    found = set()
    for a in range(-12, 13):
        for th in thetas:
            even = np.allclose(2 * np.sin(a * xs + th), 2 * np.sin(-a * xs + th), atol=1e-9)
            if not even:
                continue
            vals = 2 * np.sin(a * inc + th)
            if np.all(np.diff(vals) > 0):
                found.add((round(th / math.pi, 6), round(2 * math.sin(a * 2 * math.pi / 3 + th), 6), abs(a)))
    thetas_ok = {t for t, _, _ in found}
    values = {v for _, v, _ in found}
    absa = {a for _, _, a in found}
    check('E02 θ=3π/2，|a|∈{1,2,3}，f(2π/3)∈{1,-2}',
          thetas_ok == {1.5} and values == {1.0, -2.0} and absa == {1, 2, 3}, str(sorted(found)))


# ---------------------------------------------------------------- E03
def e03():
    # 椭圆 x²/a²+y²/b²=1 的四个顶点与两个焦点中取三个点，|AB|=5，|BC|=√14，|AC|=3
    a, b = sp.symbols('a b', positive=True)
    sols = set()
    for major in ('x', 'y'):
        if major == 'x':
            c = sp.sqrt(a**2 - b**2)
            pts = [(a, 0), (-a, 0), (0, b), (0, -b), (c, 0), (-c, 0)]
        else:
            c = sp.sqrt(b**2 - a**2)
            pts = [(a, 0), (-a, 0), (0, b), (0, -b), (0, c), (0, -c)]
        for P, Q, R in itertools.permutations(range(6), 3):
            A, B, C = pts[P], pts[Q], pts[R]
            d = lambda U, V: (U[0] - V[0])**2 + (U[1] - V[1])**2
            eqs = [sp.expand(d(A, B) - 25), sp.expand(d(B, C) - 14), sp.expand(d(A, C) - 9)]
            try:
                res = sp.solve(eqs, [a, b], dict=True)
            except Exception:
                res = []
            for s in res:
                av, bv = s[a], s[b]
                if not (av.is_real and bv.is_real and av > 0 and bv > 0 and av != bv):
                    continue
                if major == 'x' and not av > bv:
                    continue
                if major == 'y' and not bv > av:
                    continue
                if all(sp.simplify(e.subs({a: av, b: bv})) == 0 for e in eqs):
                    big, small = (av, bv) if av > bv else (bv, av)
                    sols.add(sp.nsimplify(sp.sqrt(big**2 - small**2) / big))
    check('E03 离心率唯一为 2/3', sols == {sp.Rational(2, 3)}, str(sols))


# ---------------------------------------------------------------- E04
def e04():
    # (1) f(x)=log3(x+a)+log3(6-x) 为偶函数 ⇔ a=6
    xs = np.linspace(-5.9, 5.9, 1181)
    ok1 = True
    for k in range(-100, 201):
        av = k / 10
        lo, hi = -av, 6.0
        if lo >= hi:
            continue
        sym = abs(lo + hi) < 1e-12
        if sym:
            inside = xs[(xs > lo) & (xs < hi)]
            even = np.allclose(np.log(inside + av) + np.log(6 - inside), np.log(-inside + av) + np.log(6 + inside))
        else:
            even = False                      # 定义域不关于原点对称
        if even != (abs(av - 6) < 1e-12):
            ok1 = False
    check('E04(1) 偶函数 ⇔ a=6', ok1)
    # (2) a>-3 且 a≠0，解 f(x)≤f(6-x)
    ok2 = True
    for k in range(-299, 801):
        av = k / 100
        if av == 0:
            continue
        lo, hi = max(0.0, -av), min(6.0, 6.0 + av)
        x = np.linspace(lo, hi, 6001)[1:-1]
        lhs = np.log(x + av) + np.log(6 - x)
        rhs = np.log(6 - x + av) + np.log(x)
        sol = lhs <= rhs + 1e-12
        if av > 0:
            expect = x >= 3 - 1e-12
            if not (abs(lo) < 1e-12 and abs(hi - 6) < 1e-12):
                ok2 = False
        else:
            expect = x <= 3 + 1e-12
            if not (abs(lo + av) < 1e-12 and abs(hi - 6 - av) < 1e-12):
                ok2 = False
        if not np.array_equal(sol, expect):
            ok2 = False; print('  E04(2) mismatch a =', av)
    check('E04(2) a>0：[3,6)；-3<a<0：(-a,3]', ok2)


# ---------------------------------------------------------------- E05
def e05():
    # 等比数列 S3、S9、S6 成等差数列，求 q（a1=1 不失一般性；q=1 单独检验）
    q = sp.symbols('q', real=True)
    S = lambda n: sum(q**k for k in range(n))
    sols = [r for r in sp.real_roots(sp.Poly(sp.expand(2 * S(9) - S(3) - S(6)), q)) if r != 0]  # 公比不为 0
    q1 = (2 * 9 - 3 - 6) != 0   # q=1 时 2S9-S3-S6=9a1≠0
    target = -sp.root(4, 3) / 2
    check('E05 q=-∛4/2（唯一实根），q=1 不满足',
          q1 and len(sols) == 1 and abs(complex(sols[0]) - complex(target)) < 1e-12
          and sp.simplify(target**3 + sp.Rational(1, 2)) == 0)
    # 解法一中 t=q³ 满足 (t-1)(2t+1)=0，t=1 对应 q=1 舍去
    t = sp.symbols('t')
    check('E05 解法一：2t²-t-1=0 的根为 1 与 -1/2', set(sp.solve(2 * t**2 - t - 1, t)) == {1, sp.Rational(-1, 2)})


# ---------------------------------------------------------------- E06
def e06():
    # a_k=3(3√3)^(k-1)，log3 a_k=1+3(k-1)/2；交错和大于 18 的最小 n
    c = [1 + Fr(3, 2) * (k - 1) for k in range(1, 61)]
    T = []
    s = Fr(0)
    for k, ck in enumerate(c, start=1):
        s += ck if k % 2 == 1 else -ck
        T.append(s)
    n_min = next(n for n, t in enumerate(T, start=1) if t > 18)
    # 对数值：用对数恒等式独立计算 log3 a_k
    num = [math.log(3 * (3 * math.sqrt(3))**(k - 1), 3) for k in range(1, 31)]
    ok = all(abs(num[k] - float(c[k])) < 1e-9 for k in range(30))
    even_neg = all(T[n - 1] < 0 for n in range(2, 61, 2))
    check('E06 最小 n=25（偶数项和恒负，T_23=17.5，T_25=19）',
          n_min == 25 and ok and even_neg and T[22] == Fr(35, 2) and T[24] == 19)


# ---------------------------------------------------------------- E07
def e07():
    # a_n = 2n-1（n 奇），2^n（n 偶）
    a = lambda n: 2 * n - 1 if n % 2 else 2**n
    S = [0]
    for n in range(1, 60):
        S.append(S[-1] + a(n))
    f2 = lambda n: 2 * n * n - n + Fr(4**(n + 1) - 4, 3)
    f1 = lambda n: 2 * n * n - n + Fr(4**n - 4, 3)
    check('E07(1) S_2n = 2n²-n+(4^(n+1)-4)/3', all(S[2 * n] == f2(n) for n in range(1, 29)))
    check('E07(2) S_(2n-1) = 2n²-n+(4^n-4)/3', all(S[2 * n - 1] == f1(n) for n in range(1, 29)))
    m = next(k for k in range(1, 60) if S[k] > 1000)
    check('E07(2) 最小 m=10（S_9=385，S_10=1409，S_11=1430）',
          m == 10 and S[9] == 385 and S[10] == 1409 and S[11] == 1430 and S[8] == 368)


# ---------------------------------------------------------------- E08
def e08():
    # v_k 模长 k，方向角 90k°；|S_n|=√85 的 n
    x = y = 0
    hits = []
    for k in range(1, 400):
        dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][k % 4]
        x += k * dx; y += k * dy
        if x * x + y * y == 85:
            hits.append(k)
    check('E08 n=13', hits == [13], str(hits))


# ---------------------------------------------------------------- E09
def e09():
    a = sp.symbols('a', positive=True)
    av = sp.solve(sp.Eq((a**2 + 12) / a**2, 4), a)
    x, y = sp.symbols('x y', positive=True)
    hyp = x**2 / 4 - y**2 / 12 - 1
    A, F2 = (-2, 0), (4, 0)
    d2 = lambda P, Q: (P[0] - Q[0])**2 + (P[1] - Q[1])**2
    P = (x, y)
    sols = set()
    for eq in (d2(P, A) - d2(P, F2), d2(P, F2) - 36, d2(P, A) - 36):
        for s in sp.solve([hyp, eq], [x, y], dict=True):
            if s[x].is_real and s[y].is_real and s[x] > 0 and s[y] > 0:
                sols.add((sp.nsimplify(s[x]), sp.radsimp(s[y])))
    target = {(sp.Integer(4), sp.Integer(6)),
              ((3 * sp.sqrt(5) - 1) / 2, 3 * sp.sqrt((5 - sp.sqrt(5)) / 2))}
    ok = av == [2] and len(sols) == 2 and all(any(abs(sp.N(s[0] - t[0])) < 1e-12 and abs(sp.N(s[1] - t[1])) < 1e-12
                                                   for t in target) for s in sols)
    check('E09 a=2，P(4,6) 或 ((3√5-1)/2, 3√((5-√5)/2))', ok, str(sols))


# ---------------------------------------------------------------- E10
def e10():
    # x²/2-y²/2=1，过 M(m,0)（m>0）且不垂直于 x 轴的直线交 Γ 于 A、B，A′ 为 A 关于 y 轴的对称点
    # 存在 l 使 F1A′·F2B=0 ⇔ m∈(4/3,2)∪(2,+∞)
    def exists(m):
        # 斜率为 0：A、B 为 (±√2,0)
        r2 = math.sqrt(2)
        for (xa, ya), (xb, yb) in (((r2, 0), (-r2, 0)), ((-r2, 0), (r2, 0))):
            if abs((-xa + 2) * (xb - 2) + ya * yb) < 1e-12:
                return True
        # x=ny+m，n≠0（不垂直于 x 轴），稠密扫描 n 并在变号处细化
        def g(n):
            A2, B1, C0 = n * n - 1, 2 * m * n, m * m - 2
            if abs(A2) < 1e-12:
                return None
            D = B1 * B1 - 4 * A2 * C0
            if D <= 1e-12:
                return None
            y1 = (-B1 + math.sqrt(D)) / (2 * A2); y2 = (-B1 - math.sqrt(D)) / (2 * A2)
            x1, x2 = n * y1 + m, n * y2 + m
            return (-x1 + 2) * (x2 - 2) + y1 * y2
        ns = np.linspace(-30, 30, 60001)
        prev = None
        for n in ns:
            if abs(n) < 1e-9:
                prev = None; continue
            v = g(n)
            if v is None:
                prev = None; continue
            if abs(v) < 1e-12 or (prev is not None and prev[1] * v < 0):
                return True
            prev = (n, v)
        return False
    ok = True
    for k in range(1, 401):
        mv = k / 80
        if min(abs(mv - 4 / 3), abs(mv - 2), abs(mv - 1)) < 0.02:
            continue
        if exists(mv) != ((4 / 3 < mv < 2) or mv > 2):
            ok = False; print('  E10 mismatch m =', mv)
    # 端点：m=2 时 n²=(m-1)²=1，直线平行于渐近线；m=4/3 时 Δ=0
    n, m = sp.symbols('n m', real=True)
    y1, y2 = sp.symbols('y1 y2')
    dot = (-(n * y1 + m) + 2) * ((n * y2 + m) - 2) + y1 * y2
    dot = sp.expand(dot)
    s1, s2 = -2 * m * n / (n**2 - 1), (m**2 - 2) / (n**2 - 1)
    # dot 为 y1、y2 的对称式：以 e1=y1+y2，e2=y1y2 表示
    e1, e2 = sp.symbols('e1 e2')
    dot_sym = sp.expand((1 - n**2) * e2 - n * (m - 2) * e1 - (m - 2)**2)
    same = sp.expand(dot - dot_sym.subs({e1: y1 + y2, e2: y1 * y2})) == 0
    nsq = sp.solve(sp.Eq(sp.numer(sp.together(dot_sym.subs({e1: s1, e2: s2}))), 0), n**2)
    ok_n = any(sp.simplify(v - (m - 1)**2) == 0 for v in (nsq if isinstance(nsq, list) else [nsq]))
    check('E10 m∈(4/3,2)∪(2,+∞)（n²=(m-1)²，Δ>0⇔3m²-4m>0）', ok and same and ok_n, str(nsq))


# ---------------------------------------------------------------- E11
def e11():
    vals = [5, 7, 8, 10, 11, 20]
    cnt = sum(1 for t in itertools.product(vals, repeat=3) if t[0] <= t[1] <= t[2])
    by_equal = {1: 0, 2: 0, 3: 0}
    for t in itertools.product(vals, repeat=3):
        if t[0] <= t[1] <= t[2]:
            by_equal[len(set(t))] += 1
    check('E11 共 56 种（互异 20，恰两个相等 30，全相等 6）',
          cnt == 56 and by_equal == {3: 20, 2: 30, 1: 6})


# ---------------------------------------------------------------- E12
def e12():
    good = tot = 0
    by_d = {}
    for x, y in itertools.permutations(range(1, 10), 2):
        tot += 1
        area = Fr(abs(x * x - y * y), 2)     # (x,y)×(y,x) 的叉积的绝对值的一半
        if area <= 10:
            good += 1
            by_d[abs(x - y)] = by_d.get(abs(x - y), 0) + 1
    check('E12 概率 13/36（按 |x-y| 分类：1→8，2→4，3→1 对）',
          Fr(good, tot) == Fr(13, 36) and by_d == {1: 16, 2: 8, 3: 2})


# ---------------------------------------------------------------- E13
def e13():
    p = {'B': Fr(4, 12), 'C': Fr(5, 10), 'D': Fr(12, 15)}
    res = {}
    for order in itertools.permutations('BCD'):
        tot = Fr(0)
        for w in itertools.product([1, 0], repeat=3):
            pr = Fr(1)
            for o, r in zip(order, w):
                pr *= p[o] if r else 1 - p[o]
            if w in ((1, 1, 0), (0, 1, 1)):
                tot += pr
        res[''.join(order)] = tot
    best = max(res.values())
    arg = sorted(k for k, v in res.items() if v == best)
    # “至少连胜两场”的理解下最优顺序相同
    res2 = {}
    for order in itertools.permutations('BCD'):
        tot = Fr(0)
        for w in itertools.product([1, 0], repeat=3):
            pr = Fr(1)
            for o, r in zip(order, w):
                pr *= p[o] if r else 1 - p[o]
            if (w[0] and w[1]) or (w[1] and w[2]):
                tot += pr
        res2[''.join(order)] = tot
    arg2 = sorted(k for k, v in res2.items() if v == max(res2.values()))
    check('E13 顺序 BDC 或 CDB，概率 2/5', best == Fr(2, 5) and arg == ['BDC', 'CDB'] and arg2 == ['BDC', 'CDB'],
          str({k: str(v) for k, v in res.items()}))


# ---------------------------------------------------------------- methods
def methods():
    # E06 解法二：配对后相邻两项之差恒为 -3/2
    c = [1 + Fr(3, 2) * (k - 1) for k in range(1, 61)]
    check('E06 相邻两项 c_(2j-1)-c_(2j)=-3/2', all(c[2 * j] - c[2 * j + 1] == Fr(-3, 2) for j in range(30)))
    # E08 解法：P_(4j)=(2j,-2j)，P_(4j+1)=(2j,2j+1) 等
    x0 = y0 = 0
    ok = True
    for k in range(1, 200):
        dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][k % 4]
        x0 += k * dx; y0 += k * dy
        j, r = divmod(k, 4)
        exp = {0: (2 * j, -2 * j), 1: (2 * j, 2 * j + 1), 2: (-2 * j - 2, 2 * j + 1), 3: (-2 * j - 2, -2 * j - 2)}[r]
        if (x0, y0) != exp:
            ok = False
    check('E08 按 n 除以 4 的余数写出 S_n 的坐标', ok)
    # E11 解法二：不减三元组与 {S(1),S(2)+1,S(3)+2} 一一对应，C(8,3)=56
    vals = [5, 7, 8, 10, 11, 20]
    idx = {v: i for i, v in enumerate(vals)}
    imgs = {(idx[a], idx[b] + 1, idx[c] + 2) for a, b, c in itertools.product(vals, repeat=3) if a <= b <= c}
    check('E11 解法二：化为 8 个元素中取 3 个的组合，C(8,3)=56',
          len(imgs) == 56 == math.comb(8, 3) and all(i < j < k for i, j, k in imgs))
    # E13 化简：P=p_Y(p_X+p_Z-2p_Xp_Z)，只与第二位出场者有关
    p = {'B': Fr(1, 3), 'C': Fr(1, 2), 'D': Fr(4, 5)}
    vals15 = {}
    for X, Y, Z in itertools.permutations('BCD'):
        vals15[X + Y + Z] = p[Y] * (p[X] + p[Z] - 2 * p[X] * p[Z])
    check('E13 按第二位出场者分类：B→1/6，C→3/10，D→2/5',
          vals15['CBD'] == vals15['DBC'] == Fr(1, 6) and vals15['BCD'] == vals15['DCB'] == Fr(3, 10)
          and vals15['BDC'] == vals15['CDB'] == Fr(2, 5))
    # 图形坐标：E10 图 m=3，n=2 时两交点与数量积为 0
    m, n = 3, 2
    A2, B1, C0 = n * n - 1, 2 * m * n, m * m - 2
    D = B1 * B1 - 4 * A2 * C0
    ys = [(-B1 + math.sqrt(D)) / (2 * A2), (-B1 - math.sqrt(D)) / (2 * A2)]
    pts = [(n * yy + m, yy) for yy in ys]
    (x1, y1), (x2, y2) = pts
    check('E10 图：m=3，x=2y+3，交点约 (%.3f,%.3f)、(%.3f,%.3f)，数量积为 0' % (x1, y1, x2, y2),
          abs((-x1 + 2) * (x2 - 2) + y1 * y2) < 1e-9 and all(abs(xx * xx / 2 - yy * yy / 2 - 1) < 1e-9 for xx, yy in pts))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
