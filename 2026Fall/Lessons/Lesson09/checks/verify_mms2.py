#!/usr/bin/env python3
"""第九课 MMS2 例题答案的独立验算（例题编号按 2026-11 板块重排后的顺序）。

每道例题从题干条件出发，用数值或符号计算重新求出答案，不引用讲义中的推导结论。
运行：python3 Lessons/Lesson09/checks/verify_mms2.py
"""
import math
import numpy as np
import sympy as sp

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS' if ok else 'FAIL'), name, detail)


def close(x, y, tol=1e-9):
    return abs(x - y) < tol


def bisect(f, lo, hi, tol=1e-14, maxit=200):
    flo = f(lo)
    for _ in range(maxit):
        mid = (lo + hi) / 2; fm = f(mid)
        if flo * fm <= 0:
            hi = mid
        else:
            lo, flo = mid, fm
        if hi - lo < tol:
            break
    return (lo + hi) / 2


def roots_on_bracket(f, lo, hi, n=4000):
    xs = np.linspace(lo, hi, n); vals = [f(x) for x in xs]; out = []
    for i in range(n - 1):
        if vals[i] == 0:
            out.append(xs[i])
        elif vals[i] * vals[i + 1] < 0:
            out.append(bisect(f, xs[i], xs[i + 1]))
    return out


def hit(conic, p, d):
    """直线 p+s d 与 A x^2+C y^2+F=0 的交点（返回点列）。"""
    A, C, F = conic
    qa = A * d[0]**2 + C * d[1]**2; qb = 2 * (A * p[0] * d[0] + C * p[1] * d[1]); qc = A * p[0]**2 + C * p[1]**2 + F
    if abs(qa) < 1e-14:
        return [] if abs(qb) < 1e-14 else [p - qc / qb * d]
    disc = qb * qb - 4 * qa * qc
    if disc < -1e-12:
        return []
    disc = max(disc, 0.0)
    ss = sorted({round((-qb - math.sqrt(disc)) / (2 * qa), 12), round((-qb + math.sqrt(disc)) / (2 * qa), 12)})
    return [p + s * d for s in ss]


def dirn(th):
    return np.array([math.cos(th), math.sin(th)])


ELL43 = (1 / 4, 1 / 3, -1)       # x^2/4+y^2/3=1


# E01 原创：x^2/4+y^2=1，T(2,1)。（1）两个公共点 <=> 斜率 k>0；（2）只有一个公共点：x=2 或 y=1。
def e01():
    T = np.array([2.0, 1.0]); ell = (1 / 4, 1.0, -1)
    count = lambda th: len(hit(ell, T, dirn(th)))
    ok1 = True
    for th in np.linspace(0.001, math.pi - 0.001, 20001):
        k = math.tan(th) if abs(math.cos(th)) > 1e-12 else None
        n = count(th)
        if k is None:
            continue
        if abs(k) > 1e-6:
            ok1 &= (n == 2) == (k > 0)
    ones = [th for th in np.linspace(0, math.pi, 200001)[:-1] if count(th) == 1]
    ok2 = len(hit(ell, T, dirn(math.pi / 2))) == 1 and len(hit(ell, T, dirn(0.0))) == 1
    ok2 &= all(min(abs(th - 0), abs(th - math.pi / 2)) < 1e-9 for th in ones)
    check('E01 （1）k>0；（2）x=2 或 y=1', ok1 and ok2, f'{len(ones)} 个方向只有一个公共点')


# E02 2025闵行一模·T20（2）：l 与单位圆相切时与双曲线左右两支各有一个公共点。
def e02():
    rng = np.random.default_rng(7); ok = True
    for _ in range(2000):
        k = rng.uniform(-10, 10); b = math.sqrt(1 + k * k)    # 相切：b/sqrt(1+k^2)=1，b>0
        P = hit((1.0, -1 / b**2, -1), np.array([0, b]), np.array([1.0, k]))
        ok &= len(P) == 2 and P[0][0] * P[1][0] < 0
    check('E02 两交点横坐标异号（左右两支各一个）', ok)



