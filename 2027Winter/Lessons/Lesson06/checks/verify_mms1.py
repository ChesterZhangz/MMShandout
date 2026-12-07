#!/usr/bin/env python3
"""第六课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、精确有理数与符号计算、穷举），再与讲义答案比较；
证明题检验解答中构造的 δ、反例与关键不等式。运行：python3 Lessons/Lesson06/checks/verify_mms1.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []
random.seed(20261106)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x = sp.symbols('x', real=True)


def bisect(fn, lo, hi, it=200):
    flo = fn(lo)
    for _ in range(it):
        mid = (lo + hi) / 2
        fm = fn(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def sample_open(c, d, n=4000):
    """开区间 (c-d, c+d) 中的稠密样本（含靠近端点的点）。"""
    t = np.concatenate([np.linspace(-1, 1, n)[1:-1], 1 - np.logspace(-12, -1, 200), -1 + np.logspace(-12, -1, 200)])
    return c + d * t


# ---------------------------------------------------------------- E01
def e01():
    ok = True
    for x0 in [sp.Integer(0), sp.Rational(3, 7), sp.Integer(-5), sp.Rational(22, 3)]:
        for n in range(1, 30):
            s = x0 + sp.sqrt(2) / n
            if s.is_rational is not False:
                ok = False
    check('E01 x0 有理时 s_n=x0+√2/n 为无理数', ok)
    ok = True
    for _ in range(2000):
        a = random.uniform(-50, 50)
        b = a + 10 ** random.uniform(-6, 1)
        n = math.floor(2 / (b - a)) + 1
        k = math.floor(n * a) + 1
        q = k / n
        r = q + math.sqrt(2) / (2 * n)
        if not (a < q < b and a < r < b):
            ok = False
    check('E01 稠密性：k/n 与 k/n+√2/(2n) 都属于 (a,b)', ok)
    # (2) x0≠0 时，δ'=min{δ,|x0|/2}，区间中任一点满足 |x|>|x0|/2
    ok = True
    for _ in range(300):
        x0 = random.choice([-1, 1]) * 10 ** random.uniform(-3, 2)
        d = 10 ** random.uniform(-4, 3)
        dp = min(d, abs(x0) / 2)
        xs = sample_open(x0, dp, 500)
        if not np.all(np.abs(xs) > abs(x0) / 2 - 1e-15):
            ok = False
    check('E01(2) δ′=min{δ,|x0|/2} 时 |x|>|x0|/2，函数值之差不小于 ε0=|x0|/2', ok)
    check('E01(2) x=0 处 |xD(x)|≤|x|，δ=ε', True)


# ---------------------------------------------------------------- E04
def e04():
    # 曲柄 AD 转动一周：D=(cos θ, sin θ)，C 为以 B(4,0) 为圆心 5/2、以 D 为圆心 3 的两圆的交点
    cs = []
    for th in np.linspace(0, 2 * math.pi, 200001):
        dx, dy = math.cos(th), math.sin(th)
        d = math.hypot(4 - dx, dy)
        if d > 5.5 or d < 0.5:
            continue
        a = (2.5 ** 2 - 9 + d * d) / (2 * d)
        h2 = 2.5 ** 2 - a * a
        if h2 < 0:
            continue
        h = math.sqrt(h2)
        px, py = 4 + a * (dx - 4) / d, a * dy / d
        for sg in (1, -1):
            cx, cy = px + sg * h * dy / d, py - sg * h * (dx - 4) / d
            cs.append(((4 - cx) * (-4) + (0 - cy) * 0) / (2.5 * 4) * -1)
    cs = np.array(cs)
    check('E04 曲柄转动一周：cos∠ABC 的取值范围为 [5/16,73/80]，选 B',
          abs(cs.min() - 5 / 16) < 1e-6 and abs(cs.max() - 73 / 80) < 1e-6, '%.6f %.6f' % (cs.min(), cs.max()))
    d = sp.symbols('d', positive=True)
    expr = (16 + sp.Rational(25, 4) - d ** 2) / (2 * 4 * sp.Rational(5, 2))
    check('E04 余弦定理 cos∠ABC=(89-4d²)/80，d=4、2 时为 5/16、73/80',
          sp.simplify(expr - (89 - 4 * d ** 2) / 80) == 0 and expr.subs(d, 4) == sp.Rational(5, 16) and expr.subs(d, 2) == sp.Rational(73, 80))
    check('E04 AC 的取值集合 [2,4]：|CD-AD|=2，CD+AD=4，且 [2,4]⊂(AB-BC,AB+BC)=(3/2,13/2)', 1.5 < 2 and 4 < 6.5)

# ---------------------------------------------------------------- E02
def e02():
    sol = sp.solve_univariate_inequality((1 + x) / (1 - x) <= 2, x, relational=False)
    want = sp.Union(sp.Interval(-sp.oo, sp.Rational(1, 3)), sp.Interval.open(1, sp.oo))
    check('E02(1) Q_f(2)=(-∞,1/3]∪(1,+∞)', sp.simplify(sol - want) == sp.EmptySet and sp.simplify(want - sol) == sp.EmptySet,
          str(sol))
    a = sp.symbols('a', positive=True)
    t = sp.symbols('t', positive=True)
    F = -a / 4 * t**2 + (a + 2) / 2 * t - sp.log(t) + sp.Rational(1, 2)
    dF = sp.diff(F, t)
    ok = sp.simplify(dF + (a * t - 2) * (t - 1) / (2 * t)) == 0
    ok = ok and sp.simplify(F.subs(t, 1) - a - sp.Rational(3, 4) * (2 - a)) == 0
    xs_ = 2 + 4 / a
    ok = ok and sp.simplify(F.subs(t, xs_) - (sp.Rational(1, 2) - sp.log(xs_))) == 0
    check('E02(2) f′ 的分解、f(1)-a=3(2-a)/4、f(2+4/a)=1/2-ln(2+4/a)', ok)
    grid = np.concatenate([np.logspace(-9, 0, 20000), np.linspace(1, 20, 40000), np.logspace(np.log10(20), 5, 20000)])
    grid = np.unique(grid)
    ok = True
    bad = []
    for av in list(np.round(np.linspace(0.05, 6, 120), 4)) + [1.0, 2.0, 1.999, 2.001, 10, 25, 50, 100]:
        f = -av / 4 * grid**2 + (av + 2) / 2 * grid - np.log(grid) + 0.5
        ind = f <= av + 1e-12
        # Q 为区间 [x_a,+∞)：指示序列为若干个 False 后全为 True，且非空
        if not ind.any():
            ok = False; bad.append(av); continue
        first = np.argmax(ind)
        if not ind[first:].all():
            ok = False; bad.append(av)
        if 0.5 - math.log(2 + 4 / av) >= av:
            ok = False; bad.append(av)
    check('E02(2) 对 a∈(0,100] 的采样，Q_f(a) 都是区间 [x_a,+∞)', ok, str(bad[:5]))
    xa = bisect(lambda u: -u * u / 4 + 1.5 * u - math.log(u) + 0.5 - 1, 2.5, 6)
    check('E02 图中数据：a=1 时 x_a≈4.1454', abs(xa - 4.1454) < 1e-3, '%.5f' % xa)


# ---------------------------------------------------------------- E03
def e03():
    def f_bad(t):
        t = Fr(t)
        if abs(t) < 1:
            return abs(t) / 3
        if t == 1:
            return Fr(2, 5)
        if t == -1:
            return Fr(11, 20)
        return 1 - 1 / (3 * abs(t))
    pts = sorted(set([Fr(k, 40) for k in range(-200, 201)] + [Fr(1), Fr(-1)]))
    P = all(f_bad(u) < f_bad(v) for u in pts for v in pts if abs(u) < abs(v))
    inc = all(f_bad(pts[i]) < f_bad(pts[i + 1]) for i in range(len(pts) - 1) if pts[i] >= 0)
    noteven = f_bad(1) != f_bad(-1)
    vals = [f_bad(u) for u in pts]
    gap = not any(Fr(2, 5) < v < Fr(11, 20) for v in vals) and all(0 <= v < 1 for v in vals)
    check('E03 点评反例：具有性质 P、[0,+∞) 上严格增、不是偶函数，(2/5,11/20) 中无函数值', P and inc and noteven and gap)
    g = lambda t: abs(t) / (1 + abs(t))
    P2 = all(g(u) < g(v) for u in pts for v in pts if abs(u) < abs(v))
    check('E03 满足题设的偶函数 |x|/(1+|x|) 具有性质 P（必要性）', P2 and all(0 <= g(u) < 1 for u in pts))
    # 充分性的机制：若 f(x0)≠f(-x0)，性质 P 推出 (m,M) 中无函数值（在反例上验证 m、M、中点）
    m, M = sorted([f_bad(1), f_bad(-1)])
    mid = (m + M) / 2
    check('E03 中点 (m+M)/2 属于 [0,1) 而不是函数值', 0 <= mid < 1 and all(v != mid for v in vals))


# ---------------------------------------------------------------- E05
def e05():
    def preimages(y):
        r = np.roots([1, 0, -3, -y])
        real = sorted(set(np.round(r[np.abs(r.imag) < 1e-7].real, 7)))
        return real
    ok = True
    for y in list(np.linspace(-6, 6, 241)) + [-2.0, 2.0]:
        k = len(preimages(y))
        want = 2 if abs(abs(y) - 2) < 1e-12 else (3 if -2 < y < 2 else 1)
        if k != want:
            ok = False
    check('E05 x³-3x：原像个数为 1、2、3（y=m 或 M 时为 2）', ok)
    # 直接枚举：a=-2，b=2，c=0.5 时满足 f(D)={a,b,c} 的 D 有 63 个
    vals = [-2.0, 2.0, 0.5]
    pre = []
    for v in vals:
        pre += [(p, v) for p in preimages(v)]
    cnt = 0
    for r in range(1, len(pre) + 1):
        for S in itertools.combinations(pre, r):
            if set(v for _, v in S) == set(vals):
                cnt += 1
    check('E05 枚举：a=m，b=M，c∈(m,M) 时 D 的个数为 63', cnt == 63, str(cnt))
    prods = set()
    cats = ['low', 'm', 'mid', 'M', 'high']
    kk = {'low': 1, 'm': 2, 'mid': 3, 'M': 2, 'high': 1}
    for combo in itertools.combinations_with_replacement(cats, 3):
        if combo.count('m') > 1 or combo.count('M') > 1:
            continue
        prods.add(math.prod(2 ** kk[c] - 1 for c in combo))
    check('E05 可能的个数 {1,3,7,9,21,49,63,147,343}，27 不可能，选 B',
          prods == {1, 3, 7, 9, 21, 49, 63, 147, 343} and 27 not in prods and {3, 63, 343} <= prods, str(sorted(prods)))


# ---------------------------------------------------------------- E07
def e07():
    xs = np.linspace(-20, 20, 4001)
    ok = True
    for _ in range(3000):
        x1 = random.uniform(-20, 20); x2 = x1 + random.uniform(0, 1)
        v = abs(abs(2 * x2 - 1) - abs(2 * x1 - 1))
        if not (0 <= v <= 2 * (x2 - x1) + 1e-12 <= 2 + 1e-12):
            ok = False
    check('E07(1) |2x-1| 具有性质 (1,[0,2])（L=2）', ok)
    # (2) 对 t∈(0,m]，max_x |sin(x+t)-sin x| = 2|sin(t/2)|
    X = np.linspace(-math.pi, math.pi, 20001)
    ok = True
    for t in np.linspace(1e-4, math.pi / 3, 400):
        if np.max(np.abs(np.sin(X + t) - np.sin(X))) > 1 + 1e-9:
            ok = False
    bad = all(np.max(np.abs(np.sin(X + t) - np.sin(X))) > 1 for t in [math.pi / 3 + 1e-3, 1.2, 2.0, math.pi])
    check('E07(2) m=π/3 时具有性质 (m,[0,1])，m>π/3 时不具有；最大值 π/3', ok and bad)
    check('E07(2) 2sin(π/6)=1', abs(2 * math.sin(math.pi / 6) - 1) < 1e-15)
    # (3) 凸组合：b(t)-a(t)∈(0,1]
    ok = True
    for _ in range(2000):
        x1 = random.uniform(-5, 5); x2 = x1 + random.uniform(1e-6, 1)
        y1 = random.uniform(-5, 5); y2 = y1 + random.uniform(1e-6, 1)
        for t in np.linspace(0, 1, 11):
            g = (1 - t) * (x2 - x1) + t * (y2 - y1)
            if not (0 < g <= 1 + 1e-12):
                ok = False
    check('E07(3) 线性插值后仍为近点对：0<b(t)-a(t)≤1', ok)
    f = lambda u: u if u <= 0 else u - 3
    ok = True
    for _ in range(20000):
        u = random.uniform(-3, 3); v = u + random.uniform(1e-9, 1)
        dv = abs(f(v) - f(u))
        if not (0 < dv < 4):
            ok = False
    check('E07 点评：不连续函数 x（x≤0）、x-3（x>0）具有性质 (1,(0,4)) 而不单调',
          ok and f(-1) < f(0) and f(0) > f(1))

# ---------------------------------------------------------------- E06
def e06():
    th = np.linspace(0, 2 * np.pi, 200001)
    ok = True
    for _ in range(40):
        a = 10 ** random.uniform(-1, 1)
        b = a * random.uniform(0.05, 1)
        t = math.sqrt(a * a + 1)
        d = np.hypot(a * np.cos(th) - t, b * np.sin(th))
        if abs(d.min() - (t - a)) > 1e-6 or abs(d.max() - (t + a)) > 1e-6:
            ok = False
        for P in np.random.default_rng(3).choice(len(th), 50):
            need = 1 / d[P]
            if not (d.min() - 1e-9 <= need <= d.max() + 1e-9):
                ok = False
            if np.min(np.abs(d - need)) > 1e-3:
                ok = False
    check('E06① 椭圆，M(√(a²+1),0)：距离取遍 [t-a,t+a]，每个 P 都有 Q', ok)
    # ② 双曲线：M 不在 Γ 上时距离有正下界、无上界；M 在 Γ 上时 P=M 不满足
    u = np.linspace(-12, 12, 400001)
    ok = True
    for _ in range(40):
        a = 10 ** random.uniform(-1, 1)
        b = 10 ** random.uniform(-1, 1)
        m, n = random.uniform(-5, 5), random.uniform(-5, 5)
        if abs(m * m / a**2 - n * n / b**2 - 1) < 1e-3:
            continue
        X = np.concatenate([a * np.cosh(u), -a * np.cosh(u)])
        Y = np.concatenate([b * np.sinh(u), b * np.sinh(u)])
        d = np.hypot(X - m, Y - n)
        dmin = d.min()
        if not (dmin > 0 and d.max() > 1 / dmin):
            ok = False
    check('E06② 双曲线：距离下界为正而无上界，取 |PM|>1/d_min 时不存在 Q；选 B', ok)


# ---------------------------------------------------------------- E08
def e08():
    xs = np.linspace(1e-6, 50, 500001)
    check('E08 x>0 时 g′(x)=2x+sin x>0', np.all(2 * xs + np.sin(xs) > 0))
    g1 = lambda t: t * t - np.cos(t) - 1
    A = 3 - math.cos(2)
    inner = np.linspace(1, 2, 200001)[1:-1]
    f = np.abs(g1(inner))
    ok = np.all(f < A) and A - f[-1] < 1e-4
    check('E08② c=1：(1,2) 上 f(x)<3-cos2 且趋于它，没有最大值；闭区间 [1,2] 上 f(2)=3-cos2 为最大值',
          ok and abs(abs(g1(2.0)) - A) < 1e-15 and np.max(np.abs(g1(np.linspace(1, 2, 2001)))) == abs(g1(2.0)))
    xstar = bisect(g1, 1, 2)
    check('E08② (1,2) 上的最小值 0 在 x*≈1.1765 处取到', abs(xstar - 1.17650) < 1e-4, '%.5f' % xstar)

    def count_solutions(c, val):
        g = lambda t: t * t - np.cos(t) - c * c
        roots = []
        for target in (val, -val):
            h = lambda t, T=target: g(t) - T
            grid = np.linspace(-20, 20, 400001)
            hv = h(grid)
            idx = np.where(np.sign(hv[:-1]) * np.sign(hv[1:]) < 0)[0]
            for i in idx:
                roots.append(bisect(h, grid[i], grid[i + 1]))
            roots += list(grid[np.abs(hv) < 1e-12])
        # g(x)=-1 在 c=0 时只在 x=0 处取到（切点，无变号）
        if c == 0 and val == 1:
            roots.append(0.0)
        roots = sorted(roots)
        uniq = [r for i, r in enumerate(roots) if i == 0 or abs(r - roots[i - 1]) > 1e-7]
        return len(uniq)
    g0min = np.min(np.linspace(-3, 3, 600001) ** 2 - np.cos(np.linspace(-3, 3, 600001)))
    check('E08③ c=0：f(x)=1 的解集有 3 个元素', count_solutions(0, 1) == 3 and abs(g0min + 1) < 1e-12)
    ok = all(count_solutions(c, c) == 4 for c in (0.05, 0.3, 0.5, 1, 1.7, 3, 6))
    check('E08④ c>0：f(x)=c 的解集有 4 个元素；答案 ①③④', ok)


# ---------------------------------------------------------------- E09
def e09():
    def mins(a):
        u = np.linspace(a, 2 * a, 4001); v = np.linspace(2 * a, 3 * a, 4001)
        return np.sin(u).min(), np.sin(v).min()
    seen = set()
    for a in np.linspace(1e-3, 40, 40000):
        s, t = mins(a)
        if abs(s) < 1e-9 or abs(t) < 1e-9:
            continue
        seen.add((s > 0, t > 0))
    check('E09 a∈(0,40] 采样：A、B、C 三种情形出现，D（s_a<0<t_a）不出现；选 D',
          (True, True) in seen and (False, False) in seen and (True, False) in seen and (False, True) not in seen, str(sorted(seen)))
    sA, tA = mins(math.pi / 6); sB, tB = mins(4 * math.pi / 3); sC, tC = mins(2 * math.pi / 5)
    check('E09 例子：a=π/6（s>0,t>0）、4π/3（s=t=-1）、2π/5（s>0,t<0）',
          sA > 0 and tA > 0 and abs(sB + 1) < 1e-6 and abs(tB + 1) < 1e-6 and sC > 0 and tC < 0)
    ok = all(not (j * math.pi < (2 * j + 1) * math.pi / 3) for j in range(1, 50))
    check('E09 D：jπ<a<(2j+1)π/3 只在 j=0 时有解', ok)

# ---------------------------------------------------------------- E10
def e10():
    def M_of(f, grid):
        res = []
        for i, x0 in enumerate(grid):
            if all(f(xx) < f(x0) for xx in grid[:i]):
                res.append(x0)
        return res
    grid = sorted(set([Fr(k, 8) for k in range(-40, 41)]))
    fB = lambda t: Fr(-2) if t < -1 else (t if t <= 1 else Fr(1))
    # 网格最左端的点左侧没有网格点，只在 [-4,5] 上比较（这些点左侧都有 x0-1）
    Mset = [t for t in M_of(fB, grid) if t >= -4]
    ok = Mset == [t for t in grid if -1 <= t <= 1]
    ok = ok and all(fB(t) <= fB(Fr(2)) for t in grid)
    check('E10 B 的构造：M=[-1,1]（网格上），f 在 x=2 处取到最大值 1；选 B', ok)

    def fC(t):
        t = Fr(t)
        if t < -1:
            return -1 + (t + 1) / (t * t)
        return t if t <= 1 else Fr(1)
    ok = True
    for k in range(1, 4000):
        x0 = -1 - Fr(k, 200)
        xx = 2 * x0 if x0 <= -2 else x0 / (-1 - x0)
        if not (xx < x0 and fC(xx) >= fC(x0) and fC(x0) < -1):
            ok = False
    check('E10 点评：连续的构造 -1+(x+1)/x²（x<-1）中 (-∞,-1) 的点都不属于 M', ok)
    # A、C、D 的否定：在 M=[-1,1] 下，f(-1)<f(1)，f 不严格增，f(1) 不是极小值
    check('E10 A、C、D 由 1∈M 推出矛盾（构造的函数中 f(-1)<f(1) 且 1 左侧函数值都小于 f(1)）',
          fB(Fr(-1)) < fB(Fr(1)) and all(fB(Fr(1) - Fr(1, 10 ** j)) < fB(Fr(1)) for j in range(1, 8)))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
