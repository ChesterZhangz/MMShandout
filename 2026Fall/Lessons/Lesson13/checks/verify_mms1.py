#!/usr/bin/env python3
"""第十三课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（直线与曲线求交、稠密采样、精确符号计算），再与讲义答案比较；
不复用讲义解答中的韦达定理推导。运行：python3 Lessons/Lesson13/checks/verify_mms1.py
"""
import math
import random
import sys

import numpy as np
import sympy as sp

random.seed(13)
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def quad_roots(a, b, c):
    d = b * b - 4 * a * c
    if d < 0:
        return []
    s = math.sqrt(d)
    return [(-b - s) / (2 * a), (-b + s) / (2 * a)]


def line_conic(P, d, A, B, C, D, E, F):
    """点 P+s*d 与二次曲线 Ax^2+Bxy+Cy^2+Dx+Ey+F=0 的交点参数 s。"""
    px, py = P
    dx, dy = d
    a = A * dx * dx + B * dx * dy + C * dy * dy
    b = 2 * A * px * dx + B * (px * dy + py * dx) + 2 * C * py * dy + D * dx + E * dy
    c = A * px * px + B * px * py + C * py * py + D * px + E * py + F
    if abs(a) < 1e-14:
        return [] if abs(b) < 1e-14 else [-c / b]
    return quad_roots(a, b, c)


def pt(P, d, s):
    return (P[0] + s * d[0], P[1] + s * d[1])


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def area(a, b, c):
    return abs(cross(a, b, c)) / 2


# ---------------------------------------------------------------- E01
def e01():
    P = (0.0, 2.0)
    lams = []
    for th in np.linspace(0.0, math.pi, 200001)[1:-1]:
        d = (math.cos(th), math.sin(th))
        ss = line_conic(P, d, 1 / 4, 0, 1, 0, 0, -1)
        if len(ss) == 2 and abs(ss[0] - ss[1]) > 1e-9:
            near, far = sorted(ss, key=abs)
            if near * far > 0:
                lams.append(near / far)
    lo, hi = min(lams), max(lams)
    # 斜率不存在的直线：A(0,1)，B(0,-1)
    lam_vert = (1 - 2) / (-1 - 2)
    check('E01 λ 最小值 1/3（斜率不存在时取到）', abs(lam_vert - 1 / 3) < 1e-12 and abs(lo - 1 / 3) < 1e-6, f'lo={lo:.8f}')
    # 切线 4k^2=3 附近：割线的 λ 趋于 1，且所有割线的 λ<1
    near = []
    for eps in (1e-2, 1e-4, 1e-6, 1e-8):
        k = -math.sqrt((3 + eps) / 4)
        r = sorted(quad_roots(1 + 4 * k * k, 16 * k, 12), key=abs)
        near.append(r[0] / r[1])
    check('E01 λ 上确界 1 取不到', hi < 1 and all(v < 1 for v in near) and near[-1] > 0.999, f'hi={hi:.6f}, near={near[-1]:.8f}')


# ---------------------------------------------------------------- E02
def e02():
    x, y = sp.symbols('x y', real=True)
    sols = sp.solve([x**2 / 9 - y**2 - 1, ((3 - x) / 2)**2 / 9 + (y / 2)**2 - 1], [x, y], dict=True)
    pts = sorted({(sp.nsimplify(s[x]), sp.nsimplify(s[y])) for s in sols})
    want = sorted({(6, sp.sqrt(3)), (6, -sp.sqrt(3)), (-3, 0)})
    check('E02(1) P=(6,±√3) 或 (-3,0)', pts == want, str(pts))
    A, B, M = (-3.0, 0.0), (3.0, 0.0), (1.0, 0.0)
    ok = True
    cnt = 0
    for _ in range(3000):
        th = random.uniform(0.02, math.pi - 0.02)
        d = (math.cos(th), math.sin(th))
        ss = line_conic(M, d, 1 / 9, 0, -1, 0, 0, -1)
        if len(ss) != 2:
            continue
        p1, p2 = pt(M, d, ss[0]), pt(M, d, ss[1])
        right = [q for q in (p1, p2) if q[0] > 0]
        left = [q for q in (p1, p2) if q[0] < 0]
        if len(right) != 1 or len(left) != 1:
            continue
        Pp, R = right[0], left[0]
        kAP = Pp[1] / (Pp[0] + 3)
        kBR = R[1] / (R[0] - 3)
        cnt += 1
        if abs(kAP / kBR - 0.5) > 1e-8:
            ok = False
    check('E02(2) k_AP/k_BR = 1/2', ok and cnt > 500, f'{cnt} lines')


