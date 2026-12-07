#!/usr/bin/env python3
"""第八课 MMS2（应用题与数学建模）例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、逐期模拟、几何构造与精确符号计算），
再与讲义答案比较；近似值按题目要求的精度检验。运行（在 2027Winter/ 下）：
    python3 Lessons/Lesson08/checks/verify_mms2.py
"""
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []
D = math.pi / 180


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def bisect(f, a, b, it=200):
    fa = f(a)
    for _ in range(it):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0):
            a, fa = m, f(m)
        else:
            b = m
    return (a + b) / 2


# ---------------------------------------------------------------- E01 2020上海高考·T19
def e01():
    def v(x, k):
        return 100 - 135 * (1 / 3) ** (80 / x) if x < 40 else -k * (x - 40) + 85
    xs = np.linspace(1e-3, 80, 200001)
    ok = True
    for k in (0.01, 0.5, 7 / 8, 3.0):
        for x in xs:
            if abs(x - 80 / 3) < 1e-3:
                continue
            if (v(x, k) > 95) != (x < 80 / 3):
                ok = False
                break
    check('E01(1) v>95 ⇔ 0<x<80/3（对多个 k>0 采样）', ok)
    k = sp.Rational(85 - 50, 40)
    q = lambda x: x * v(x, float(k))
    qs = np.array([q(x) for x in xs])
    i = int(qs.argmax())
    X = sp.symbols('X')
    qexact = sp.expand(X * (-k * (X - 40) + 85))
    xv = sp.solve(sp.diff(qexact, X), X)[0]
    check('E01(2) k=7/8，q 最大值 28800/7，在 x=480/7 取得',
          k == sp.Rational(7, 8) and xv == sp.Rational(480, 7) and qexact.subs(X, xv) == sp.Rational(28800, 7)
          and abs(qs.max() - 28800 / 7) < 1e-3 and abs(xs[i] - 480 / 7) < 1e-2,
          f'采样最大值 {qs.max():.4f}')
    check('E01(2) 第一段 q<4000', qs[xs < 40].max() < 4000)


# ---------------------------------------------------------------- E02 2025青浦二模·T11
def e02():
    vs = np.linspace(0.01, 300, 3000001)
    N = 1000 * vs / (4.8 + 3.2 + 0.6522 * vs + 0.01 * vs ** 2)   # 1 小时行驶 1000v 米，车头间距 4.8+d 米
    Nmax = N.max()
    exact = 1000 / (0.4 * math.sqrt(2) + 0.6522)
    check('E02 N 的最大值≈821.095，取不大于它的最大整数为 821',
          abs(Nmax - exact) < 1e-6 and math.floor(Nmax) == 821 and round(Nmax) == 821
          and abs(vs[N.argmax()] - 20 * math.sqrt(2)) < 1e-3, f'Nmax={Nmax:.4f}')


# ---------------------------------------------------------------- E03 2023上海高考·T11
def e03():
    th = np.linspace(1e-4, math.pi / 2 - 1e-4, 2000001)
    W = 4 * (1.025 - np.cos(th)) / np.sin(th)
    t0 = th[W.argmin()]
    check('E03 体力最小时 θ=arctan(9/40)（≈12.68°），最小值 0.9',
          abs(t0 - math.atan(9 / 40)) < 1e-5 and abs(W.min() - 0.9) < 1e-9
          and abs(math.acos(40 / 41) - math.atan(9 / 40)) < 1e-12, f'θ0={t0 / D:.4f}°')
    t = sp.symbols('t', positive=True)
    expr = (sp.Rational(41, 40) * (1 + t ** 2) - (1 - t ** 2)) / (2 * t)
    check('E03 解法二：t=tan(θ/2) 时式子为 1.0125t+0.0125/t，最小值 0.225 在 t=1/9',
          sp.simplify(expr - (sp.Rational(81, 80) * t + sp.Rational(1, 80) / t)) == 0
          and sp.solve(sp.diff(expr, t), t) == [sp.Rational(1, 9)]
          and expr.subs(t, sp.Rational(1, 9)) == sp.Rational(9, 40))


