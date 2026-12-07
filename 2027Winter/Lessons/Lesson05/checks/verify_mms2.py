#!/usr/bin/env python3
"""第五课（数形结合思想）MMS2 例题答案的独立验算。

每个检查从题目条件出发（稠密采样、枚举、精确符号计算），再与讲义答案比较；
端点、取等与存在性单独检查。methods() 验算各第二种解法的关键结论。
运行（在 2027Winter 目录下）：python3 Lessons/Lesson05/checks/verify_mms2.py
"""
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []
PI = math.pi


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


def count_roots(vals):
    """严格变号的次数（采样点上不取零值时即为单根个数）。"""
    s = np.sign(vals)
    return int(np.sum(s[:-1] * s[1:] < 0))


# ---------------------------------------------------------------- E01
def e01():
    # 公共值为 k：x=2^(k-2)，y=3^(k-3)，z=5^(k-5)；取对数后比较
    ks = np.linspace(-60, 60, 1200001)
    lx, ly, lz = (ks - 2) * math.log(2), (ks - 3) * math.log(3), (ks - 5) * math.log(5)
    occurs = {
        'A x>y>z': np.any((lx > ly) & (ly > lz)),
        'B x>z>y': np.any((lx > lz) & (lz > ly)),
        'C y>x>z': np.any((ly > lx) & (lx > lz)),
        'D y>z>x': np.any((ly > lz) & (lz > lx)),
    }
    ok = occurs['A x>y>z'] and not occurs['B x>z>y'] and occurs['C y>x>z'] and occurs['D y>z>x']
    # 讲义中取 k=2、6、8 的特殊值
    spec = [(2, (1, Fr(1, 3), Fr(1, 125))), (6, (16, 27, 5)), (8, (64, 243, 125))]
    ok2 = all((Fr(2) ** (k - 2), Fr(3) ** (k - 3), Fr(5) ** (k - 5)) == v for k, v in spec)
    # 交点 k12<k13<k23 及 2ln(5/2)>3ln(5/3)
    def kk(a, p, b, q):
        return (b * math.log(q) - a * math.log(p)) / (math.log(q) - math.log(p))
    k12, k13, k23 = kk(2, 2, 3, 3), kk(2, 2, 5, 5), kk(3, 3, 5, 5)
    ok3 = k12 < k13 < k23 and Fr(5, 2) ** 2 > Fr(5, 3) ** 3
    check('E01 不可能的是 B', ok and ok2 and ok3, f'k12={k12:.4f} k13={k13:.4f} k23={k23:.4f}')


# ---------------------------------------------------------------- E02
def e02():
    # log2 x < √x：稠密采样（含大 x），与 (0,4)∪(16,+∞) 比较；4、16 处取等
    ok = True
    for x in np.concatenate([np.linspace(1e-6, 30, 600001), np.linspace(30, 1e6, 200001)]):
        if min(abs(x - 4), abs(x - 16)) < 1e-6:
            continue
        if (math.log2(x) < math.sqrt(x)) != (x < 4 or x > 16):
            ok = False
            print('  E02 mismatch x =', x)
            break
    edge = abs(math.log2(4) - 2) < 1e-15 and abs(math.log2(16) - 4) < 1e-15
    check('E02 解集 (0,4)∪(16,+∞)', ok and edge)