# E04 2025宝山一模·T20（2）：AP：y=x-3。
def e04():
    Pp = np.array([3.0, 0]); ell = (1 / 9, 1 / 3, -1); sols = []
    def f(th):
        Q = hit(ell, Pp, dirn(th)); A = [q for q in Q if np.linalg.norm(q - Pp) > 1e-9]
        if not A:
            return 1.0
        H = (A[0] + Pp) / 2
        return H[1] + H[0] / 3          # k_OH=-1/3
    for th in roots_on_bracket(f, 1e-4, math.pi - 1e-4, 8000):
        if abs(math.cos(th)) > 1e-6:
            sols.append(math.tan(th))
    check('E04 斜率 1，直线 y=x-3（唯一）', len(sols) == 1 and close(sols[0], 1, 1e-9), str(sols))


# E05 原创：x^2/4+y^2=1，以 H1(1,1/2) 为中点的弦为 x+2y-2=0；以 H2(1,1) 为中点的弦不存在。
def e05():
    ell = (1 / 4, 1.0, -1)
    def chord_dirs(H):
        out = []
        for th in roots_on_bracket(lambda th: (lambda P: (P[0] + P[1])[0] / 2 - H[0] if len(P) == 2 else 1.0)(hit(ell, H, dirn(th))), 1e-5, math.pi - 1e-5, 20000):
            P = hit(ell, H, dirn(th))
            if len(P) == 2 and np.linalg.norm((P[0] + P[1]) / 2 - H) < 1e-8:
                out.append(th)
        return out
    d1 = chord_dirs(np.array([1.0, 0.5]))
    ok1 = len(d1) == 1 and close(math.tan(d1[0]), -0.5, 1e-8)
    # H2 在椭圆外：过 H2 的直线与椭圆的交点的中点都不是 H2
    H2 = np.array([1.0, 1.0]); ok2 = True
    for th in np.linspace(0, math.pi, 20001):
        P = hit(ell, H2, dirn(th))
        if len(P) == 2:
            ok2 &= np.linalg.norm((P[0] + P[1]) / 2 - H2) > 1e-6
    check('E05 H1 的弦 x+2y-2=0；H2 的弦不存在', ok1 and ok2)


# E06 2024嘉定二模·T20（2）：中点轨迹 x+2y=0（|x|<2sqrt6/3）。
def e06():
    ell = (1 / 4, 1 / 2, -1); xs = []; ok = True
    for m in np.linspace(-3, 3, 6001):
        P = hit(ell, np.array([0, m]), np.array([1.0, 1.0]))
        if len(P) == 2:
            H = (P[0] + P[1]) / 2; ok &= close(H[0] + 2 * H[1], 0, 1e-9); xs.append(H[0])
    bound = 2 * math.sqrt(6) / 3
    check('E06 轨迹 x+2y=0，|x|<2sqrt6/3', ok and max(xs) < bound and max(xs) > bound - 1e-2 and min(xs) > -bound, f'max x={max(xs):.6f}')


# E08 2022浦东二模·T20（2）：OA·OB=-2 时 l：y=±sqrt2(x+1)。
def e08():
    F1 = np.array([-1.0, 0])
    f = lambda th: (lambda P: P[0] @ P[1] + 2)(hit(ELL43, F1, dirn(th)))
    ths = roots_on_bracket(f, 1e-4, math.pi - 1e-4, 8000)
    ks = sorted(math.tan(th) for th in ths)
    axis = (lambda P: P[0] @ P[1])(hit(ELL43, F1, dirn(0.0)))           # x 轴：OA·OB=-4
    check('E08 斜率 ±sqrt2（x 轴不满足）', len(ks) == 2 and close(ks[0], -math.sqrt(2), 1e-9) and close(ks[1], math.sqrt(2), 1e-9) and close(axis, -4), str(ks))