# ---------------------------------------------------------------- E03
def e03():
    ok = True
    cnt = 0
    for _ in range(3000):
        m = random.uniform(0.3, 4.0)
        if abs(m - math.sqrt(2)) < 1e-3:
            continue
        k = random.uniform(-5, 5)
        D = (0.0, 1.0)
        d = (1.0, k)
        ss = line_conic(D, d, 1 / m**2, 0, 1 / 2, 0, 0, -1)
        if len(ss) != 2:
            continue
        for E, G in ((pt(D, d, ss[0]), pt(D, d, ss[1])), (pt(D, d, ss[1]), pt(D, d, ss[0]))):
            A = (0.0, math.sqrt(2))
            Bp = (0.0, -math.sqrt(2))
            # AE 与 y=2 的交点
            t = (2 - A[1]) / (E[1] - A[1])
            H = (A[0] + t * (E[0] - A[0]), 2.0)
            c = cross(Bp, G, H) / (math.dist(Bp, G) * math.dist(Bp, H))
            cnt += 1
            if abs(c) > 1e-9:
                ok = False
    check('E03 B、G、H 三点共线（任意 m、k、两种标记）', ok, f'{cnt} cases')


# ---------------------------------------------------------------- E04
# 2022徐汇二模·T20（3）：x^2/3+y^2=1，P(-2,0)，PA、PB 的另一个交点 C、D 与 Q(-7/4,1/2) 共线 ⇔ k=2。
def e04():
    P = (-2.0, 0.0); Q = (-1.75, 0.5)
    def other(A):
        d = (A[0] - P[0], A[1] - P[1])
        ss = line_conic(P, d, 1 / 3, 0, 1, 0, 0, -1)
        if len(ss) != 2:
            return A                      # PA 与椭圆相切，C=A
        s = min(ss, key=lambda z: abs(z - 1))
        return pt(P, d, [z for z in ss if z is not s][0])
    def collinear_all(k):
        okc = True; n = 0
        for m in np.linspace(-1.9, 1.9, 77):
            r = quad_roots(1 / 3 + k * k, 2 * k * m, m * m - 1)
            if len(r) != 2 or abs(r[0] - r[1]) < 1e-6:
                continue
            A = (r[0], k * r[0] + m); B = (r[1], k * r[1] + m)
            C = other(A); D = other(B)
            n += 1
            okc &= abs(cross(Q, C, D)) < 1e-9
        return okc and n > 5
    good = [k for k in np.linspace(-5, 5, 201) if collinear_all(k)]
    # C 的坐标公式
    okf = True
    for x1 in np.linspace(-1.7, 1.7, 50):
        for sg in (1, -1):
            y1 = sg * math.sqrt(max(0, 1 - x1 * x1 / 3)); C = other((x1, y1))
            okf &= abs(C[0] - (-7 * x1 - 12) / (4 * x1 + 7)) < 1e-9 and abs(C[1] - y1 / (4 * x1 + 7)) < 1e-9
    check('E04 C 的坐标 ((-7x1-12)/(4x1+7), y1/(4x1+7))，共线当且仅当 k=2', okf and len(good) == 1 and abs(good[0] - 2) < 1e-12, str(good))


# ---------------------------------------------------------------- E05
def e05():
    ok = True
    for _ in range(2000):
        k = random.choice([-1, 1]) * random.uniform(0.05, 20)
        F = (1.0, 0.0)
        ss = line_conic(F, (1.0, k), 0, 0, 1, -4, 0, 0)
        if len(ss) != 2:
            continue
        Ap, Bp = pt(F, (1.0, k), ss[0]), pt(F, (1.0, k), ss[1])
        M = (-1.0, -Ap[1] / Ap[0])
        N = (-1.0, -Bp[1] / Bp[0])
        for G in ((1.0, 0.0), (-3.0, 0.0)):
            dot = (M[0] - G[0]) * (N[0] - G[0]) + (M[1] - G[1]) * (N[1] - G[1])
            if abs(dot) > 1e-7 * (1 + abs(M[1] * N[1])):
                ok = False
    check('E05 以 MN 为直径的圆过 (1,0)、(-3,0)', ok)
    x, y = sp.symbols('x y', real=True)
    sols = sp.solve([(x + 1)**2 + y**2 - 4 * y - 4, (x + 1)**2 + y**2 + 4 * y - 4], [x, y], dict=True)
    check('E05 k=±1 的两圆只交于这两点', sorted((s[x], s[y]) for s in sols) == [(-3, 0), (1, 0)])