# ---------------------------------------------------------------- E03
def e03():
    X = sp.symbols('x', real=True)
    sol = sp.solve_univariate_inequality(X ** 2 + 3 + 1 / X ** 2 > 4 * X + 1 / X ** 2, X, relational=False)
    target = sp.Union(sp.Interval.open(-sp.oo, 0), sp.Interval.open(0, 1), sp.Interval.open(3, sp.oo))
    check('E03(1) (-∞,0)∪(0,1)∪(3,+∞)', sol == target)

    xs = np.concatenate([np.linspace(1e-4, 5, 200001), np.linspace(5, 2000, 200001)])
    g = 4 * xs + 1 / xs ** 2

    def no_common(k):          # 直线 y=kx+3 与 y=g(x) 在第一象限内无公共点
        return np.all(g - (k * xs + 3) > 1e-12)

    ok = True
    for a in np.round(np.arange(-6, 6.0001, 0.005), 6):
        if abs(a) < 1e-9 or min(abs(a - 2), abs(a + 0.5)) < 4e-3:
            continue
        good = no_common(a) and no_common(-1 / a)
        if good != (a < -0.5 or 0 < a < 2):
            ok = False
            print('  E03 mismatch a =', a)
    # 端点：a=2 时 l1 与曲线切于 (1,5)；a=-1/2 时 l2 的斜率为 2，同样切于 (1,5)
    ok &= abs(4 * 1 + 1 - (2 * 1 + 3)) < 1e-12
    # 3t-t^3 在 t>0 上的最大值为 2（t=1）
    ts = np.linspace(1e-6, 10, 1000001)
    ok &= abs((3 * ts - ts ** 3).max() - 2) < 1e-9
    check('E03(2) a∈(-∞,-1/2)∪(0,2)', ok)


# ---------------------------------------------------------------- E04
def e04():
    phi = 0.1234567 + np.linspace(0, 2 * PI, 2000001)[:-1]   # 网格平移，避免采样点恰为交点
    ok = True
    for r in np.round(np.arange(0.05, 5.0001, 0.01), 6):
        if min(abs(r - 1), abs(r - 3)) < 0.006:
            continue
        x, y = r * np.cos(phi), -2 + r * np.sin(phi)
        d = np.abs(math.sqrt(3) * x - y + 2) / 2
        v = d - 1
        n = count_roots(np.append(v, v[0]))
        if (n == 2) != (1 < r < 3):
            ok = False
            print('  E04 mismatch r =', r, n)
    # r=1：恰 1 个点（切点）；r=3：3 个点
    def exact_count(r):
        c = [sp.Rational(-1, 1) / r, sp.Rational(-3, 1) / r]   # cos φ 的取值
        return sum(2 if abs(v) < 1 else (1 if abs(v) == 1 else 0) for v in c)
    ok &= exact_count(sp.Integer(1)) == 1 and exact_count(sp.Integer(3)) == 3
    check('E04 选 B：r∈(1,3)', ok)


# ---------------------------------------------------------------- E05
def e05():
    th = np.linspace(0, 2 * PI, 4000001)
    x, y = np.cos(th), np.sin(th)
    k = (y - 1) / (x - 2)
    ok1 = abs(k.min() - 0) < 1e-9 and abs(k.max() - 4 / 3) < 1e-9
    q = th <= PI / 2
    kq = k[q]
    ok2 = abs(kq.min()) < 1e-12 and abs(kq.max() - 1) < 1e-12 and np.all(np.diff(kq) <= 1e-15)
    check('E05(1) [0,4/3]', ok1)
    check('E05(2) 弧上斜率 [0,1]', ok2)


# ---------------------------------------------------------------- E06
def e06():
    ys = np.concatenate([np.linspace(0, 10, 200001), np.logspace(1, 5, 20001)[1:]])
    xs = np.sqrt(1 + ys ** 2)
    A, B = np.array([0, 1]), np.array([1, 2])
    S = 0.5 * np.abs((B[0] - A[0]) * (ys - A[1]) - (B[1] - A[1]) * (xs - A[0]))
    ok = abs(S.max() - 1) < 1e-12 and S.argmax() == 0          # 最大值 1 在 C(1,0) 处取到
    ok &= np.all(S > 0.5) and S[-1] - 0.5 < 1e-5                  # 下确界 1/2 取不到
    ok &= np.all(np.diff(S) < 1e-12)                              # 沿支向上严格减
    check('E06 选 A', ok)


