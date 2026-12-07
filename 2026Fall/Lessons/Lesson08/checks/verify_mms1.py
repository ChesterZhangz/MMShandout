#!/usr/bin/env python3
"""第八课 MMS1 例题答案的独立验算。

每道例题从题干条件出发，用数值或符号计算重新求出答案，不引用讲义中的推导结论。
运行：python3 Lessons/Lesson08/checks/verify_mms1.py
"""
import math
import numpy as np
import sympy as sp


def brentq(f, lo, hi, tol=1e-14, maxit=200):
    """二分法求根（f(lo) 与 f(hi) 异号）。"""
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

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS' if ok else 'FAIL'), name, detail)


def close(x, y, tol=1e-9):
    return abs(x - y) < tol


def angle(u, v):
    u, v = np.asarray(u, float), np.asarray(v, float)
    return math.acos(max(-1.0, min(1.0, u @ v / np.linalg.norm(u) / np.linalg.norm(v))))


def roots_on_bracket(f, lo, hi, n=4000):
    xs = np.linspace(lo, hi, n)
    vals = [f(x) for x in xs]
    out = []
    for i in range(n - 1):
        if vals[i] == 0:
            out.append(xs[i])
        elif vals[i] * vals[i + 1] < 0:
            out.append(brentq(f, xs[i], xs[i + 1]))
    return out


# E01 2023虹口二模·T11：双曲线 x^2/a^2-y^2/b^2=1，F(2,0)，过原点的直线交左右两支于 M、N，
# FM·FN=0，|FM|+|FN|=2sqrt5，求方程。
def e01():
    def total(a2):
        b2 = 4 - a2
        # FM·FN=0 且 N=-M  <=> |OM|=2；M 在左支上：x^2+y^2=4，x^2/a2-y^2/b2=1
        x2 = a2 * (1 + 4 / b2) / (1 + a2 / b2)
        y2 = 4 - x2
        if y2 < 0:
            return None
        M = np.array([-math.sqrt(x2), math.sqrt(y2)]); N = -M; F = np.array([2.0, 0])
        assert close((M - F) @ (N - F), 0, 1e-9)
        return np.linalg.norm(M - F) + np.linalg.norm(N - F)
    sols = roots_on_bracket(lambda a2: (total(a2) or 0) - 2 * math.sqrt(5), 0.05, 3.95)
    check('E01 a^2=3, b^2=1 (唯一)', len(sols) == 1 and close(sols[0], 3, 1e-7), str(sols))


# E02 2023崇明一模·T12：共焦点，离心率互为倒数，角 F1PF2=π/6，求双曲线离心率。
def e02():
    def ang(e):
        c = 1.0; A = c * e; a = c / e                      # 椭圆长半轴 A=c/(1/e)，双曲线实半轴 a=c/e
        B2 = A * A - c * c; b2 = c * c - a * a
        # 交点：x^2/A^2+y^2/B2=1，x^2/a^2-y^2/b2=1
        X, Y = sp.symbols('X Y', positive=True)
        sol = sp.solve([X / A**2 + Y / B2 - 1, X / a**2 - Y / b2 - 1], [X, Y], dict=True)[0]
        P = np.array([math.sqrt(float(sol[X])), math.sqrt(float(sol[Y]))])
        return angle(np.array([-1.0, 0]) - P, np.array([1.0, 0]) - P)
    sols = roots_on_bracket(lambda e: ang(e) - math.pi / 6, 1.01, 20, 600)
    check('E02 e=2+sqrt3（唯一）', len(sols) == 1 and close(sols[0], 2 + math.sqrt(3), 1e-7), str(sols))