# E10 2024徐汇二模·T20（2）：l：y=±(sqrt5/2)(x+1)。
def e10():
    # 由 NF1=2F1M，F1 在线段 MN 上，l 过 F1。设 l 上的点为 F1+s d（d 的方向角 th∈(0,π)），
    # 两交点参数 s1<0<s2。M、N 的两种分配：(M,N)=(s2,s1) 时 -s1=2s2；(M,N)=(s1,s2) 时 -s2=2s1。
    F1 = np.array([-1.0, 0]); ks = []
    def params(th):
        return sorted((p - F1) @ dirn(th) for p in hit(ELL43, F1, dirn(th)))
    for g in (lambda th: -params(th)[0] - 2 * params(th)[1], lambda th: -params(th)[1] - 2 * params(th)[0]):
        for th in roots_on_bracket(g, 1e-4, math.pi - 1e-4, 8000):
            ks.append(math.tan(th))
    ks = sorted(ks); r = math.sqrt(5) / 2
    # x 轴（th=0）过 A2(2,0)，题设排除，且不在扫描区间内
    check('E10 斜率 ±sqrt5/2', len(ks) == 2 and close(ks[0], -r, 1e-9) and close(ks[1], r, 1e-9), str(ks))



# E12 2022宝山二模·T20（3）：x^2/2-y^2=1，y=kx+1（k>0），P 在 x 轴上且△PAB 是以 P 为直角顶点的等腰直角三角形：k=sqrt3/2，P(-3sqrt3,0)。
def e12():
    hyp = (1 / 2, -1.0, -1)
    def cfg(k):
        P2 = hit(hyp, np.array([0.0, 1.0]), np.array([1.0, k]))
        if len(P2) != 2:
            return None
        A, B = P2; G = (A + B) / 2
        # 等腰：P 在 AB 的垂直平分线上，且 P 在 x 轴上
        m = G[0] + k * G[1]; P = np.array([m, 0.0])
        return A, B, P
    def g(k):
        c = cfg(k)
        return None if c is None else (c[0] - c[2]) @ (c[1] - c[2])     # 直角：PA·PB=0
    ks = [k for k in np.linspace(1e-3, 0.999, 20000) if abs(k - math.sqrt(2) / 2) > 1e-4]
    roots = []
    for k1, k2 in zip(ks, ks[1:]):
        v1, v2 = g(k1), g(k2)
        if v1 is not None and v2 is not None and v1 * v2 < 0 and abs(v1) < 50 and abs(v2) < 50:
            roots.append(bisect(lambda k: g(k), k1, k2))
    # k>=1 时直线与双曲线没有两个交点
    none_beyond = all(cfg(k) is None for k in np.linspace(1.0001, 5, 200))
    ok = len(roots) == 1 and close(roots[0], math.sqrt(3) / 2, 1e-9) and none_beyond
    if ok:
        A, B, P = cfg(roots[0]); ok &= close(P[0], -3 * math.sqrt(3), 1e-8) and close(np.linalg.norm(A - P), np.linalg.norm(B - P), 1e-8)
    check('E12 k=sqrt3/2，P(-3sqrt3,0)（唯一）', ok, str(roots))


# E13 2024金山二模·T20（2）：l：y=x/2+1。
def e13():
    F = np.array([1.0, 0]); Q = np.array([0, 0.5])
    def g(m):
        P = hit(ELL43, np.array([0, m]), np.array([2.0, 1.0]))
        if len(P) != 2:
            return None
        v = (P[0] - Q) + (P[1] - Q); u = F - Q
        return u[0] * v[1] - u[1] * v[0]
    ms = [m for m in roots_on_bracket(lambda m: g(m) if g(m) is not None else 1.0, -1.9, 1.9, 8000) if g(m) is not None]
    check('E13 l：y=x/2+1（唯一）', len(ms) == 1 and close(ms[0], 1, 1e-9), str(ms))