# ---------------------------------------------------------------- E04 2026上海高考·T11
def e04():
    f = lambda t: 2 * math.sin(10 * math.pi * t + 3 * math.pi / 2) + 2
    fp = lambda t: 20 * math.pi * math.cos(10 * math.pi * t + 3 * math.pi / 2)
    ts = np.linspace(0, 1, 100001)
    vals = np.array([f(t) for t in ts])
    hit4 = ts[np.where(vals > 4 - 1e-9)[0][0]]
    crit = [t for t in ts if abs(fp(t)) < 1e-6]
    ok_crit = all(min(abs(f(t)), abs(f(t) - 4)) < 1e-6 for t in ts if abs(f(t)) < 1e-9 or abs(f(t) - 4) < 1e-9)
    ok_crit = ok_crit and all(abs(fp(t)) < 1e-6 for t in ts if abs(f(t)) < 1e-12 or abs(f(t) - 4) < 1e-12)
    check('E04 f(0)=0，取值范围 [0,4]，v=0 或 4 时 f\'=0，第一次达到 4 在 t=0.1',
          abs(f(0)) < 1e-12 and abs(vals.min()) < 1e-9 and abs(vals.max() - 4) < 1e-9
          and ok_crit and abs(hit4 - 0.1) < 1e-4 and len(crit) > 0)
    # 唯一性：A=B=2 由 {0,4}⊆{B-A,B+A}；φ∈[0,2π) 且 sinφ=-1；最小正的“达到最大值”时刻 π/ω=0.1
    A, B = sp.symbols('A B')
    sol = sp.solve([B - A, B + A - 4], [A, B])
    phis = [p for p in sp.solveset(sp.sin(sp.Symbol('p')) + 1, sp.Symbol('p'), sp.Interval.Ropen(0, 2 * sp.pi))]
    check('E04 参数唯一：A=B=2，φ=3π/2，ω=10π',
          sol == {A: 2, B: 2} and phis == [3 * sp.pi / 2] and sp.solve(sp.pi / sp.Symbol('w') - sp.Rational(1, 10)) == [10 * sp.pi])


# ---------------------------------------------------------------- E05 2025上海高考·T11
def e05():
    d = np.array([-0.4, -1.0])      # 光线方向（由 A 处：杆高 1，水平影长 0.4）

    def shadow_on_slope(theta):
        # B 为原点，杆顶 (0,1)，沿光线与斜面 y=x·tanθ（x<0 一侧）的交点到 B 的距离
        u = np.array([math.cos(theta), math.sin(theta)])
        # (0,1)+s d = -L u  =>  解 s, L
        M = np.array([[d[0], u[0]], [d[1], u[1]]])
        s, L = np.linalg.solve(M, -np.array([0, 1.0]))
        return L

    th = bisect(lambda t: shadow_on_slope(t) - 0.45, 1e-3, 0.5)
    exact = math.acos(40 / (9 * math.sqrt(29))) - math.atan(0.4)
    check('E05 坡角 θ≈12.58°', abs(th - exact) < 1e-10 and f'{th / D:.2f}' == '12.58', f'θ={th / D:.6f}°')
    rough = math.acos(0.37 / 0.45) - math.atan(0.4)
    check('E05 点评：取 sinα≈0.37 时 cos(α+θ)≈0.8222，θ≈12.89°',
          abs(0.37 / 0.45 - 0.8222) < 5e-5 and f'{rough / D:.2f}' == '12.89')
    check('E05 解法二方程 45cosθ-18sinθ=40', abs(45 * math.cos(th) - 18 * math.sin(th) - 40) < 1e-9)


# ---------------------------------------------------------------- E06 2024上海高考·T11
def cross2(u, v):
    return u[0] * v[1] - u[1] * v[0]