# E03 2023虹口一模·T12：|AF1|=2|AF2|，角 AF1F2=角 F1BF2，判断①②③④，答案①④。
def e03():
    a = 1.0
    def gap(c):
        b2 = c * c - a * a; F1 = np.array([-c, 0]); F2 = np.array([c, 0])
        # A 在右支上，|AF2|=2a：(x-c)^2+y^2=4 与双曲线联立，取 x>0、y>0
        # (x-c)^2 + b2(x^2-1) = 4
        xs = [r.real for r in np.roots([1 + b2, -2 * c, c * c - b2 - 4]) if abs(r.imag) < 1e-12 and r.real >= 1]
        xa = xs[0]; A = np.array([xa, math.sqrt(b2 * (xa * xa - 1))])
        d = F2 - A; d /= np.linalg.norm(d)
        # 直线 A->F2 与双曲线的另一交点 B
        qa = d[0]**2 - d[1]**2 / b2; qb = 2 * (A[0] * d[0] - A[1] * d[1] / b2); qc = A[0]**2 - A[1]**2 / b2 - 1
        s = -qb / qa
        B = A + s * d
        return angle(F2 - F1, A - F1) - angle(F1 - B, F2 - B), A, B, F1, F2
    # |AF2|=2a 要求 c-a<=2a，即 c<=3；题设要求 B 也在右支上（B 的横坐标为正），
    # 在满足该条件的 c 中求根并确认唯一
    cs = [c for c in roots_on_bracket(lambda c: gap(c)[0], 1.05, 2.999, 800) if gap(c)[2][0] > 0]
    assert len(cs) == 1, cs
    c = cs[0]
    _, A, B, F1, F2 = gap(c)
    e = c / a; b = math.sqrt(c * c - a * a)
    s1 = close(e, 2, 1e-8); s2 = close(b / a, math.sqrt(2), 1e-6); s3 = close(np.linalg.norm(A - B), 6 * a, 1e-6)
    u, v = A - F1, F2 - F1; area = 0.5 * abs(u[0] * v[1] - u[1] * v[0]); s4 = close(area, math.sqrt(15) * a * a, 1e-7)
    check('E03 c=2a；①真②假③假④真', s1 and not s2 and not s3 and s4 and close(np.linalg.norm(A - B), 8, 1e-7),
          f'c={c:.9f}, |AB|={np.linalg.norm(A-B):.6f}, S={area:.6f}')


# E06 2024长宁二模·T10：y^2=4x，MN⊥l，角 NFM=30°，求 x_M。
def e06():
    def f(x):
        M = np.array([x, 2 * math.sqrt(x)]); N = np.array([-1.0, M[1]]); F = np.array([1.0, 0])
        return angle(N - F, M - F) - math.pi / 6
    sols = roots_on_bracket(f, 1e-6, 50, 20000)
    check('E06 x_M=1/3（唯一）', len(sols) == 1 and close(sols[0], 1 / 3, 1e-9), str(sols))