# ---------------------------------------------------------------- E07
def e07():
    best, bt = -1, None
    for t in np.linspace(0, 8, 8001):
        p = bisect(lambda u: u + u * u / 4 - t, 0, 4) if t > 0 else 0.0
        q = bisect(lambda u: u + 2 * math.sqrt(max(u, 0)) - t, 0, 10) if t > 0 else 0.0
        d = math.hypot(p - q, p * p / 4 - 2 * math.sqrt(q))
        if d > best:
            best, bt = d, t
    check('E07 |PQ|max=√2', abs(best - math.sqrt(2)) < 1e-9 and abs(bt - 3) < 2e-3, f'{best:.10f} at t={bt}')


# ---------------------------------------------------------------- E08
def e08():
    # 由 |OA|+|OB|=8 与 OB=(-3,3)-rot90(OA) 直接采样：对每个方向 θ 解出 |OA|=r，求 (OA+OB)·e 的最大值
    best = -1e9
    for th in np.linspace(0, 2 * PI, 400001):
        u = np.array([math.cos(th), math.sin(th)])
        # |OB| = |(-3,3) - r*(-sinθ, cosθ)| = 8 - r，解 r（0<r<8）
        w = np.array([-u[1], u[0]])
        c = np.array([-3.0, 3.0])
        # |c - r w|^2 = (8-r)^2  ⇒  |c|^2 - 2r c·w + r^2 = 64 - 16r + r^2
        r = (64 - c @ c) / (16 - 2 * (c @ w))
        if not (0 < r < 8):
            continue
        A = r * u
        B = c - r * w
        if abs(np.linalg.norm(A) + np.linalg.norm(B) - 8) > 1e-9:
            continue
        best = max(best, A[0] + B[0])
    check('E08 最大值 4√2', abs(best - 4 * math.sqrt(2)) < 1e-6, '%.8f' % best)


# ---------------------------------------------------------------- E09
def e09():
    rng = np.random.default_rng(5)
    ok = True
    lo, hi = 9, -9
    for _ in range(300):
        rot = rng.uniform(0, 2 * PI)
        R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
        tt = rng.uniform(0.05, 4) * rng.choice([-1, 1])
        av, bv = R @ np.array([1.0, 0]), R @ np.array([1.0, tt])     # |a|=a·b=1，|b|>1
        M = np.column_stack([av, bv])
        lam, mu = np.linalg.solve(M, av + bv)
        ok &= abs(lam + mu - 2) < 1e-9
        for s in np.linspace(0, 2 * PI, 721):
            c = av + bv - np.array([math.cos(s), math.sin(s)])
            lam, mu = np.linalg.solve(M, c)
            lo, hi = min(lo, lam + mu), max(hi, lam + mu)
    ok &= abs(lo - 1) < 1e-9 and abs(hi - 3) < 1e-9
    check('E09 λ+μ=2；[1,3]', ok, f'[{lo:.6f},{hi:.6f}]')


# ---------------------------------------------------------------- E10
def e10():
    C, A, B = np.array([0, 0.0]), np.array([2, 0.0]), np.array([1, math.sqrt(3)])
    ms = np.linspace(0, 0.5, 500001)[1:-1]                        # m>0，n=1-2m>0
    D = np.outer(ms, A - C) + np.outer(1 - 2 * ms, B - C)
    L = np.linalg.norm(D, axis=1)
    ok = L.min() > 1 and L.max() < 2 and L.min() - 1 < 1e-9 and 2 - L.max() < 1e-5
    check('E10 |CD|∈(1,2)', ok)


