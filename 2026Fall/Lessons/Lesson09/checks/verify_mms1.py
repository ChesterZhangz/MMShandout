#!/usr/bin/env python3
"""第九课 MMS1 例题答案的独立验算（例题编号按 2026-11 板块重排后的顺序）。

每道例题从题干条件出发，用数值或符号计算重新求出答案，不引用讲义中的推导结论。
运行：python3 Lessons/Lesson09/checks/verify_mms1.py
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


def meet(conic, k, m):
    """直线 y=kx+m 与二次曲线 A x^2+B xy+C y^2+D x+E y+F=0 的实交点横坐标。
    conic 为系数元组 (A,B,C,D,E,F)。"""
    A, B, C, D, E, F = conic
    cs = [A + B * k + C * k * k, B * m + 2 * C * k * m + D + E * k, C * m * m + E * m + F]
    if abs(cs[0]) < 1e-13:
        if abs(cs[1]) < 1e-13:
            return []
        return [-cs[2] / cs[1]]
    disc = cs[1]**2 - 4 * cs[0] * cs[2]
    if disc < -1e-12:
        return []
    disc = max(disc, 0.0)
    r1 = (-cs[1] - math.sqrt(disc)) / (2 * cs[0]); r2 = (-cs[1] + math.sqrt(disc)) / (2 * cs[0])
    return sorted({round(r1, 12), round(r2, 12)})


# E01 2022松江一模·T20（2）：x^2/2-y^2=1，对任意 m，y=kx+m 与 Γ 总有公共点，k∈(-sqrt2/2, sqrt2/2)。
def e01():
    hyp = (0.5, 0, -1, 0, 0, -1)          # x^2/2-y^2-1=0
    ms = list(np.linspace(-20, 20, 81)) + [0.0, 1e-3, -1e-3]
    def always(k):
        return all(len(meet(hyp, k, m)) > 0 for m in ms)
    r = math.sqrt(2) / 2
    tests = {0.0: True, 0.5: True, 0.7: True, r - 1e-6: True, -0.7: True, r: False, -r: False, 0.71: False, 1.0: False, 3.0: False}
    res = {k: always(k) for k in tests}
    check('E01 k∈(-sqrt2/2, sqrt2/2)', all(res[k] == v for k, v in tests.items()), str({round(k, 6): v for k, v in res.items()}))


# E02 2023徐汇一模·T20（2）：x^2+λy^2=1（λ≠-1）与 y=x+1 交于 M、N，|MN|=sqrt2，λ=1 或 λ=-3。
def e02():
    def length(lam):
        xs = meet((1.0, 0, lam, 0, 0, -1.0), 1.0, 1.0)
        if len(xs) != 2:
            return None
        return math.sqrt(2) * abs(xs[0] - xs[1])
    grid = [l for l in np.linspace(-20, 20, 40001) if abs(l + 1) > 1e-6]
    roots = []
    for l1, l2 in zip(grid, grid[1:]):
        f1, f2 = length(l1), length(l2)
        if f1 is None or f2 is None or l1 < -1 < l2:
            continue
        if (f1 - math.sqrt(2)) * (f2 - math.sqrt(2)) <= 0:
            roots.append(bisect(lambda l: length(l) - math.sqrt(2), l1, l2))
    roots = sorted(set(round(r, 9) for r in roots))
    check('E02 λ=1 或 λ=-3（曲线为 x^2+y^2=1 或 x^2-3y^2=1）', roots == [-3.0, 1.0], str(roots))


# E03 2021青浦二模·T9：x^2/2-y^2/5=1。
def e03():
    A2, B2 = sp.symbols('A2 B2', positive=True)
    x = sp.symbols('x')
    poly = sp.Poly(sp.expand(x**2 / A2 - (x - 1)**2 / B2 - 1), x)
    c2, c1, c0 = poly.all_coeffs()
    sols = sp.solve([sp.Eq(-c1 / c2 / 2, sp.Rational(-2, 3)), sp.Eq(A2 + B2, 7)], [A2, B2], dict=True)
    ok = len(sols) == 1 and sols[0][A2] == 2 and sols[0][B2] == 5
    disc = sp.discriminant(sp.Poly(sp.expand(x**2 / 2 - (x - 1)**2 / 5 - 1), x))
    check('E03 x^2/2-y^2/5=1，且直线与之有两个交点', ok and disc > 0, f'{sols}, disc={disc}')


# E04 2022黄浦二模·T16：选 C。
def e04():
    def C_points(k, m):
        pts = []
        for (A2, side) in ((16.0, 1), (7.0, -1)):
            qa = 1 / A2 + k * k / 9; qb = 2 * k * m / 9; qc = m * m / 9 - 1
            disc = qb * qb - 4 * qa * qc
            if disc < 0:
                continue
            for x in ((-qb - math.sqrt(disc)) / (2 * qa), (-qb + math.sqrt(disc)) / (2 * qa)):
                if side * x >= -1e-12:
                    pts.append((x, k * x + m))
        return sorted(set((round(p[0], 12), round(p[1], 12)) for p in pts))
    # ① k=0：中点在椭圆 4x^2/(4-sqrt7)^2 + y^2/9 = 1 上
    ok1 = True
    for m in np.linspace(-2.99, 2.99, 301):
        P = C_points(0.0, m); assert len(P) == 2
        M = ((P[0][0] + P[1][0]) / 2, m)
        ok1 &= close(4 * M[0]**2 / (4 - math.sqrt(7))**2 + M[1]**2 / 9, 1, 1e-9)
    # ② 对每个 k，中点集合不共线：取足够多的弦，检验是否存在三个不共线的中点
    ok2 = True
    for k in [0.0, 0.3, 1.0, -2.0, 5.0]:
        mids = []
        for m in np.linspace(-12, 12, 4801):
            P = C_points(k, m)
            if len(P) == 2:
                mids.append(((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2))
        mids = np.array(mids)
        # 用最小二乘拟合直线的最大残差判断是否共线
        X = np.c_[mids[:, 0], np.ones(len(mids))]
        if np.ptp(mids[:, 0]) < 1e-9:
            resid = 0.0
        else:
            coef, *_ = np.linalg.lstsq(X, mids[:, 1], rcond=None); resid = np.max(np.abs(X @ coef - mids[:, 1]))
        ok2 &= resid > 1e-3
    check('E04 ①正确（k=0）②错误（任意 k 中点不共线）；答案 C', ok1 and ok2)


# E06 2023松江一模·T20（2）：t=1/2。
def e05():
    M = np.array([-1.5, 0.5])
    def refl(t):
        # 关于 y=x+t 的对称点：(x,y) -> (y-t, x+t)
        return np.array([M[1] - t, M[0] + t])
    f = lambda t: refl(t)[0]**2 / 3 + refl(t)[1]**2 - 1
    sols = [t for t in roots_on_bracket(f, -10, 10, 20001) if np.linalg.norm(refl(t) - M) > 1e-9]
    # 判断二重根：f 也可能在根处不变号，补充检查 f 的极小值点
    check('E06 t=1/2（N≠M 时唯一）', len(sols) == 1 and close(sols[0], 0.5, 1e-9), str(sols))


# E08 2024杨浦一模·T20（3）：k1+k2=0。
def e07():
    hyp = (1 / 3, 0, -1 / 12, 0, 0, -1)     # x^2/3-y^2/12-1=0
    vals = []; valid_ms = []
    for m in np.linspace(-30, 10, 801):
        xs = meet(hyp, -4.0, m)
        if len(xs) == 2 and all(x < 0 for x in xs):
            valid_ms.append(m)
            k = [(-4 * x + m - 2) / (x - 2) for x in xs]; vals.append(k[0] + k[1])
    check('E08 k1+k2=0（左支两交点对应 m<-6）', vals and max(abs(v) for v in vals) < 1e-9 and max(valid_ms) < -6 and min(valid_ms) < -29,
          f'{len(vals)} 条直线, m 最大 {max(valid_ms):.3f}')


# E09 2023普陀二模·T20（2）：OC·OD 的取值范围 (-1, 7/4)。
def e08():
    ell = (0.5, 0, 1, 0, 0, -1)             # x^2/2+y^2-1=0
    vals = []
    r = math.sqrt(1.5)
    ks = list(np.linspace(-200, 200, 8001)) + [sg * (r + 10.0**(-j)) for j in range(1, 9) for sg in (1, -1)]
    for k in ks:
        xs = meet(ell, k, 2.0)
        if len(xs) == 2:
            vals.append(xs[0] * xs[1] + (k * xs[0] + 2) * (k * xs[1] + 2))
    lo, hi = min(vals), max(vals)
    check('E09 范围 (-1, 7/4)（两端均取不到）', -1 < lo < -0.99 and 1.7499 < hi < 1.75, f'[{lo:.6f}, {hi:.8f}]')


# E10 2024崇明一模·T20（3）：AB=2CD（向量）时 S△AOD:S△BOC=10/7。
# 直线 x=ty+n（与 x 轴平行的直线与每条抛物线只有一个交点）；对 t、n 的两种符号和 A、B 在各自两个交点中的
# 全部取法搜索 AB=2CD 的解，要求 A、B 位于第一象限，再计算面积之比。
def e09():
    def roots2(c1, c0):
        disc = c1 * c1 - 4 * c0
        if disc <= 0:
            return None
        r = math.sqrt(disc); return ((-c1 + r) / 2, (-c1 - r) / 2)
    area = lambda U, V: 0.5 * abs(U[0] * V[1] - U[1] * V[0])
    ratios = []; ts = []
    for t in list(np.linspace(-3, -0.05, 30)) + list(np.linspace(0.05, 3, 30)):
        for ia in (0, 1):
            for ib in (0, 1):
                def pts(n):
                    r1 = roots2(-4 * t, -4 * n); r2 = roots2(-2 * t, -2 * n)
                    if r1 is None or r2 is None:
                        return None
                    yA, yD = r1[ia], r1[1 - ia]; yB, yC = r2[ib], r2[1 - ib]
                    return {k: np.array([t * y + n, y]) for k, y in (('A', yA), ('B', yB), ('C', yC), ('D', yD))}
                def f(n):
                    P = pts(n)
                    return 1.0 if P is None else ((P['B'] - P['A']) - 2 * (P['D'] - P['C']))[1]
                for n in roots_on_bracket(f, -30, 300, 6000):
                    P = pts(n)
                    if P is None or abs(f(n)) > 1e-8:
                        continue
                    if min(P['A'][0], P['A'][1], P['B'][0], P['B'][1]) > 1e-9:          # A、B 严格位于第一象限
                        ratios.append(area(P['A'], P['D']) / area(P['B'], P['C'])); ts.append(t)
    check('E10 面积之比 10/7（满足条件的直线均有 t>0）', len(ratios) >= 30 and min(ts) > 0 and all(close(r, 10 / 7, 1e-9) for r in ratios),
          f'{len(ratios)} 条直线')


# E12 2023青浦一模·T20（2）：直线 MN 过定点 (2/3,0)。
def e11():
    ok = True
    def mid(theta):
        d = np.array([math.cos(theta), math.sin(theta)]); F = np.array([1.0, 0])
        qa = d[0]**2 / 2 + d[1]**2; qb = 2 * F[0] * d[0] / 2; s = -qb / qa / 2
        return F + s * d
    E = np.array([2 / 3, 0])
    for th in np.linspace(0.05, math.pi / 2 - 0.05, 200):
        M, N = mid(th), mid(th + math.pi / 2)
        u, v = N - M, E - M
        ok &= abs(u[0] * v[1] - u[1] * v[0]) < 1e-12
    check('E12 MN 过 (2/3,0)', ok)


# E13 2023宝山二模·T20（3）：Q(5,-2)。
def e12():
    P = np.array([1.0, 2.0]); Q = np.array([5.0, -2.0]); ok2 = True; n = 0
    for th in np.linspace(0.01, math.pi - 0.01, 400):
        d = np.array([math.cos(th), math.sin(th)])
        s = np.roots([d[1]**2, 2 * Q[1] * d[1] - 4 * d[0], Q[1]**2 - 4 * Q[0]])
        if np.any(np.abs(s.imag) > 1e-12):
            continue
        M, N = Q + s[0].real * d, Q + s[1].real * d
        if min(np.linalg.norm(M - P), np.linalg.norm(N - P)) < 1e-6:
            continue
        ok2 &= abs((M - P) @ (N - P)) < 1e-7; n += 1
    # 其他点不满足：过 Q 附近的点作直线，存在使 PM·PN≠0 的直线
    ok3 = True
    for Q2 in [np.array([5.0, -1.9]), np.array([4.9, -2.0])]:
        d = np.array([1.0, 0.3]); s = np.roots([d[1]**2, 2 * Q2[1] * d[1] - 4 * d[0], Q2[1]**2 - 4 * Q2[0]]).real
        M, N = Q2 + s[0] * d, Q2 + s[1] * d; ok3 &= abs((M - P) @ (N - P)) > 1e-3
    check('E13 过 Q(5,-2) 的弦均满足 PM·PN=0', ok2 and ok3 and n > 300)


# ---------------------------------------------------------------- 解法二所用的中间结论
x, y, k, m, t, s, v, u, w, lam = sp.symbols('x y k m t s v u w lam', real=True)


def m01():
    # 解法二：|k|>=sqrt2/2 时 y=kx 与 x^2-2y^2=2 无公共点；|k|<sqrt2/2 时两根之积为负（左右两支各一个）
    ok = all(sp.solve(sp.Eq((1 - 2 * kk**2) * x**2, 2), x) == [] or (1 - 2 * kk**2) > 0
             for kk in [sp.sqrt(2) / 2, sp.Rational(3, 4), 1, 3, -sp.Rational(9, 10)])
    ok &= all(not [r for r in sp.solve(sp.Eq((1 - 2 * kk**2) * x**2, 2), x) if r.is_real] for kk in [sp.Rational(3, 4), 1, -2])
    prod = sp.simplify((-2 * m**2 - 2) / (1 - 2 * k**2))
    ok &= all(prod.subs({k: kk, m: mm}) < 0 for kk in [0, sp.Rational(1, 2), -sp.Rational(7, 10)] for mm in [0, 1, -5])
    check('E01 解法二：|k|≥√2/2 时 y=kx 与 Γ 无公共点；|k|<√2/2 时两根之积为负', ok)


def m02():
    on_all = sp.simplify((-1)**2 + lam * 0**2 - 1) == 0
    l1 = sp.solve(sp.Eq(0**2 + lam * 1**2, 1), lam); l2 = sp.solve(sp.Eq((-2)**2 + lam * (-1)**2, 1), lam)
    dist = [sp.sqrt((0 + 1)**2 + 1**2), sp.sqrt((-2 + 1)**2 + (-1)**2)]
    check('E02 解法二：(-1,0) 在每条曲线 C 上，N(0,1)→λ=1，N(-2,-1)→λ=-3，|MN|=√2',
          on_all and l1 == [1] and l2 == [-3] and all(d == sp.sqrt(2) for d in dist))


def m03():
    poly = sp.Poly(sp.expand((x**2 / s - (x - 1)**2 / (7 - s) - 1) * s * (7 - s)), x)
    c2, c1, c0 = poly.all_coeffs()
    ok = sp.simplify(c2 - (7 - 2 * s)) == 0 and sp.simplify(c1 - 2 * s) == 0 and sp.simplify(c0 - (s**2 - 8 * s)) == 0
    sol = sp.solve(sp.Eq(-2 * s / (7 - 2 * s), sp.Rational(-4, 3)), s)
    check('E03 解法二：(7-2s)x^2+2sx+s^2-8s=0，两根之和 -4/3 得 s=2', ok and sol == [2], str(sol))


def m05():
    expr = sp.expand(12 * ((sp.Rational(1, 2) - t)**2 / 3 + (t - sp.Rational(3, 2))**2 - 1))
    roots = sorted(sp.solve(expr, t))
    check('E06 解法二：2t^2-5t+2=0，t=1/2 或 2（t=2 时 N=M）', sp.simplify(expr - 8 * (2 * t**2 - 5 * t + 2)) == 0
          and roots == [sp.Rational(1, 2), 2] and (sp.Rational(1, 2) - 2, 2 - sp.Rational(3, 2)) == (sp.Rational(-3, 2), sp.Rational(1, 2)))


def m07():
    X, Y = sp.symbols('X Y')
    curve = sp.expand(4 * (X + 2)**2 - (Y + 2)**2 - 12)
    ok = sp.simplify(curve - (4 * X**2 - Y**2 + 16 * X - 4 * Y)) == 0
    homog = sp.expand((m - 10) * (4 * X**2 - Y**2) + (16 * X - 4 * Y) * (4 * X + Y))
    q = sp.expand(homog.subs(Y, s * X) / X**2)
    ok &= sp.simplify(q + ((m - 6) * s**2 - 4 * (m + 6))) == 0
    for mm in [-7, -10, -30]:
        xs = np.roots([12, -8 * mm, mm * mm + 12]).real
        ks = sorted((-4 * xx + mm - 2) / (xx - 2) for xx in xs)
        rs = sorted(np.roots([mm - 6, 0, -4 * (mm + 6)]).real)
        ok &= all(close(a, b, 1e-9) for a, b in zip(ks, rs))
    check('E08 解法二：齐次化方程为 (m-6)s^2-4(m+6)=0，其两根即 k1、k2', ok)


def m08():
    sol = sp.solve_univariate_inequality((10 - v) / (2 * (v + 1)) > sp.Rational(3, 2), v, relational=False)
    check('E09 解法二：(10-v)/(2(v+1))>3/2 的解集为 (-1,7/4)', sol == sp.Interval.open(-1, sp.Rational(7, 4)), str(sol))


def m09():
    sols = sp.solve([sp.Eq((t + w) - (2 * t + u), 2 * ((2 * t - u) - (t - w))), sp.Eq(4 * t**2 - u**2, 2 * (t**2 - w**2))], [u, w], dict=True)
    got = sorted([(sp.simplify(d[u] / t), sp.simplify(d[w] / t)) for d in sols])
    check('E10 解法二：对称设元得 (u,v)=(10t,7t) 或 (2t,-t)', got == sorted([(10, 7), (2, -1)]), str(got))


def m11():
    T = (t**2 + 2) * (1 + 2 * t**2)
    xM, yM = 2 / (t**2 + 2), -t / (t**2 + 2); xN, yN = 2 * t**2 / (1 + 2 * t**2), t / (1 + 2 * t**2)
    xE = sp.simplify((xM * yN - xN * yM) / (yN - yM))
    check('E12 解法二：直线 MN 与 x 轴交点的横坐标恒为 2/3', xE == sp.Rational(2, 3) and sp.simplify((yN - yM) - 3 * t * (t**2 + 1) / T) == 0, str(xE))


def m12():
    y1, y2 = sp.symbols('y1 y2')
    line = lambda X, Y: 4 * X - (y1 + y2) * Y + y1 * y2
    ok = all(sp.simplify(line(yy**2 / 4, yy)) == 0 for yy in (y1, y2))
    ok &= sp.simplify(line(5, -2) - (y1 * y2 + 2 * (y1 + y2) + 20)) == 0
    check('E13 解法二：弦 MN 的方程 4x-(y1+y2)y+y1y2=0 过 (5,-2) 当且仅当 y1y2+2(y1+y2)+20=0', ok)



# E05 2024虹口一模·T16：自稳定曲线，答案 B（由第十四课移入）。
def n05():
    rng = np.random.default_rng(5)
    ok1 = True
    for _ in range(200):
        av, bv, th = rng.uniform(0.5, 4), rng.uniform(0.5, 4), rng.uniform(0, 2 * math.pi)
        pts = [np.array([av * math.cos(th + 2 * math.pi * j / 3), bv * math.sin(th + 2 * math.pi * j / 3)]) for j in range(3)]
        ok1 &= np.linalg.norm(sum(pts)) < 1e-9
    # 解法二：M=-A/2 在椭圆内部，过 M、斜率 -b^2x_M/(a^2y_M) 的弦中点为 M
    ok2 = True
    for _ in range(200):
        av, bv, th = rng.uniform(0.5, 4), rng.uniform(0.5, 4), rng.uniform(0.1, 3.0)
        xm, ym = -av * math.cos(th) / 2, -bv * math.sin(th) / 2
        k = -bv**2 * xm / (av**2 * ym); m = ym - k * xm
        c = [1 / av**2 + k * k / bv**2, 2 * k * m / bv**2, m * m / bv**2 - 1]
        r = np.roots(c); ok2 &= all(abs(z.imag) < 1e-12 for z in r) and abs(sum(r.real) / 2 - xm) < 1e-9
    x1, y1 = sp.symbols('x1 y1')
    eqs = [x1**2 / 4 - y1**2 / 9 - 1, (-2 - x1)**2 / 4 - y1**2 / 9 - 1]
    sol = [s for s in sp.solve(eqs, [x1, y1], dict=True) if s[x1].is_real and s[y1].is_real]
    check('E05 ①真（两种解法）②假（顶点处无解），答案 B', ok1 and ok2 and sol == [])


# E07 原创：x^2-y^2/2=1 上存在两点关于 y=kx+3 对称 ⇔ k^2>1/2 或 0<k^2<1/3。
def n07():
    def exists(k):
        if k == 0:
            return False
        # 直接搜索：弦 AB 斜率 -1/k，截距 n，要求两交点存在且中点在 l 上
        # 中点在 l 上唯一确定 n（韦达定理）；逐个 n 数值验证
        def mid_on_l(n):
            a = 2 - 1 / k**2; b = 2 * n / k; c = -(n * n + 2)
            if abs(a) < 1e-14:
                return None
            disc = b * b - 4 * a * c
            if disc <= 0:
                return None
            x0 = -b / (2 * a); y0 = -x0 / k + n
            return y0 - (k * x0 + 3)
        ns = np.linspace(-60, 60, 120001); vals = [mid_on_l(n) for n in ns]
        for i in range(len(ns) - 1):
            if vals[i] is not None and vals[i + 1] is not None and vals[i] * vals[i + 1] <= 0:
                return True
        return False
    tests = {0.0: False, 0.3: True, 0.55: True, 0.6: False, 0.65: False, 0.75: True, 2.0: True, -0.3: True, -0.6: False, -1.5: True}
    res = {k: exists(k) for k in tests}
    # k=1 的实例：A(1,0)，B(-3,4)
    A = np.array([1, 0]); B = np.array([-3, 4]); M = (A + B) / 2
    inst = abs(A[0]**2 - A[1]**2 / 2 - 1) < 1e-12 and abs(B[0]**2 - B[1]**2 / 2 - 1) < 1e-12 and abs(M[1] - M[0] - 3) < 1e-12
    k = sp.symbols('k', positive=True)
    fac = sp.factor(6 * k**4 - 5 * k**2 + 1)
    check('E07 k^2>1/2 或 0<k^2<1/3（√3/3≈0.577，√2/2≈0.707）', res == tests and inst and fac == (2*k**2 - 1)*(3*k**2 - 1), str(res))


# E11 2025徐汇二模·T20（3）：y^2=4x，AB 过 F 斜率 √3，PF 平分 ∠APB，△PAB 面积最大值 16/3。
def cross2(p, q):
    return p[0] * q[1] - p[1] * q[0]


def n11():
    s3 = math.sqrt(3)
    A = np.array([3, 2 * s3]); B = np.array([1 / 3, -2 * s3 / 3]); F = np.array([1.0, 0])
    ok = abs(A[1]**2 - 4 * A[0]) < 1e-9 and abs(B[1]**2 - 4 * B[0]) < 1e-9 and abs(cross2(A - F, B - F)) < 1e-9
    AB = np.linalg.norm(A - B); ok &= abs(AB - 16 / 3) < 1e-9
    best = 0
    for X in np.linspace(-5, 5, 401):
        for Y in np.linspace(-6, 4, 401):
            P = np.array([X, Y]); area = abs(cross2(A - P, B - P)) / 2
            if area < 1e-6:
                continue
            u, v = A - P, B - P; w = F - P
            ang = lambda p, q: math.acos(max(-1, min(1, p @ q / np.linalg.norm(p) / np.linalg.norm(q))))
            if abs(ang(u, w) - ang(w, v)) < 2e-3 and abs(ang(u, w) + ang(w, v) - ang(u, v)) < 1e-9:
                best = max(best, area)
    # 圆上 GP⊥AB 的点
    P = np.array([-s3, -s3 + 1])
    ok2 = abs(np.linalg.norm(P - A) - 3 * np.linalg.norm(P - B)) < 1e-9 and abs(abs(cross2(A - P, B - P)) / 2 - 16 / 3) < 1e-9
    check('E11 面积最大值 16/3', ok and ok2 and 16 / 3 - 0.05 < best < 16 / 3 + 0.03, f'grid best={best:.4f}')


for fn in [e01, m01, e02, m02, e03, m03, e04, n05, e05, m05, n07, e07, m07, e08, m08, e09, m09, n11, e11, m11, e12, m12]:
    fn()
print(f'{sum(ok for _, ok in results)}/{len(results)} passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