# ---------------------------------------------------------------- E06
def e06():
    ok = True
    for _ in range(2000):
        th = random.uniform(0.01, math.pi / 2 - 0.01)
        x0, y0 = 2 * math.cos(th), math.sqrt(3) * math.sin(th)
        # 未知 m>0>n：1+mn=0 与 x0^2+(m-y0)(n-y0)=0，消去 n=-1/m
        mm = sp.symbols('mm', positive=True)
        eq = x0**2 + (mm - y0) * (-1 / mm - y0)
        roots = [complex(r) for r in sp.Poly(sp.expand(eq * mm), mm).nroots()]
        mpos = [r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0]
        if len(mpos) != 1:
            ok = False
            continue
        m = mpos[0]
        n = -1 / m
        # Q：PN 与 x 轴的交点
        t = y0 / (y0 - n)
        Q = (x0 + t * (0 - x0), 0.0)
        ratio = math.dist((x0, y0), Q) / math.dist(Q, (0.0, n))
        if abs(ratio - 3) > 1e-8:
            ok = False
    check('E06 |PQ|/|QN| = 3', ok)


# ---------------------------------------------------------------- E07
def e07():
    ok1 = True
    vals = []
    for k in np.linspace(-30, 30, 60001):
        F = (0.0, 1.0)
        ss = line_conic(F, (1.0, k), 1, 0, 0, 0, -4, 0)
        Mp, Np = pt(F, (1.0, k), ss[0]), pt(F, (1.0, k), ss[1])
        if abs(Mp[0] * Np[0] + Mp[1] * Np[1] + 3) > 1e-6:
            ok1 = False

        def far(Q):
            # 射线 QO 延长后与椭圆的交点（O 另一侧）
            ss2 = line_conic((0.0, 0.0), (-Q[0], -Q[1]), 1 / 4, 0, 1, 0, 0, -1)
            s = max(ss2)
            return pt((0.0, 0.0), (-Q[0], -Q[1]), s)
        A = far(Np)
        B = far(Mp)
        r = area((0, 0), Mp, Np) / area((0, 0), A, B)
        vals.append((r, k))
    check('E07(1) OM·ON = -3', ok1)
    mn = min(vals)
    check('E07(2) 面积比最小值 2（k=0），且无上界', abs(mn[0] - 2) < 1e-9 and abs(mn[1]) < 1e-3 and max(vals)[0] > 50,
          f'min={mn[0]:.10f} at k={mn[1]:.4f}')


# ---------------------------------------------------------------- E08
def e08():
    F = (0.0, 1.0)

    def S(d):
        ss = line_conic(F, d, 1, 0, 1 / 2, 0, 0, -1)
        AB = abs(ss[0] - ss[1]) * math.hypot(*d)
        e = (-d[1], d[0])
        ss2 = line_conic(F, e, 1, 0, 0, 0, -4, 0)
        if len(ss2) != 2:
            return None
        EG = abs(ss2[0] - ss2[1]) * math.hypot(*e)
        return AB * EG / 2
    vert = S((0.0, 1.0))
    others = [S((1.0, k)) for k in np.concatenate([np.linspace(-50, -1e-3, 20000), np.linspace(1e-3, 50, 20000)])]
    others = [v for v in others if v is not None]
    check('E08 斜率不存在时 S=4√2，其余 S>4√2', abs(vert - 4 * math.sqrt(2)) < 1e-12 and min(others) > 4 * math.sqrt(2),
          f'min others={min(others):.8f}')


# ---------------------------------------------------------------- E09
def e09():
    def feasible(k):
        if abs(2 * k * k - 1) < 1e-12:
            return False
        m2 = 4 * (1 - 2 * k * k)**2 / (4 * k * k + 1)
        m = math.sqrt(m2)
        ok = False
        for mm in (m, -m):
            a, b, c = 1 - 2 * k * k, -4 * k * mm, -2 * mm * mm - 2
            r = quad_roots(a, b, c)
            if len(r) == 2 and abs(r[0] - r[1]) > 1e-9:
                P, Q = (r[0], k * r[0] + mm), (r[1], k * r[1] + mm)
                if abs(math.hypot(P[0] + Q[0], P[1] + Q[1]) - 4) < 1e-7:
                    ok = True
        return ok
    bad = []
    for k in np.linspace(0.001, 4, 40000):
        claim = (k < math.sqrt(2) / 2) or (k > math.sqrt(5) / 2)
        if abs(k - math.sqrt(5) / 2) < 1e-4 or abs(k - math.sqrt(2) / 2) < 1e-4:
            continue
        if feasible(k) != claim:
            bad.append(k)
    check('E09 k∈(0,√2/2)∪(√5/2,+∞)', not bad, f'bad={bad[:3]}')