def e06():
    # 取 OA=OB=1，O(0,0)，A(1,0)（正东），B(0,1)（正北）。∠OTA=37° 的点在过 O、A 的圆弧上，
    # 圆心 (1/2, (1/2)cot37°)；∠OTB=16.5° 的点在过 O、B 的圆弧上，圆心 ((1/2)cot16.5°, 1/2)．
    # 两圆的另一个交点即 T（由圆周角定理独立求出，不用讲义中的正弦定理方程）．
    O, A, B = np.zeros(2), np.array([1.0, 0]), np.array([0, 1.0])
    c1 = np.array([0.5, 0.5 / math.tan(37 * D)]); r1 = np.linalg.norm(c1)
    c2 = np.array([0.5 / math.tan(16.5 * D), 0.5]); r2 = np.linalg.norm(c2)
    # 两圆都过 O：另一交点为 O 关于连心线的对称点
    d = c2 - c1
    foot = c1 + np.dot(O - c1, d) / np.dot(d, d) * d
    T = 2 * foot - O

    def ang(P, Q, R):
        u, v = Q - P, R - P
        return math.degrees(math.acos(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v)))

    x = math.degrees(math.atan2(T[0], T[1]))          # ∠BOT（自正北向东）
    tanx = math.sin(16.5 * D) * (math.sin(53 * D) - math.sin(37 * D)) / (math.sin(37 * D) * (math.cos(16.5 * D) - math.sin(16.5 * D)))
    ccw = all(cross2(Q - P, R - Q) > 0 for P, Q, R in ((O, A, T), (A, T, B), (T, B, O), (B, O, A)))
    check('E06 ∠BOT≈7.8°（两条圆弧求交，验证两个角与逆时针顺序；与讲义 tan x 一致）',
          abs(ang(T, O, A) - 37) < 1e-9 and abs(ang(T, O, B) - 16.5) < 1e-9 and ccw
          and abs(x - math.degrees(math.atan(tanx))) < 1e-9 and f'{x:.1f}' == '7.8' and abs(tanx - 0.1376) < 5e-5
          and abs(np.linalg.norm(T - c1) - r1) < 1e-12 and abs(np.linalg.norm(T - c2) - r2) < 1e-12,
          f'x={x:.5f}°，T=({T[0]:.5f},{T[1]:.5f})')


# ---------------------------------------------------------------- E07 2026北京·T10
def e07():
    A, B = np.array([0.0, 0]), np.array([4.0, 0])
    cs = []
    for phi in np.linspace(0, 2 * math.pi, 40001):
        Dp = np.array([math.cos(phi), math.sin(phi)])
        d = np.linalg.norm(B - Dp)
        r0, r1 = 2.5, 3.0          # |CB|=5/2，|CD|=3
        if d > r0 + r1 or d < abs(r0 - r1):
            continue
        a = (r0 ** 2 - r1 ** 2 + d ** 2) / (2 * d)
        h = math.sqrt(max(r0 ** 2 - a ** 2, 0))
        M = B + a * (Dp - B) / d
        perp = np.array([-(Dp - B)[1], (Dp - B)[0]]) / d
        for C in (M + h * perp, M - h * perp):
            u, v = A - B, C - B
            cs.append(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v))
    lo, hi = min(cs), max(cs)
    check('E07 cos∠ABC 取遍 [5/16,73/80]，选 B',
          abs(lo - 5 / 16) < 1e-6 and abs(hi - 73 / 80) < 1e-6, f'[{lo:.6f},{hi:.6f}]')