# E03 2023宝山一模·T20（2）：x^2/12+y^2/4=1，M(-3,1)，N(0,2)，三角形 EMN 面积最大值 3+2sqrt3，E(sqrt3,-sqrt3)。
def e03():
    M, N = np.array([-3.0, 1]), np.array([0, 2.0])
    ok = close(M[0]**2 / 12 + M[1]**2 / 4, 1) and close(N[0]**2 / 12 + N[1]**2 / 4, 1)
    th = np.linspace(0, 2 * math.pi, 400001)
    E = np.stack([2 * math.sqrt(3) * np.cos(th), 2 * np.sin(th)], 1)
    S = np.abs((N - M)[0] * (E[:, 1] - M[1]) - (N - M)[1] * (E[:, 0] - M[0])) / 2
    i = int(np.argmax(S))
    ok &= abs(S[i] - (3 + 2 * math.sqrt(3))) < 1e-8 and np.linalg.norm(E[i] - np.array([math.sqrt(3), -math.sqrt(3)])) < 1e-4
    c = sp.symbols('c'); y = sp.symbols('y')
    disc = sp.discriminant(sp.expand((3 * y - c)**2 + 3 * y**2 - 12), y)
    ok &= set(sp.solve(disc, c)) == {-4 * sp.sqrt(3), 4 * sp.sqrt(3)}
    check('E03 面积最大值 3+2sqrt3，E(sqrt3,-sqrt3)；平行切线 c=±4sqrt3', ok, f'{S[i]:.10f}')


# E07 原创：x^2/4+y^2=1，过 D(1,0)，|AB|=8sqrt2/5 时 l：y=±(x-1)。
def e07():
    ell = (1 / 4, 1.0, -1); D = np.array([1.0, 0])
    L = lambda th: (lambda P: np.linalg.norm(P[0] - P[1]))(hit(ell, D, dirn(th)))
    ths = roots_on_bracket(lambda th: L(th) - 8 * math.sqrt(2) / 5, 1e-5, math.pi - 1e-5, 20000)
    ks = sorted(math.tan(t) for t in ths)
    ok = len(ks) == 2 and close(ks[0], -1, 1e-9) and close(ks[1], 1, 1e-9) and close(L(0.0), 4)
    u = sp.symbols('u')
    ok &= sp.factor(25 * (u + 1) * (u + 3) - 8 * (u + 4)**2) == (u - 1) * (17 * u + 53)
    check('E07 l：y=x-1 或 y=-x+1（x 轴弦长为 4）', ok, str(ks))


# E09 2023浦东一模·T20（2）：x^2/4+y^2=1，过 F(sqrt3,0) 且与单位圆相切的直线截得 |AB|=2。
def e09():
    F = np.array([math.sqrt(3), 0]); ell = (1 / 4, 1.0, -1); out = []
    for k in (math.sqrt(2) / 2, -math.sqrt(2) / 2):
        ok_t = close(abs(k * F[0]) / math.sqrt(1 + k * k), 1)       # 原点到 y=k(x-sqrt3) 的距离
        P = hit(ell, F, np.array([1.0, k])); out.append(ok_t and close(np.linalg.norm(P[0] - P[1]), 2, 1e-9))
        x1, x2 = P[0][0], P[1][0]; out.append(close(4 - math.sqrt(3) / 2 * (x1 + x2), 2, 1e-9))
    check('E09 |AB|=2（焦半径与弦长公式一致）', all(out))


# E11 原创：x^2/9+y^2/5=1，左焦点 F(-2,0)：1/|AF|+1/|BF|=6/5，|AF||BF| 的范围 [25/9,5]。
def e11():
    F = np.array([-2.0, 0]); ell = (1 / 9, 1 / 5, -1); ok = True; prods = []
    for th in np.linspace(0, math.pi, 20001)[:-1]:
        P = hit(ell, F, dirn(th)); a, b = (np.linalg.norm(q - F) for q in P)
        ok &= close(1 / a + 1 / b, 6 / 5, 1e-9); prods.append(a * b)
    ok &= close(min(prods), 25 / 9, 1e-8) and close(max(prods), 5, 1e-9)
    check('E11 倒数和 6/5，积的范围 [25/9,5]', ok, f'{min(prods):.8f}, {max(prods):.8f}')

# ---------------------------------------------------------------- 解法二所用的中间结论
x, k, m, s_, v = sp.symbols('x k m s v', real=True)