# ---------------------------------------------------------------- E11
def e11():
    P, Q = np.array([0.0, 0]), np.array([2.0, 0])
    best = 9
    betas = np.linspace(0, 2 * PI, 20001)
    for al in np.linspace(0, 2 * PI, 4001):
        M = 4 * np.array([math.cos(al), math.sin(al)])
        N = 4 * np.column_stack([np.cos(betas), np.sin(betas)])
        dot = (N - Q) @ (M - Q)
        idx = np.where(np.sign(dot[:-1]) * np.sign(dot[1:]) < 0)[0]
        for i in idx:
            f = lambda b: (4 * math.cos(b) - 2) * (M[0] - 2) + 4 * math.sin(b) * M[1]
            b = bisect(f, betas[i], betas[i + 1], 80)
            Nn = 4 * np.array([math.cos(b), math.sin(b)])
            best = min(best, np.linalg.norm(M - Nn))
    target = 2 * math.sqrt(7) - 2
    # 取到最小值的位置：R(1+√7,0)，M、N=(1+√7,±(√7-1))
    r7 = math.sqrt(7)
    Mx, My = 1 + r7, r7 - 1
    ok = abs(best - target) < 1e-6 and abs(Mx ** 2 + My ** 2 - 16) < 1e-12 \
        and abs((Mx - 2) ** 2 - My ** 2) < 1e-12
    check('E11 |MN|min=2√7-2', ok, f'{best:.8f} vs {target:.8f}')


# ---------------------------------------------------------------- E12
def e12():
    # |sin x| = x/(2π)：在 [-50,50] 上稠密采样计变号，加上 x=0 处的根
    xs = np.linspace(1e-9, 50, 5000001)
    vals = np.abs(np.sin(xs)) - xs / (2 * PI)
    pos = count_roots(vals)
    neg = count_roots(np.abs(np.sin(-xs)) + xs / (2 * PI))
    check('E12 实根 4 个（选 C）', pos + neg + 1 == 4, 'pos=%d neg=%d' % (pos, neg))


# ---------------------------------------------------------------- E13
def e13():
    # y=(2x-1)/(x-1) 与 y=2-2sin(πx) 在 [-2,4]：求全部公共点，计个数与纵坐标之和
    f = lambda x: (2 * x - 1) / (x - 1) - (2 - 2 * math.sin(PI * x))
    roots = []
    for a, b in ((-2.0, 1 - 1e-9), (1 + 1e-9, 4.0)):
        xs = np.linspace(a, b, 600001)
        v = np.array([f(x) for x in xs])
        for i in range(len(xs) - 1):
            if v[i] == 0:
                roots.append(xs[i])
            elif v[i] * v[i + 1] < 0 and abs(v[i]) < 50 and abs(v[i + 1]) < 50:
                roots.append(bisect(f, xs[i], xs[i + 1]))
    ys = [(2 * x - 1) / (x - 1) for x in roots]
    check('E13 公共点 8 个，纵坐标之和 16（横坐标之和 8）',
          len(roots) == 8 and abs(sum(ys) - 16) < 1e-6 and abs(sum(roots) - 8) < 1e-6,
          str([round(r, 4) for r in roots]))


# ---------------------------------------------------------------- E14
def e14():
    # f(x)=|a+sin x|+|a-sin x|：对一列 a 与一列 b∈(1,2) 数 [0,2π] 上 f(x)=b 的解（平台视为无穷多）
    xs = np.linspace(0, 2 * PI, 200001)
    good = []
    for a in np.linspace(-1.5, 1.5, 301):
        ok = True
        for b in np.linspace(1.001, 1.999, 400):
            fx = np.abs(a + np.sin(xs)) + np.abs(a - np.sin(xs))
            if np.sum(np.abs(fx - b) < 1e-12) > 0 and abs(2 * abs(a) - b) < 1e-12:
                ok = False
                break
            if abs(2 * abs(a) - b) < 2.5e-3 and 2 * abs(a) > 1:
                ok = False   # 平台 y=2|a| 落在 (1,2) 内：取 b=2|a| 时零点无穷多
                break
            n = count_roots(fx - b)
            if n != 4:
                ok = False
                break
        if ok:
            good.append(round(a, 4))
    check('E14 a∈[-1/2,1/2]', abs(min(good) + 0.5) < 1e-9 and abs(max(good) - 0.5) < 1e-9
          and len(good) == len([a for a in np.linspace(-1.5, 1.5, 301) if abs(a) <= 0.5 + 1e-12]),
          '%s..%s' % (min(good), max(good)))
    # 化简式 2max{|a|,|sin x|}
    aa = np.linspace(-2, 2, 41)[:, None]
    s = np.sin(xs)[None, :]
    check('E14 f(x)=2max{|a|,|sin x|}', np.max(np.abs(np.abs(aa + s) + np.abs(aa - s) - 2 * np.maximum(np.abs(aa), np.abs(s)))) < 1e-12)


