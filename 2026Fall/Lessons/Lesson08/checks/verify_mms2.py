#!/usr/bin/env python3
"""第八课 MMS2 例题答案的独立验算。

每道例题从题干条件出发，用数值或符号计算重新求出答案，不引用讲义中的推导结论。
运行：python3 Lessons/Lesson08/checks/verify_mms2.py
"""
import math
import numpy as np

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


def angle(u, v):
    u, v = np.asarray(u, float), np.asarray(v, float)
    return math.acos(max(-1.0, min(1.0, u @ v / np.linalg.norm(u) / np.linalg.norm(v))))


def cross(u, v):
    return u[0] * v[1] - u[1] * v[0]


def line_conic(p, d, A, C, F=-1.0):
    """直线 p+s d 与二次曲线 A x^2 + C y^2 + F = 0 的交点参数 s。"""
    qa = A * d[0]**2 + C * d[1]**2; qb = 2 * (A * p[0] * d[0] + C * p[1] * d[1]); qc = A * p[0]**2 + C * p[1]**2 + F
    if abs(qa) < 1e-14:
        return [-qc / qb]
    disc = qb * qb - 4 * qa * qc
    if disc < 0:
        return []
    return [(-qb - math.sqrt(disc)) / (2 * qa), (-qb + math.sqrt(disc)) / (2 * qa)]


# E01 原创：x^2/16+y^2/7=1，角 F1PF2=π/3，面积 7sqrt3/3。
def e01():
    F1, F2 = np.array([-3.0, 0]), np.array([3.0, 0])
    P = lambda t: np.array([4 * math.cos(t), math.sqrt(7) * math.sin(t)])
    ts = roots_on_bracket(lambda t: angle(F1 - P(t), F2 - P(t)) - math.pi / 3, 1e-4, math.pi - 1e-4)
    areas = [0.5 * abs(cross(F1 - P(t), F2 - P(t))) for t in ts]
    check('E01 面积 7sqrt3/3', ts and all(close(s, 7 * math.sqrt(3) / 3, 1e-9) for s in areas), str(areas))


# E02 原创：椭圆上存在 P 使 |PF1|=2|PF2|，离心率范围 [1/3,1)。
def e02():
    def exists(e):
        a = 1.0; c = e; b = math.sqrt(1 - e * e); F1, F2 = np.array([-c, 0]), np.array([c, 0])
        vals = [np.linalg.norm(np.array([a * math.cos(t), b * math.sin(t)]) - F1)
                - 2 * np.linalg.norm(np.array([a * math.cos(t), b * math.sin(t)]) - F2) for t in np.linspace(0, math.pi, 20001)]
        return min(vals) <= 1e-12 and max(vals) >= -1e-12
    tests = {0.1: False, 0.3: False, 0.333: False, 1 / 3: True, 0.34: True, 0.5: True, 0.9: True, 0.999: True}
    res = {e: exists(e) for e in tests}
    check('E02 存在 P 当且仅当 e>=1/3', all(res[e] == v for e, v in tests.items()), str({round(e, 4): v for e, v in res.items()}))


# E03 2025闵行一模·T10：AF2·BF2=4。
def e03():
    a2, b2 = 4.0, 2.0; c = math.sqrt(2); F1, F2 = np.array([-c, 0]), np.array([c, 0]); vals = []
    for t in np.linspace(0, 2 * math.pi, 200001):
        A = np.array([2 * math.cos(t), math.sqrt(2) * math.sin(t)])
        if abs((F1 - A) @ (F2 - A)) < 1e-12:
            vals.append(A)
    # 精确求 A：(F1-A)·(F2-A)=0 等价于 x^2+y^2=2，与椭圆联立得 A=(0,±sqrt2)
    res = []
    for A in [np.array([0, math.sqrt(2)]), np.array([0, -math.sqrt(2)])]:
        assert close((F1 - A) @ (F2 - A), 0, 1e-12)
        d = F1 - A; ss = line_conic(A, d, 1 / a2, 1 / b2)
        s = [x for x in ss if abs(x) > 1e-9][0]; B = A + s * d
        res.append((F2 - A) @ (F2 - B))
    check('E03 AF2·BF2=4', all(close(r, 4, 1e-9) for r in res), str(res))