def m02():
    kk, bb = sp.symbols('kk bb', positive=True)
    ok = sp.simplify((1 + kk**2) - kk**2) == 1          # b^2-k^2=1>0，|k|<b
    for kv in [-3.0, -0.5, 0.0, 0.5, 2.0]:
        b = math.sqrt(1 + kv * kv); ok &= abs(kv) < b
    check('E02 解法二：b^2=1+k^2 时 |k|<b（斜率小于渐近线斜率）', ok)


def m04():
    poly = sp.Poly(sp.expand(x**2 + 3 * (k * (x - 3))**2 - 9), x)
    c2, c1, c0 = poly.all_coeffs()
    xA = sp.simplify(c0 / c2 / 3)
    xH = sp.simplify((xA + 3) / 2); yH = sp.simplify(k * (xH - 3))
    ok = sp.simplify(xA - (9 * k**2 - 3) / (1 + 3 * k**2)) == 0 and sp.simplify(yH / xH + 1 / (3 * k)) == 0
    ok &= sp.solve(sp.Eq(-1 / (3 * k), sp.Rational(-1, 3)), k) == [1] and xA.subs(k, 1) == sp.Rational(3, 2)
    check('E04 解法二：x_A=(9k^2-3)/(1+3k^2)，k_OH=-1/(3k)，k=1', ok)


def m05():
    inside = (sp.Rational(1, 4) + sp.Rational(1, 4) < 1) and (sp.Rational(1, 4) + 1 > 1)
    poly = sp.Poly(sp.expand(x**2 + 4 * (k * (x - 1) + sp.Rational(1, 2))**2 - 4), x)
    c2, c1, c0 = poly.all_coeffs()
    sol = sp.solve(sp.Eq(-c1 / c2, 2), k)
    check('E05 解法二：H1 在椭圆内、H2 在椭圆外；两根之和为 2 得 k=-1/2', inside and sol == [sp.Rational(-1, 2)], str(sol))


def m06():
    x0 = -2 * m / 3; y0 = x0 + m
    ok = sp.simplify(x0 + 2 * y0) == 0
    disc = sp.expand(16 * m**2 - 12 * (2 * m**2 - 4))
    ok &= sp.solve(disc, m) == [-sp.sqrt(6), sp.sqrt(6)] and sp.simplify(x0.subs(m, sp.sqrt(6)) + 2 * sp.sqrt(6) / 3) == 0
    xx = sp.symbols('xx', real=True)
    ok &= sp.solve_univariate_inequality(xx**2 / 4 + (xx / 2)**2 / 2 < 1, xx, relational=False) == sp.Interval.open(-2 * sp.sqrt(6) / 3, 2 * sp.sqrt(6) / 3)
    check('E06 解法一、二：参数消去得 x0+2y0=0；中点在椭圆内部与 m^2<6 给出同一范围', ok)


def m12():
    D = 1 - 2 * k**2
    x1x2, sx = -4 / D, 4 * k / D
    mm = 3 * k / D
    y1y2 = sp.simplify(k**2 * x1x2 + k * sx + 1)
    dot = sp.simplify(x1x2 - mm * sx + mm**2 + y1y2)
    ok = y1y2 == 1 and sp.simplify(dot - (4 * k**2 - 3) * (k**2 + 1) / D**2) == 0
    ok &= sp.solve(sp.Eq(4 * k**4 + k**2 - 3, 0), k) == [-sp.sqrt(3) / 2, sp.sqrt(3) / 2]
    check('E12 解法二：PA·PB=(4k^2-3)(k^2+1)/(1-2k^2)^2，k=√3/2', ok, str(sp.factor(dot)))


def m13():
    sol = sp.solve(sp.Eq((-m) * sp.Rational(-1, 2) - (sp.Rational(3, 2) * m - 1) * 1, 0), m)
    check('E13 解法二：(-m,3m/2-1)∥(1,-1/2) 得 m=1', sol == [1] and 1 < 4)


for fn in [e01, e02, m02, e03, e04, m04, e05, m05, e06, m06, e07, e08, e09, e10, e11, e12, m12, e13, m13]:
    fn()
print(f'{sum(ok for _, ok in results)}/{len(results)} passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