# ---------------------------------------------------------------- E10
def e10():
    k, m, x1, x2 = sp.symbols('k m x1 x2')
    # 等比条件 y1y2=k^2 x1x2 化为 km(x1+x2)+m^2=0，再代入根与系数的关系（由 sympy 求根验证）
    xs = sp.symbols('xs')
    vals = []
    ok_k = True
    for mv in np.linspace(-1.41, 1.41, 2821):
        if abs(mv) < 1e-6:
            continue
        # 由数值求 k：令 F(k)=k1k2-k^2=0
        def F(kv):
            r = quad_roots(1 + 4 * kv * kv, 8 * kv * mv, 4 * mv * mv - 4)
            if len(r) < 2 or abs(r[0] * r[1]) < 1e-12:
                return None
            y1, y2 = kv * r[0] + mv, kv * r[1] + mv
            return y1 * y2 / (r[0] * r[1]) - kv * kv
        f = F(0.5)
        if f is None:
            continue
        if abs(f) > 1e-9:
            ok_k = False
        r = quad_roots(2, 4 * mv, 4 * mv * mv - 4)
        A, B = (r[0], r[0] / 2 + mv), (r[1], r[1] / 2 + mv)
        S = area((0, 0), A, B)
        S12 = math.pi / 4 * (A[0]**2 + A[1]**2 + B[0]**2 + B[1]**2)
        vals.append(S * S12)
    # k 唯一：对 m=0.3 扫描 k>0 的零点
    roots = []
    prev = None
    for kv in np.linspace(0.01, 5, 49901):
        r = quad_roots(1 + 4 * kv * kv, 8 * kv * 0.3, 4 * 0.09 - 4)
        y1, y2 = kv * r[0] + 0.3, kv * r[1] + 0.3
        f = y1 * y2 / (r[0] * r[1]) - kv * kv
        if prev is not None and prev * f <= 0 and not (roots and kv - roots[-1] < 1e-3):
            roots.append(kv)
        prev = f
    check('E10 等比条件 ⇒ k=1/2', ok_k and len(roots) == 1 and abs(roots[0] - 0.5) < 1e-3, f'roots={roots}')
    check('E10 S(S1+S2)∈(0,5π/4)，上界取不到', min(vals) > 0 and max(vals) < 5 * math.pi / 4 and max(vals) > 5 * math.pi / 4 - 1e-3,
          f'max={max(vals):.6f}, 5π/4={5*math.pi/4:.6f}')
    # m=1 时 x1x2=0
    r = quad_roots(2, 4, 0)
    check('E10 m=1 时 A 或 B 在 y 轴上', min(abs(r[0]), abs(r[1])) < 1e-12)


# ---------------------------------------------------------------- E11
def e11():
    def SD(t, m):
        r = quad_roots(1, -8, 8 * m)
        if len(r) != 2:
            return None
        A, B = (r[0] - m, r[0]), (r[1] - m, r[1])
        T = (t, 0.0)
        d = abs(t + m) / math.sqrt(2)
        return area(T, A, B), d
    # t=-2：给出的一组 m
    t = -2.0
    ms = [-1.0, 2 - math.sqrt(3), 1.0]
    S, D = zip(*[SD(t, m) for m in ms])
    ok1 = abs(S[1]**2 - S[0] * S[2]) < 1e-9 and abs(D[1]**2 - D[0] * D[2]) < 1e-9 and ms[0] < ms[1] < ms[2] < -t
    check('E11 T(-2,0) 时 m=(-1,2-√3,1) 满足两个等比条件', ok1)
    # t≠-2：对每个 m1<m3，由 d 的等比条件求 m2，检验 S 的等比条件不成立
    bad = 0
    for _ in range(5000):
        t = random.uniform(-6, 1.5)
        if abs(t + 2) < 1e-3:
            continue
        top = min(-t, 2) - 1e-3
        m1, m3 = sorted(random.uniform(top - 8, top) for _ in range(2))
        if m3 - m1 < 1e-3:
            continue
        u1, u3 = -(t + m1), -(t + m3)
        m2 = -t - math.sqrt(u1 * u3)
        S1, _ = SD(t, m1)
        S2, _ = SD(t, m2)
        S3, _ = SD(t, m3)
        # 相对偏差；c=t+2 与 m3-m1 都远离 0 时，偏差应明显非零
        if abs(t + 2) > 0.01 and m3 - m1 > 0.01 and abs(S2**2 - S1 * S3) < 1e-9 * S1 * S3:
            bad += 1
            print('  E11 near-equality at', t, m1, m2, m3)
    check('E11 t≠-2 时两个等比条件不能同时成立', bad == 0)