# E04 2023长宁一模·T12：周长 8sqrt3/3。
def e04():
    def setup(a):
        c = math.sqrt(a * a - 1); F1, F2, A = np.array([-c, 0]), np.array([c, 0]), np.array([0, 1.0])
        return c, F1, F2, A
    # l 过 F1 且是 AF2 的垂直平分线：要求 F1 到 A、F2 等距
    a = bisect(lambda a: np.linalg.norm(setup(a)[1] - setup(a)[3]) - np.linalg.norm(setup(a)[1] - setup(a)[2]), 1.01, 5)
    c, F1, F2, A = setup(a)
    mid = (A + F2) / 2; d = np.array([-(F2 - A)[1], (F2 - A)[0]])
    assert abs(cross(mid - F1, d)) < 1e-12         # F1 在中垂线上
    ss = line_conic(F1, d, 1 / a**2, 1.0); B, C = F1 + ss[0] * d, F1 + ss[1] * d
    per = np.linalg.norm(A - B) + np.linalg.norm(B - C) + np.linalg.norm(C - A)
    check('E04 周长 8sqrt3/3', close(per, 8 * math.sqrt(3) / 3, 1e-9), f'a={a:.9f}')


# E07 2023徐汇二模·T9：F 到渐近线的距离 sqrt3/2。
def e07():
    def area(a):
        b2 = 1 - a * a; y = math.sqrt(b2 * (1 / a**2 - 1))   # x=-1 代入双曲线
        return 0.5 * 2 * y * 1
    sols = roots_on_bracket(lambda a: area(a) - 1.5, 0.01, 0.99)
    a = sols[0]; b = math.sqrt(1 - a * a)
    dist = abs(b * (-1) - a * 0) / math.hypot(b, a)          # F(-1,0) 到 bx-ay=0 的距离
    check('E07 距离 sqrt3/2（a 唯一）', len(sols) == 1 and close(dist, math.sqrt(3) / 2, 1e-9), f'a={a:.9f}')


# E05 2023杨浦二模·T10：等边三角形 ABF2，e=sqrt7。
def e05():
    a = 1.0
    def tri(c, k):
        b2 = c * c - 1; F1, F2 = np.array([-c, 0]), np.array([c, 0]); d = np.array([1.0, k]) / math.hypot(1, k)
        ss = line_conic(F1, d, 1.0, -1 / b2)
        if len(ss) < 2:
            return None
        P = [F1 + s * d for s in ss]
        A = [p for p in P if p[0] < 0]; B = [p for p in P if p[0] > 0]
        if len(A) != 1 or len(B) != 1:
            return None
        return A[0], B[0], F2
    best = None
    for c in np.linspace(1.5, 4.5, 301):
        for k in np.linspace(0.01, 0.99, 197):
            r = tri(c, k)
            if r is None:
                continue
            A, B, F2 = r; s = [np.linalg.norm(A - B), np.linalg.norm(B - F2), np.linalg.norm(F2 - A)]
            err = max(s) - min(s)
            if best is None or err < best[0]:
                best = (err, c, k)
    # 在最佳点附近用牛顿法细化：解 |AB|=|BF2|=|AF2|
    cc, kk = best[1], best[2]
    def F(v):
        A, B, F2 = tri(*v); return np.array([np.linalg.norm(A - B) - np.linalg.norm(B - F2), np.linalg.norm(B - F2) - np.linalg.norm(F2 - A)])
    v = np.array([cc, kk])
    for _ in range(50):
        J = np.zeros((2, 2)); h = 1e-7; f0 = F(v)
        for j in range(2):
            dv = np.zeros(2); dv[j] = h; J[:, j] = (F(v + dv) - f0) / h
        v = v - np.linalg.solve(J, f0)
    check('E05 e=sqrt7', close(v[0] / a, math.sqrt(7), 1e-8) and np.max(np.abs(F(v))) < 1e-10, f'c={v[0]:.9f}, k={v[1]:.9f}')