# ---------------------------------------------------------------- E08 2025松江一模·T19
def e08():
    def area(t):
        M = np.array([100 * math.cos(t), 100 * math.sin(t)])
        N = np.array([M[0], -100.0])
        P = np.array([-100.0, (M[1] + N[1]) / 2])          # 等腰：P 在 MN 的垂直平分线上，且在 AD 上
        assert -100 <= P[1] <= 0
        return abs(cross2(M - P, N - P)) / 2

    s = sp.symbols('s')
    S = 5000 * (1 + sp.sin(s)) * (1 + sp.cos(s))
    ok1 = sp.simplify(S.subs(s, sp.pi / 3) - 3750 * (2 + sp.sqrt(3))) == 0 and abs(area(math.pi / 3) - float(3750 * (2 + math.sqrt(3)))) < 1e-6
    ts = np.linspace(1e-6, math.pi / 2, 400001)
    vals = np.array([area(t) for t in ts])
    ok2 = abs(vals.max() - 2500 * (3 + 2 * math.sqrt(2))) < 1e-4 and abs(ts[vals.argmax()] - math.pi / 4) < 1e-4
    check('E08(1) θ=π/3 时面积 3750(2+√3)', ok1)
    check('E08(2) 最大值 2500(3+2√2)，在 θ=π/4 取得', ok2, f'{vals.max():.3f}')
    tt = np.sin(ts) + np.cos(ts)
    check('E08 t=sinθ+cosθ 在 (0,π/2] 上的取值范围为 [1,√2]', abs(tt.min() - 1) < 1e-9 and abs(tt.max() - math.sqrt(2)) < 1e-9)


# ---------------------------------------------------------------- E09 2025奉贤二模·T11
def e09():
    def bc(h):
        OB, OC = h / math.tan(71.5 * D), h / math.tan(44 * D)
        Bp = np.array([OB, 0.0])
        Cp = np.array([OC * math.cos(119 * D), OC * math.sin(119 * D)])
        return np.linalg.norm(Bp - Cp)
    h = bisect(lambda x: bc(x) - 221, 1, 1000)
    c1, c2, c3 = 1 / math.tan(71.5 * D), 1 / math.tan(44 * D), math.cos(119 * D)
    k = c1 ** 2 + c2 ** 2 - 2 * c1 * c2 * c3
    r2 = lambda t: round(t, 2)
    h2 = 221 / math.sqrt(r2(c1) ** 2 + r2(c2) ** 2 - 2 * r2(c1) * r2(c2) * r2(c3))
    check('E09 h≈179.24，保留整数为 179；括号内的值≈1.52023；中间量取两位小数时 h≈179.26',
          abs(h - 221 / math.sqrt(k)) < 1e-9 and round(h) == 179 and f'{h:.2f}' == '179.24'
          and f'{k:.5f}' == '1.52023' and f'{h2:.2f}' == '179.26', f'h={h:.4f}')


# ---------------------------------------------------------------- E10 2025徐汇二模·T17
def e10():
    # 坐标：下底中心原点，下底顶点 (±20,±20,0)，上底 (±10,±10,30)
    B, C = np.array([20.0, 20, 0]), np.array([-20.0, 20, 0])
    B1, C1 = np.array([10.0, 10, 30]), np.array([-10.0, 10, 30])
    n1 = np.cross(C - B, B1 - B)                 # 侧面 BCC1B1 的法向量
    n2 = np.array([0, 0, 1.0])
    cosang = abs(np.dot(n1, n2)) / np.linalg.norm(n1)
    ang = math.acos(cosang)
    check('E10(1) 二面角为 arctan 3（法向量法）', abs(ang - math.atan(3)) < 1e-12)
    zs = np.linspace(0, 30, 300001)
    side = 40 - 2 * zs / 3
    V1 = np.trapezoid(side ** 2, zs) if hasattr(np, 'trapezoid') else np.trapz(side ** 2, zs)
    V2 = np.trapezoid(math.pi * (side / 2) ** 2, zs) if hasattr(np, 'trapezoid') else np.trapz(math.pi * (side / 2) ** 2, zs)
    check('E10(2) V1=28000，V2=7000π，体积比 (4-π)/4（截面积分）',
          abs(V1 - 28000) < 1e-3 and abs(V2 - 7000 * math.pi) < 1e-3 and abs((V1 - V2) / V1 - (4 - math.pi) / 4) < 1e-9)
    check('E10(2) 台体公式精确值', sp.Rational(1, 3) * 30 * (400 + 800 + 1600) == 28000
          and sp.simplify(sp.Rational(1, 3) * 30 * sp.pi * (100 + 200 + 400) - 7000 * sp.pi) == 0)