# ---------------------------------------------------------------- 第二种解法
def methods():
    # E01：解法二的三条直线两两交点次序，及“x>z>y”需 k<k13 且 k>k23
    ok = math.log(25 / 4) > math.log(125 / 27)
    check('M01 k23>k13（由 (5/2)^2>(5/3)^3）', ok)
    X = sp.symbols('x', positive=True)
    # E02：φ(t)=t ln2-2ln t 在 t=2、4 处为零，驻点 2/ln2∈(2,4)
    T = sp.symbols('t', positive=True)
    phi = T * sp.log(2) - 2 * sp.log(T)
    check('M02 φ(2)=φ(4)=0，2<2/ln2<4', sp.simplify(phi.subs(T, 2)) == 0 and sp.simplify(phi.subs(T, 4)) == 0
          and 2 < 2 / math.log(2) < 4)
    # E13：两曲线关于 (1,2) 对称
    f13 = (2 * X - 1) / (X - 1)
    g13 = 2 - 2 * sp.sin(sp.pi * X)
    check('M13 f(2-x)=4-f(x)，g(2-x)=4-g(x)', sp.simplify(f13.subs(X, 2 - X) - (4 - f13)) == 0
          and sp.simplify(sp.expand_trig(g13.subs(X, 2 - X) - (4 - g13))) == 0)
    # E03：g(x)-(2x+3)=(x-1)^2(2x+1)/x^2
    g = 4 * X + 1 / X ** 2
    check('M03 g(x)-(2x+3)=(x-1)^2(2x+1)/x^2', sp.simplify(g - (2 * X + 3) - (X - 1) ** 2 * (2 * X + 1) / X ** 2) == 0)
    # E04：距离 |2+r cos(θ+π/6)|
    r, th = sp.symbols('r theta', real=True)
    d = (sp.sqrt(3) * r * sp.cos(th) - (-2 + r * sp.sin(th)) + 2) / 2
    check('M04 距离式', sp.simplify(sp.expand_trig(d - (2 + r * sp.cos(th + sp.pi / 6)))) == 0)
    # E07：p-q=-(s-1)(s-3)，s=√(1+t)
    s = sp.symbols('s', positive=True)
    p = -2 + 2 * s
    q = (s - 1) ** 2
    check('M07 p-q=-(s-1)(s-3)', sp.expand(p - q + (s - 1) * (s - 3)) == 0)
    # E09：|ua+vb|^2=(u+v)^2+v^2(|b|^2-1)，a·c=λ+μ
    u, v, beta, lam, mu = sp.symbols('u v beta lam mu', real=True)
    e = u ** 2 + 2 * u * v + v ** 2 * beta
    check('M09 配方', sp.expand(e - ((u + v) ** 2 + v ** 2 * (beta - 1))) == 0 and sp.expand(lam * 1 + mu * 1) == lam + mu)
    # E10：|CD|^2=12(m-1/2)^2+1
    m = sp.symbols('m', real=True)
    n = 1 - 2 * m
    expr = 4 * m ** 2 + 4 * n ** 2 + 2 * m * n * 2
    check('M10 |CD|^2=12(m-1/2)^2+1', sp.expand(expr - (12 * (m - sp.Rational(1, 2)) ** 2 + 1)) == 0)
    # E11：|r|^2-r·q=6 ⇔ |r-q/2|^2=7（|q|=2）
    x, y = sp.symbols('x y', real=True)
    lhs = (x ** 2 + y ** 2) + ((x - 2) ** 2 + y ** 2) - 16
    check('M11 中点轨迹 (x-1)^2+y^2=7', sp.expand(lhs - 2 * ((x - 1) ** 2 + y ** 2 - 7)) == 0)


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, methods):
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} PASS')
    sys.exit(1 if bad else 0)