# ---------------------------------------------------------------- E12
def e12():
    def chain(k, n):
        Ps = [(3.0, 1.0)]
        for _ in range(n - 1):
            P = Ps[-1]
            ss = line_conic(P, (1.0, k), 1, 0, -1, 0, 0, -8)
            Q = [pt(P, (1.0, k), s) for s in ss if abs(s) > 1e-9][0]
            assert Q[0] < 0
            Ps.append((-Q[0], Q[1]))
        return Ps
    P = chain(0.5, 2)
    check('E12(1) k=1/2 时 P2=(11/3,-7/3)', abs(P[1][0] - 11 / 3) < 1e-12 and abs(P[1][1] + 7 / 3) < 1e-12)
    ok2 = ok3 = True
    for _ in range(300):
        k = random.uniform(0.02, 0.7)
        Ps = chain(k, 7)
        q = (1 + k) / (1 - k)
        for i in range(6):
            if abs((Ps[i + 1][0] - Ps[i + 1][1]) / (Ps[i][0] - Ps[i][1]) - q) > 1e-7 * q:
                ok2 = False
        Ss = [area(Ps[i], Ps[i + 1], Ps[i + 2]) for i in range(5)]
        Sf = 2 * (q - 1)**3 * (q + 1) / q**2
        if max(abs(s - Sf) for s in Ss) > 1e-6 * max(1, Sf):
            ok3 = False
    check('E12(2) {x_n-y_n} 公比为 (1+k)/(1-k)', ok2)
    check('E12(3) S_n=S_{n+1}=2(q-1)^3(q+1)/q^2', ok3)



# ---------------------------------------------------------------- 第二方法的关键结论
def second_methods():
    # E08 解法二：|AB|=2√2/(2-cos^2φ)，|EG|=4/cos^2φ（φ 为 AB 与 y 轴正方向的夹角）
    ok = True
    F = (0.0, 1.0)
    for phi in np.linspace(0.01, math.pi - 0.01, 2000):
        if abs(math.cos(phi)) < 0.02:
            continue
        d = (math.sin(phi), math.cos(phi))
        ss = line_conic(F, d, 1, 0, 1 / 2, 0, 0, -1)
        AB = abs(ss[0] - ss[1])
        e = (math.cos(phi), -math.sin(phi))
        s2 = line_conic(F, e, 1, 0, 0, 0, -4, 0)
        EG = abs(s2[0] - s2[1])
        c2 = math.cos(phi) ** 2
        if abs(AB - 2 * math.sqrt(2) / (2 - c2)) > 1e-9 or abs(EG - 4 / c2) > 1e-7 * (4 / c2):
            ok = False
    check('E08 解法二 两条焦点弦长的角度表示', ok)
    # E09 解法二：中点满足 x0=2k y0
    ok = True
    for _ in range(3000):
        k = random.uniform(-3, 3)
        m = random.uniform(-4, 4)
        r = quad_roots(1 - 2 * k * k, -4 * k * m, -2 * m * m - 2) if abs(1 - 2 * k * k) > 1e-3 else []
        if len(r) != 2:
            continue
        x0 = (r[0] + r[1]) / 2
        y0 = k * x0 + m
        if abs(x0 - 2 * k * y0) > 1e-7 * (1 + abs(x0)):
            ok = False
    check('E09 解法二 点差法 x0=2k·y0', ok)


second_methods()

for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12):
    f()

n_fail = sum(1 for _, ok in RESULTS if not ok)
print(f'\n{len(RESULTS) - n_fail}/{len(RESULTS)} checks passed')
sys.exit(1 if n_fail else 0)