# ---------------------------------------------------------------- E11 2025嘉定二模·T11
def e11():
    R = (36 * 3 / 4) ** (1 / 3)
    best = None
    # 以底面中心到球心的有向距离 c 为变量：高 h=R+c（c∈(-R,R)），底面外接圆半径 r=√(R²-c²)
    for c in np.linspace(-R + 1e-6, R - 1e-6, 2000001):
        r2 = R * R - c * c
        h = R + c
        l = math.sqrt(r2 + h * h)
        if not (2 * math.sqrt(3) - 1e-12 <= l <= 3 * math.sqrt(3) + 1e-12):
            continue
        V = 2 * r2 * h / 3
        if best is None or V > best[0]:
            best = (V, l, h)
    check('E11 R=3，体积最大时 h=4，侧棱长 2√6≈4.90',
          abs(R - 3) < 1e-12 and abs(best[2] - 4) < 1e-4 and f'{best[1]:.2f}' == '4.90' and abs(best[1] - 2 * math.sqrt(6)) < 1e-4,
          f'l={best[1]:.5f}')
    # 点评：约束 l≤2√5 时最大值在端点
    best2 = max((2 * (9 - (h - 3) ** 2) * h / 3, math.sqrt(6 * h)) for h in np.linspace(2, 10 / 3, 100001))
    check('E11 点评：约束改为 l≤2√5 时最大值在 l=2√5', abs(best2[1] - 2 * math.sqrt(5)) < 1e-9)


# ---------------------------------------------------------------- E12 2026上海春考·T12
def e12():
    r, H, h0 = 3.2, 16.0, 12.1
    E = np.array([3.2, 3.0])
    F = E + 13.4 * np.array([math.sin(30 * D), math.cos(30 * D)])
    # 体积守恒：倾斜后液面 y=m+x·tanθ 在圆柱中的体积（对截面圆积分，x 为壶嘴方向坐标）
    def volume(m, t):
        xs = np.linspace(-r, r, 4001)
        w = 2 * np.sqrt(np.maximum(r * r - xs * xs, 0))      # 截面圆在 x 处的弦长
        hgt = np.clip(m + xs * math.tan(t), 0, H)
        return np.trapezoid(w * hgt, xs) if hasattr(np, 'trapezoid') else np.trapz(w * hgt, xs)
    V0 = math.pi * r * r * h0

    def pours(t):
        m = bisect(lambda mm: volume(mm, t) - V0, 0, H)
        return F[1] - (m + F[0] * math.tan(t)), m

    t = bisect(lambda tt: pours(tt)[0], 0.01, 0.6)
    m = pours(t)[1]
    exact = math.atan((67 * math.sqrt(3) - 91) / 99)
    check('E12 液面过轴上点 (0,12.1)，至少转 14.20°',
          abs(m - 12.1) < 1e-3 and abs(t - exact) < 1e-4 and f'{exact / D:.2f}' == '14.20', f'θ={t / D:.4f}°, m={m:.5f}')
    check('E12 临界位置液面与两壁交点高度在 (0,16) 内',
          0 < 12.1 - 3.2 * math.tan(exact) < 16 and 0 < 12.1 + 3.2 * math.tan(exact) < 16)