# E06 2024浦东二模·T11：角 F1MF2=2π/3，|OM|=sqrt21 b/3，e=sqrt6/2。
def e06():
    b = 1.0
    def ratio(a):
        c = math.sqrt(a * a + b * b); F1, F2 = np.array([-c, 0]), np.array([c, 0])
        M = lambda u: np.array([a * math.cosh(u), b * math.sinh(u)])
        us = roots_on_bracket(lambda u: angle(F1 - M(u), F2 - M(u)) - 2 * math.pi / 3, 1e-6, 8, 2000)
        if not us:
            return None
        return np.linalg.norm(M(us[0])) - math.sqrt(21) / 3 * b
    sols = roots_on_bracket(lambda a: ratio(a) if ratio(a) is not None else 1.0, 0.2, 5, 500)
    es = [math.sqrt(a * a + 1) / a for a in sols]
    check('E06 e=sqrt6/2（唯一）', len(es) == 1 and close(es[0], math.sqrt(6) / 2, 1e-7), str(es))


# E08 2025浦东一模·T9：面积 3sqrt3/2。
def e08():
    F1, F2 = np.array([-2.0, 0]), np.array([2.0, 0]); out = []
    for k in (math.sqrt(3), -math.sqrt(3)):
        d = np.array([1.0, k]); ss = line_conic(F2, d, 1.0, -1 / 3)
        for s in ss:
            P = F2 + s * d
            if P[0] > 0 and P[1] > 0:
                out.append(0.5 * abs(cross(F1 - P, F2 - P)))
    check('E08 面积 3sqrt3/2（第一象限内唯一）', len(out) == 1 and close(out[0], 3 * math.sqrt(3) / 2, 1e-9), str(out))


# E09 2024宝山二模·T10：e=2sqrt3/3。
def e09():
    b = 1.0
    def ang(a):
        A = np.array([a, 0]); d = np.array([a, b]) / math.hypot(a, b)     # 渐近线 y=(b/a)x 过原点
        # 圆 (x-a)^2+y^2=b^2 与渐近线的交点
        s = np.roots([1, -2 * (A @ d), A @ A - b * b]); P = [s_ * d for s_ in s.real]
        return angle(P[0] - A, P[1] - A) - math.pi / 3
    sols = roots_on_bracket(ang, 0.05, 20, 4000)
    es = [math.hypot(a, b) / a for a in sols]
    check('E09 e=2sqrt3/3（唯一）', len(es) == 1 and close(es[0], 2 * math.sqrt(3) / 3, 1e-8), str(es))


# E12 2022崇明一模·T11：x^2-y^2/b^2=1，以 O 为顶点、F2 为焦点的抛物线 y^2=4cx，角 PF1F2=45°，准线 x=-1-sqrt2。
def e12():
    def g(b):
        c = math.sqrt(1 + b * b)
        # 第一象限交点：x^2 - 4cx/b^2 = 1
        xs = [r.real for r in np.roots([1.0, -4 * c / b**2, -1.0]) if abs(r.imag) < 1e-12 and r.real > 0]
        x = xs[0]; P = np.array([x, 2 * math.sqrt(c * x)])
        return math.atan2(P[1], P[0] + c) - math.pi / 4, c
    # 从 F1 看抛物线（准线过 F1），角 PF1F2 的最大值为 45°，只在切点 (c,2c) 处取得，
    # 故 g(b)<=0，等号只在一个 b 处成立（二重根，不变号）：在网格上求最大值点并细化
    bs = np.linspace(0.05, 20, 40001)
    vals = [g(b)[0] for b in bs]
    i0 = int(np.argmax(vals)); lo, hi = bs[max(i0 - 1, 0)], bs[min(i0 + 1, len(bs) - 1)]
    for _ in range(200):                                   # 三分法求最大值点
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if g(m1)[0] < g(m2)[0]: lo = m1
        else: hi = m2
    b0 = (lo + hi) / 2; c0 = g(b0)[1]
    others = [v for b, v in zip(bs, vals) if abs(b - b0) > 1e-2]
    bx = math.sqrt(2 + 2 * math.sqrt(2))                       # c=1+sqrt2 对应的 b
    check('E12 准线 x=-1-sqrt2（唯一）', abs(g(b0)[0]) < 1e-10 and abs(g(bx)[0]) < 1e-12 and max(others) < -1e-8 and close(-c0, -1 - math.sqrt(2), 1e-5),
          f'c0={c0:.9f}, g={g(b0)[0]:.1e}')