# E07 2023青浦二模·T11：F1M∥F2N，|F2N|:|F2M|:|F1M|=1:2:3，求离心率。
def e07():
    a = 2.5   # 取 |F2N|=1，则 |F1M|=3，|F2M|=2，2a=5
    def ray_hit(p, d, b):
        A = d[0]**2 / a**2 + d[1]**2 / b**2; B = 2 * (p[0] * d[0] / a**2 + p[1] * d[1] / b**2)
        C = p[0]**2 / a**2 + p[1]**2 / b**2 - 1
        return (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
    def g(e, sign):
        c = a * e; b = math.sqrt(a * a - c * c)
        x = (3 - a) / e                                   # |F1M|=a+ex=3 ，且 |F2M|=2a-3=2 自动成立
        M = np.array([x, b * math.sqrt(1 - x * x / a**2)])
        d = (M - np.array([-c, 0])) / 3 * sign            # F2N 与 F1M 同向(sign=1) 或反向(sign=-1)
        return ray_hit(np.array([c, 0.0]), d, b) - 1
    sols = []
    for sign in (1, -1):
        for e in roots_on_bracket(lambda e: g(e, sign), 0.21, 0.999, 3000):
            sols.append((sign, e))
    check('E07 e=sqrt10/5（同向，唯一）', len(sols) == 1 and sols[0][0] == 1 and close(sols[0][1], math.sqrt(10) / 5, 1e-8), str(sols))


# E09 2022长宁二模·T11：过 F2 斜率 -sqrt5/2 的直线交左支于 A，(F1F2+F1A)·F2A=0，渐近线 y=±2sqrt2 x。
def e09():
    a = 1.0
    def g(c):
        b2 = c * c - 1; F1 = np.array([-c, 0.0]); F2 = np.array([c, 0.0])
        d = np.array([-2.0, math.sqrt(5)]) / 3                 # 斜率 -sqrt5/2 的方向（指向左上方）
        # F2 + s d 代入 x^2 - y^2/b2 = 1
        qa = d[0]**2 - d[1]**2 / b2; qb = 2 * F2[0] * d[0]; qc = F2[0]**2 - 1
        disc = qb * qb - 4 * qa * qc
        if disc < 0 or abs(qa) < 1e-14:
            return None
        pts = [F2 + s * d for s in ((-qb - math.sqrt(disc)) / (2 * qa), (-qb + math.sqrt(disc)) / (2 * qa))]
        left = [P for P in pts if P[0] < 0]
        if len(left) != 1:
            return None
        A = left[0]
        return ((F2 - F1) + (A - F1)) @ (A - F2)
    grid = np.linspace(1.05, 12, 6000)
    vals = [(c, g(c)) for c in grid]
    roots = []
    for (c1, v1), (c2, v2) in zip(vals, vals[1:]):
        if v1 is not None and v2 is not None and v1 * v2 < 0:
            roots.append(brentq(lambda c: g(c), c1, c2))
    ok = len(roots) == 1 and close(roots[0], 3.0, 1e-9)
    b = math.sqrt(roots[0]**2 - 1) if roots else float('nan')
    check('E09 c=3a，渐近线斜率 ±2sqrt2（唯一）', ok and close(b / a, 2 * math.sqrt(2), 1e-8), str(roots))


# E11 2025普陀二模·T15：选 D。
def e11():
    opts = {'A': math.sqrt(5) / 2, 'B': math.sqrt(6) / 2, 'C': math.sqrt(7) / 2, 'D': math.sqrt(11) / 2}
    good = []
    for key, e in opts.items():
        a = 1.0; c = e * a; b = math.sqrt(c * c - a * a); found = False
        for sgn in (1, -1):
            x0 = -a * a / c; y0 = sgn * a * b / c            # l 过 F(-c,0) 且 |OM|=a
            # l: x0 x + y0 y = a^2 与双曲线的交点
            X = np.linspace(a, 60, 200001)
            Y = (a * a - x0 * X) / y0
            G = X**2 / a**2 - Y**2 / b**2 - 1
            idx = np.where(np.sign(G[:-1]) != np.sign(G[1:]))[0]
            for i in idx:
                xr = brentq(lambda x: x**2 / a**2 - ((a * a - x0 * x) / y0)**2 / b**2 - 1, X[i], X[i + 1])
                yr = (a * a - x0 * xr) / y0
                if xr > 0 and yr > 0:
                    found = True
        if found:
            good.append(key)
    check('E11 只有 D 满足条件', good == ['D'], str(good))


# E12 2022浦东二模·T10：b 的取值范围 [2,+∞)。
def e12():
    def exists(b):
        c2 = 4 + b * b
        # P=(2cosh u, b sinh u)，Q=-P，FP·FQ=c^2-|OP|^2，在 u∈[0,∞) 上连续，u=0 时最大
        vals = [c2 - (4 * math.cosh(u)**2 + b * b * math.sinh(u)**2) for u in np.linspace(0, 6, 6001)]
        return max(vals) >= 4 - 1e-12 and min(vals) <= 4
    tests = {1.0: False, 1.9: False, 1.999: False, 2.0: True, 2.5: True, 7.0: True}
    check('E12 b>=2 时存在，b<2 时不存在', all(exists(b) == v for b, v in tests.items()))


# E10 2025虹口一模·T10：e=sqrt2+1。
def e10():
    def g(a):
        c = 1.0; b2 = c * c - a * a
        # 抛物线 y^2=4x 与双曲线 x^2/a^2-y^2/b2=1 在第一象限的交点
        xs = [r.real for r in np.roots([1 / a**2, -4 / b2, -1]) if abs(r.imag) < 1e-12 and r.real > 0]
        x = xs[0]; P = np.array([x, 2 * math.sqrt(x)])
        return angle(np.array([2.0, 0]), P - np.array([-1.0, 0])) - math.pi / 4
    # 从 F1 看抛物线 y^2=4x 上各点，角 PF1F2 的最大值为 45°（在切点 (1,2) 处取得），
    # 故 g(a)<=0，且等号只在 a=sqrt2-1 处成立（二重根，不变号），用最大值点验证唯一性
    a0 = math.sqrt(2) - 1
    grid = [a for a in np.linspace(0.01, 0.99, 9801) if abs(a - a0) > 1e-3]
    check('E10 e=sqrt2+1（唯一）', abs(g(a0)) < 1e-12 and max(g(a) for a in grid) < -1e-8, f'g(a0)={g(a0):.2e}')


# E04 2023闵行二模·T11：P 的横坐标范围 [7/6,15/2]。
def e04():
    def ok(t):
        P = np.array([t, math.sqrt(8 * t)]); d = np.linalg.norm(P - np.array([2.0, 0]))
        pm = np.linalg.norm(P - np.array([4.0, 0]))
        return d - 1 - 1e-12 <= pm <= d + 1 + 1e-12
    grid = np.linspace(0, 20, 200001)
    good = [t for t in grid if ok(t)]
    check('E04 范围 [7/6, 15/2]', close(min(good), 7 / 6, 2e-4) and close(max(good), 7.5, 2e-4) and ok(7 / 6) and ok(7.5)
          and all(ok(t) for t in np.linspace(7 / 6, 7.5, 1000)), f'{min(good):.5f}, {max(good):.5f}')


# E05 原创：x^2/4+y^2/3=1，P 不在 x 轴上，S/(|PF1||PF2|) 的范围 (0, sqrt3/4]。
def e05():
    F1 = np.array([-1.0, 0]); F2 = np.array([1.0, 0])
    vals = []
    for th in np.linspace(1e-4, math.pi - 1e-4, 20001):
        P = np.array([2 * math.cos(th), math.sqrt(3) * math.sin(th)])
        S = abs(P[1]) * 1.0
        vals.append(S / (np.linalg.norm(P - F1) * np.linalg.norm(P - F2)))
    check('E05 范围 (0, sqrt3/4]（短轴端点处取最大值）', close(max(vals), math.sqrt(3) / 4, 1e-9) and min(vals) < 1e-3 and min(vals) > 0,
          f'{min(vals):.2e}, {max(vals):.10f}')


# E08 原创：y^2=2px，|AF|=2|BF|，S△OAB=3sqrt2/2，|AB|=9/2。
def e08():
    def pts(p, t):
        r = np.roots([1, -2 * p * t, -p * p]); ys = sorted(r.real)   # x=ty+p/2 代入 y^2=2px
        return [np.array([y * y / (2 * p), y]) for y in ys]
    def ratio(t):   # p=1 时较长焦半径与较短焦半径之比（比值与 p 无关）
        B, A = pts(1.0, t); F = np.array([0.5, 0]); a, b = np.linalg.norm(A - F), np.linalg.norm(B - F)
        return max(a, b) / min(a, b)
    ts = [brentq(lambda t: ratio(t) - 2, 1e-6, 10), -brentq(lambda t: ratio(t) - 2, 1e-6, 10)]
    out = []
    for tt in ts:
        def area(p):
            B, A = pts(p, tt); return abs(A[0] * B[1] - A[1] * B[0]) / 2
        p0 = brentq(lambda p: area(p) - 3 * math.sqrt(2) / 2, 0.01, 20)
        B, A = pts(p0, tt); out.append((p0, np.linalg.norm(A - B)))
    check('E08 |AB|=9/2（p=2，两种倾斜方向）', all(close(p0, 2, 1e-8) and close(L, 4.5, 1e-8) for p0, L in out), str(out))


for fn in [e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12]:
    fn()
print(f'{sum(ok for _, ok in results)}/{len(results)} passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