# ---------------------------------------------------------------- E13 2025全国二卷·T14
def e13():
    def feasible(rr):
        if rr > 4 or 2 * rr > 9:
            return False
        rho, hh = 4 - rr, 9 - 2 * rr
        # 球心区域为圆柱；两点最大距离：枚举上下底圆周上的点（凸体的直径在边界取得）
        ph = np.linspace(0, 2 * math.pi, 721)
        P = np.stack([rho * np.cos(ph), rho * np.sin(ph), np.zeros_like(ph)], 1)
        Q = np.stack([rho * np.cos(ph), rho * np.sin(ph), np.full_like(ph, hh)], 1)
        pts = np.vstack([P, Q])
        dmax = max(np.linalg.norm(pts - p, axis=1).max() for p in pts[::7])
        return dmax >= 2 * rr - 1e-9
    rmax = bisect(lambda rr: 1 if feasible(rr) else -1, 0.5, 4)
    r = sp.symbols('r')
    roots = sp.solve(4 * (4 - r) ** 2 + (9 - 2 * r) ** 2 - 4 * r ** 2, r)
    check('E13 铁球半径的最大值为 5/2', abs(rmax - 2.5) < 1e-3 and sp.Rational(5, 2) in roots, f'r≈{rmax:.5f}')


# ---------------------------------------------------------------- E14 2024静安一模·T11
def e14():
    inc, total, n = [], Fr(0), 0
    a = Fr(20)
    while total < 400:
        n += 1
        if n == 1:
            a = Fr(20)
        elif n <= 6:
            a = a * Fr(6, 5)
        else:
            a = a + 2
        total += a
        inc.append(total)
    check('E14 只需 10 个月（S_9<400≤S_10）', n == 10 and inc[8] < 400 <= inc[9]
          and inc[5] == Fr('198.5984') and inc[8] == Fr('359.8976') and inc[9] == Fr('417.664'))


# ---------------------------------------------------------------- E15 2021上海高考·T19
def e15():
    a = lambda n: Fr(11, 10) + Fr(5, 100) * (n - 1)
    b = lambda n: Fr(16, 100) * Fr(104, 100) ** (n - 1)
    S20 = sum(a(n) for n in range(1, 21))
    first = next(n for n in range(1, 200) if b(n) > Fr(18, 100) * a(n))
    year, quarter = 2021 + (first - 1) // 4, (first - 1) % 4 + 1
    check('E15(1) 前 20 个季度总营业额 31.5 亿元', S20 == Fr(63, 2))
    check('E15(2) 第 26 个季度（2027 年第二季度）首次超过', first == 26 and (year, quarter) == (2027, 2))
    c = lambda n: b(n) - Fr(18, 100) * a(n)
    check('E15(2) c_n 在 n≤10 递减、n≥10 递增；c_25<0<c_26',
          all(c(n + 1) < c(n) for n in range(1, 10)) and all(c(n + 1) > c(n) for n in range(10, 60))
          and c(25) < 0 < c(26) and abs(float(c(25)) + 0.003871) < 1e-5)
    check('E15 点评：1.04^24 取 2.6 时 0.416>0.414（误判）', Fr(16, 100) * Fr(26, 10) > Fr(414, 1000))


# ---------------------------------------------------------------- E16 2024虹口一模·T19
def e16():
    pool, n, empty = 800, 0, None
    while empty is None:
        n += 1
        pool += 2
        plan = 10 + 2 * (n - 1)
        assert plan <= pool, '计划排放量超过池中废水量'
        pool -= plan
        if pool <= 0:
            empty = n
    ym = lambda n: (2023 + (n - 1) // 12, (n - 1) % 12 + 1)
    check('E16(1) 第 25 个月（2025 年 1 月）排放后第一次排完', empty == 25 and ym(25) == (2025, 1) and pool == 0)
    a = lambda n: 2 * n + 8
    b = lambda n: 5 * Fr(6, 5) ** (n - 7)
    ok_from = [n for n in range(7, 25) if b(n) >= a(n)]
    start = ok_from[0]
    check('E16(2) 从第 20 个月（2024 年 8 月）起全部净化，且此后各月（至排完）都成立',
          start == 20 and ok_from == list(range(20, 25)) and ym(20) == (2024, 8))
    check('E16(2) c_19≈-1.42，c_20≈5.50', f'{float(b(19) - a(19)):.2f}' == '-1.42' and f'{float(b(20) - a(20)):.2f}' == '5.50')


def main():
    for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, e15, e16):
        f()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} PASS')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