# E10 2023长宁二模·T20（2）：y^2=4x 的焦点弦 |AB|=5，中点到 x 轴的距离为 1。
def e10():
    F = np.array([1.0, 0])
    def chord(th):
        d = np.array([math.cos(th), math.sin(th)])
        s = np.roots([d[1]**2, -4 * d[0], -4]).real      # (s sin)^2 = 4(1 + s cos)
        return F + s[0] * d, F + s[1] * d
    ths = roots_on_bracket(lambda th: np.linalg.norm(chord(th)[0] - chord(th)[1]) - 5, 0.05, math.pi - 0.05, 4000)
    out = [abs((chord(th)[0] + chord(th)[1])[1] / 2) for th in ths]
    check('E10 中点到 x 轴的距离为 1（两条弦）', len(ths) == 2 and all(close(v, 1, 1e-9) for v in out), str(out))


# E13 2022嘉定一模·T9：焦距 sqrt5。
def e13():
    p = bisect(lambda p: (1 + p / 2) - 5, 0.1, 50)            # M(1,m) 到焦点 (p/2,0) 的距离：由坐标直接计算
    for m in (math.sqrt(2 * p), -math.sqrt(2 * p)):
        assert close(math.hypot(1 - p / 2, m), 5, 1e-9)
    res = []
    for m in (math.sqrt(2 * p), -math.sqrt(2 * p)):
        kAM = m / 2
        # 渐近线 y=±b x，与 AM 垂直：(±b)·kAM=-1
        for sgn in (1, -1):
            b = -1 / (sgn * kAM)
            if b > 0:
                res.append(2 * math.sqrt(1 + b * b))
    check('E13 焦距 sqrt5', res and all(close(r, math.sqrt(5), 1e-9) for r in res), f'p={p}, {res}')


# E11 2021青浦一模·T20（1）改编：(1) y^2=4x；(2) |PA|+|PF| 最小值 4，P(1,2)。
def e11():
    rng = np.random.default_rng(3); ok = True
    for _ in range(2000):
        x, y = rng.uniform(-10, 10), rng.uniform(-10, 10)
        cond = abs(abs(x + 2) - math.hypot(x - 1, y) - 1) < 1e-12
        on = abs(y * y - 4 * x) < 1e-12
        ok &= (cond == on)
    for y in np.linspace(-10, 10, 2001):                      # 抛物线上的点都满足原条件
        x = y * y / 4; ok &= close(abs(x + 2) - math.hypot(x - 1, y), 1, 1e-9)
    # x<-2 时原条件无解：|x+2|-1 < |x-1| <= sqrt((x-1)^2+y^2)
    ok &= all(abs(x + 2) - 1 < abs(x - 1) for x in np.linspace(-50, -2.0001, 1000))
    vals = [(math.hypot(y * y / 4 - 3, y - 2) + math.hypot(y * y / 4 - 1, y), y) for y in np.linspace(-10, 10, 200001)]
    m = min(vals)
    check('E11 轨迹 y^2=4x；最小值 4，P(1,2)', ok and close(m[0], 4, 1e-8) and close(m[1], 2, 1e-3), f'{m}')


for fn in [e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13]:
    fn()
print(f'{sum(ok for _, ok in results)}/{len(results)} passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
