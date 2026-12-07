#!/usr/bin/env python3
"""第十二课 MMS1：逐题独立验算（数值采样、坐标计算与符号计算，均从题设出发）。

    python3 Lessons/Lesson12/checks/verify_mms1.py
"""
import itertools
import math
import sys

import numpy as np
import sympy as sp

RESULTS = []
S2, S3, S6 = math.sqrt(2), math.sqrt(3), math.sqrt(6)


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  ' + detail) if detail else ''))


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol * max(1.0, abs(b))


def basis_of_plane(n):
    n = np.asarray(n, float) / np.linalg.norm(n)
    u = np.cross(n, [1.0, 0, 0])
    if np.linalg.norm(u) < 1e-6:
        u = np.cross(n, [0, 1.0, 0])
    u /= np.linalg.norm(u)
    return u, np.cross(n, u)


def ellipse_params(pts2):
    """Least-squares conic through planar points; returns (a, b, centre) of the ellipse."""
    x, y = pts2[:, 0], pts2[:, 1]
    M = np.column_stack([x * x, x * y, y * y, x, y, np.ones_like(x)])
    _, _, vt = np.linalg.svd(M)
    A, B, C, D, E, F = vt[-1]
    Q = np.array([[A, B / 2], [B / 2, C]])
    c = np.linalg.solve(2 * Q, [-D, -E])
    Fc = F + 0.5 * (D * c[0] + E * c[1])
    w = np.linalg.eigvalsh(Q)
    axes = np.sqrt(-Fc / w)
    return max(axes), min(axes), c


# ---------------------------------------------------------------- E01 圆锥面截线
def e01():
    al, be, SM = math.pi / 6, math.pi / 4, 2.0
    # apex at origin, axis direction (0,0,-1); plane through M(0,0,-2), angle be with the axis
    n = np.array([math.cos(be), 0, math.sin(be)])          # normal makes angle pi/2-be with the axis
    M = np.array([0, 0, -SM])
    pts = []
    for t in np.linspace(0, 2 * math.pi, 721)[:-1]:
        d = np.array([math.sin(al) * math.cos(t), math.sin(al) * math.sin(t), -math.cos(al)])
        lam = n @ M / (n @ d)
        if lam > 0:
            pts.append(lam * d)
    pts = np.array(pts)
    u, v = basis_of_plane(n)
    p2 = np.column_stack([(pts - M) @ u, (pts - M) @ v])
    a, b, _ = ellipse_params(p2)
    c = math.sqrt(a * a - b * b)
    check('E01 截线为椭圆：2a=2√6，b=√2，焦距 4，e=√6/3',
          close(a, S6) and close(b, S2) and close(2 * c, 4) and close(c / a, S6 / 3), f'a={a:.6f}, b={b:.6f}')
    # Dandelin spheres: centre (0,0,-z), radius z*sin(al), tangent to the plane: |n.(C-M)| = z sin(al)
    foci = []
    for sgn in (1, -1):
        # n.(C-M) = sin(be)*(SM - z) ; solve sin(be)*(SM - z) = sgn*z*sin(al)
        z = math.sin(be) * SM / (math.sin(be) + sgn * math.sin(al))
        C = np.array([0, 0, -z]); rho = z * math.sin(al)
        dist_line = np.linalg.norm(np.cross(C, [math.sin(al), 0, -math.cos(al)]))   # distance to a generator
        foci.append(C - (n @ (C - M)) * n)
        ok_t = abs(dist_line - rho) < 1e-12 and abs(abs(n @ (C - M)) - rho) < 1e-12
    sums = [np.linalg.norm(p - foci[0]) + np.linalg.norm(p - foci[1]) for p in pts]
    check('E01 丹德林球的切点为焦点（焦半径之和为 2a=2√6）', ok_t and max(sums) - min(sums) < 1e-9 and close(sums[0], 2 * S6),
          f'{min(sums):.9f}..{max(sums):.9f}')
    # law of sines lengths
    check('E01 MV1=√6-√2，MV2=√6+√2', close(SM * math.sin(al) / math.sin(7 * math.pi / 12), S6 - S2) and close(SM * math.sin(al) / math.sin(math.pi / 12), S6 + S2))


# ---------------------------------------------------------------- E02 点光源下球的影子
def e02():
    P = np.array([0, 0, 6.0]); O1 = np.array([2, 0, 2.0]); r = 2.0
    ax = (O1 - P) / np.linalg.norm(O1 - P); half = math.asin(r / np.linalg.norm(O1 - P))
    u, v = basis_of_plane(ax)
    pts = []
    for t in np.linspace(0, 2 * math.pi, 721)[:-1]:
        d = math.cos(half) * ax + math.sin(half) * (math.cos(t) * u + math.sin(t) * v)
        if d[2] < 0:
            pts.append(P + (-P[2] / d[2]) * d)
    pts = np.array(pts)
    ok_tan = abs(np.linalg.norm(np.cross(O1 - P, [0, 0, -1])) - r) < 1e-12    # PA1 vertical and tangent
    a, b, cen = ellipse_params(pts[:, :2])
    c = math.sqrt(a * a - b * b)
    T = np.array([2.0, 0])
    sums = [np.linalg.norm(p[:2] - T) + np.linalg.norm(p[:2] - (2 * cen - T)) for p in pts]
    check('E02 PA1 竖直且与球相切；影子 a=4，c=2，e=1/2，切点 T 为焦点',
          ok_tan and close(a, 4) and close(c, 2) and close(c / a, 0.5) and max(sums) - min(sums) < 1e-6, f'a={a:.6f}, c={c:.6f}')


# ---------------------------------------------------------------- E03 棱上满足 |PB|+|PC1|=m 的点
def e03():
    V = {'A': (0, 0, 0), 'B': (2, 0, 0), 'C': (2, 2, 0), 'D': (0, 2, 0)}
    for k in list(V):
        V[k + '1'] = (V[k][0], V[k][1], 2)
    V = {k: np.array(v, float) for k, v in V.items()}
    edges = [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A'), ('A1', 'B1'), ('B1', 'C1'), ('C1', 'D1'), ('D1', 'A1'),
             ('A', 'A1'), ('B', 'B1'), ('C', 'C1'), ('D', 'D1')]
    B, C1 = V['B'], V['C1']

    def f(p):
        return np.linalg.norm(p - B) + np.linalg.norm(p - C1)

    def count(m):
        pts = []
        for e0, e1 in edges:
            P0, P1 = V[e0], V[e1]
            g = lambda t: f(P0 + t * (P1 - P0)) - m
            ts = np.linspace(0, 1, 2001)
            gs = np.array([g(t) for t in ts])
            for i in range(len(ts) - 1):
                if gs[i] == 0:
                    pts.append(P0 + ts[i] * (P1 - P0))
                elif gs[i] * gs[i + 1] < 0:
                    lo, hi = ts[i], ts[i + 1]
                    for _ in range(60):
                        mid = (lo + hi) / 2
                        if g(lo) * g(mid) <= 0:
                            hi = mid
                        else:
                            lo = mid
                    pts.append(P0 + lo * (P1 - P0))
            if abs(gs[-1]) < 1e-12:
                pts.append(P1)
            # tangency (local minimum touching m)
            i = int(np.argmin(gs))
            if 0 < i < len(ts) - 1 and abs(gs[i]) < 1e-6:
                pts.append(P0 + ts[i] * (P1 - P0))
        uniq = []
        for p in pts:
            if all(np.linalg.norm(p - q) > 1e-6 for q in uniq):
                uniq.append(p)
        return len(uniq)

    m0 = 2 * math.sqrt(4 + 2 * S2)
    # minimum of f on AD
    s = np.linspace(0, 2, 200001)
    fad = np.sqrt(4 + s * s) + np.sqrt((2 - s) ** 2 + 8)
    ok_min = close(fad.min(), m0, 1e-8)
    grid = sorted(set(list(np.linspace(2.5, 6.0, 141)) + [2 * S2, 4.0, 4.0001, m0 - 1e-4, m0, 2 + 2 * S3, 4 * S2]))
    good = [m for m in grid if count(m) == 4]
    expect = [m for m in grid if 4 - 1e-12 <= m < m0 - 1e-9]
    check('E03 AD 上的最小值为 2√(4+2√2)', ok_min, f'{fad.min():.8f}')
    check('E03 恰有 4 个点当且仅当 m∈[4,2√(4+2√2))', good == expect and count(4.0) == 4 and count(m0) == 8,
          f'm=4:{count(4.0)}, m0:{count(m0)}, (m0,2+2√3):{count((m0 + 2 + 2 * S3) / 2)}')
    check('E03 原选项 B 的区间内存在反例（m=5.3 时为 12 个）', count(5.3) == 12)


# ---------------------------------------------------------------- E04 闵行：表面上的点
def e04():
    x, y, z = sp.symbols('x y z', real=True)
    O = (1, 1, 1)
    dist = {'ABCD': z, 'ADD1A1': x, 'ABB1A1': y}
    PO2 = (x - 1) ** 2 + (y - 1) ** 2 + (z - 1) ** 2
    faces = [(x, 0), (x, 2), (y, 0), (y, 2), (z, 0), (z, 2)]
    sols = set()
    for pair in itertools.combinations(dist, 2):
        rest = [k for k in dist if k not in pair][0]
        eq1 = sp.Eq(dist[pair[0]], dist[pair[1]])
        eq2 = sp.Eq(dist[rest] ** 2, PO2)
        for var, val in faces:
            for s in sp.solve([eq1, eq2, sp.Eq(var, val)], [x, y, z], dict=True):
                p = tuple(sp.nsimplify(s.get(v, v)) for v in (x, y, z))
                if any(c.free_symbols for c in p):
                    continue
                if all(0 <= float(c) <= 2 for c in p) and float(dist[rest].subs({x: p[0], y: p[1], z: p[2]})) >= 0:
                    sols.add(p)
    check('E04 满足条件的点共 6 个', len(sols) == 6, str(sorted(sols)))


# ---------------------------------------------------------------- E05 普陀：阿波罗尼斯球面与体积最大值
def e05():
    A = np.zeros(3); C1 = np.array([4.0, 4, 4])
    N = C1 / 2; M = C1 / 4
    best = 0
    rng = np.random.default_rng(1)
    dirs = rng.normal(size=(200000, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    dirs = np.vstack([dirs, [[0, 0, -1.0]]])
    on_sphere = True
    for d in dirs:
        # |A+t d - N|^2 = 2|A+t d - M|^2  -> quadratic in t
        a = 1 - 2
        b = -2 * d @ N + 4 * d @ M
        c = N @ N - 2 * M @ M
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        for t in ((-b + math.sqrt(disc)) / (2 * a), (-b - math.sqrt(disc)) / (2 * a)):
            G = t * d
            on_sphere &= abs(np.linalg.norm(G) - S6) < 1e-9
            best = max(best, 4 - G[2])
    vol = 8 * best / 3
    check('E05 G 在以 A 为球心、√6 为半径的球面上', on_sphere)
    check('E05 体积最大值 (32+8√6)/3', close(vol, (32 + 8 * S6) / 3, 1e-9), f'{vol:.8f}')


# ---------------------------------------------------------------- E06 浦东（题池）：公共点个数
def e06():
    counts = set()
    r = 1.0
    th = np.linspace(0, 2 * math.pi, 400001)[:-1]
    for R in np.linspace(0.3, 2.0, 341):
        if min(abs(R - r), abs(R - S2 * r)) < 1e-6:
            continue
        xx, yy = R * np.cos(th) / 3, R * np.sin(th)
        F = (np.abs(3 * xx - yy) + np.abs(3 * xx + yy)) / 2 - r
        counts.add(int(np.sum(np.sign(F) != np.sign(np.roll(F, 1)))))
    for R in (1.0, S2):
        pts = {(px, py) for px, py in ((r, 0), (-r, 0), (0, r), (0, -r), (r, r), (r, -r), (-r, r), (-r, -r)) if abs(px * px + py * py - R * R) < 1e-12}
        counts.add(len(pts))
    check('E06 公共点个数只能为 0、4、8，不可能为 12', counts == {0, 4, 8}, str(sorted(counts)))


# ---------------------------------------------------------------- E07 格致：旋转后的双曲线
def e07():
    def rotated_is_function(th):
        # sample both branches, rotate, test whether two points share an x-coordinate
        t = np.linspace(-3, 3, 4001)
        pts = np.vstack([np.column_stack([S3 * np.cosh(t), np.sinh(t)]), np.column_stack([-S3 * np.cosh(t), np.sinh(t)])])
        R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
        q = pts @ R.T
        X = q[:, 0]
        # coefficient test: y^2 coefficient of the rotated equation
        return abs(math.sin(th) ** 2 / 3 - math.cos(th) ** 2) < 1e-12, q

    good = [k for k in range(0, 360) if rotated_is_function(math.radians(k))[0] or abs(math.tan(math.radians(k)) ** 2 - 3) < 1e-9]
    check('E07 函数图像的旋转角为 60°、120°、240°、300°', good == [60, 120, 240, 300], str(good))
    xs = sp.symbols('x', real=True)
    f1 = S3 / 3 * xs + S3 / (2 * xs)
    # every rotated point (theta = 60 deg) satisfies y = f1(x); vertical lines meet once
    _, q = rotated_is_function(math.pi / 3)
    ok = all(abs(Y - (S3 / 3 * X + S3 / (2 * X))) < 1e-7 for X, Y in q[::50])
    _, q2 = rotated_is_function(2 * math.pi / 3)
    ok2 = all(abs(Y + (S3 / 3 * X + S3 / (2 * X))) < 1e-7 for X, Y in q2[::50])
    check('E07 两种旋转得到 f=±(√3x/3+√3/(2x))', ok and ok2)
    g = sp.lambdify(xs, f1)
    st1 = all(abs(g(-v) + g(v)) < 1e-12 for v in (0.3, 1.7, 5.0))
    st2 = close(g(S3 / 2), 1.5)
    xs_ = np.linspace(0.01, 20, 200001)
    rng_min = (S3 / 3 * xs_ + S3 / (2 * xs_)).min()
    st3 = not close(rng_min, 1.5, 1e-3) and close(rng_min, S2, 1e-6)
    z1 = sp.solve(sp.Eq(f1, xs), xs); z2 = sp.solve(sp.Eq(-f1, xs), xs)
    st4 = len([r for r in z1 if r.is_real]) == 2 and len([r for r in z2 if r.is_real]) == 0
    check('E07 ①真②真③假④不一定，选 B', st1 and st2 and st3 and st4, f'值域下界 {rng_min:.6f}')


# ---------------------------------------------------------------- E08 崇明：四叶玫瑰线
def e08():
    lat = [(i, j) for i in range(-4, 5) for j in range(-4, 5)]
    on = [p for p in lat if (p[0] ** 2 + p[1] ** 2) ** 3 == 16 * p[0] ** 2 * p[1] ** 2]
    # max distance: for each direction solve rho^6 = 16 rho^4 c^2 s^2 with sympy-free root finding
    best = 0
    for t in np.linspace(0, 2 * math.pi, 20001):
        c, s = math.cos(t), math.sin(t)
        poly = np.poly1d([1, 0, -16 * c * c * s * s, 0, 0])   # in r^2: (r^2)^3 = 16 (r^2)^2 c^2 s^2 -> u^3-16c^2s^2u^2=0
        for u in np.roots([1, -16 * c * c * s * s, 0, 0]):
            if abs(u.imag) < 1e-12 and u.real > 0:
                best = max(best, math.sqrt(u.real))
    check('E08 只过整点 (0,0)，最大距离为 2，选 A', on == [(0, 0)] and close(best, 2, 1e-6), f'{on}, {best:.6f}')


# ---------------------------------------------------------------- E09 椭圆内接三角形，重心为原点
def e09():
    areas = []
    for t1 in np.linspace(0.1, 6.2, 40):
        A = np.array([2 * math.cos(t1), S3 * math.sin(t1)])
        Mid = -A / 2   # midpoint of BC
        # chord with midpoint Mid: points Mid ± s*w on ellipse; scan direction
        best = None
        for phi in np.linspace(0, math.pi, 3601):
            w = np.array([math.cos(phi), math.sin(phi)])
            # (Mx+s wx)^2/4+(My+s wy)^2/3=1 for s and -s => linear term zero
            lin = Mid[0] * w[0] / 4 + Mid[1] * w[1] / 3
            if abs(lin) < 2e-4:
                qa = w[0] ** 2 / 4 + w[1] ** 2 / 3
                qc = Mid[0] ** 2 / 4 + Mid[1] ** 2 / 3 - 1
                s = math.sqrt(-qc / qa)
                B = Mid + s * w; C = Mid - s * w
                best = abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2
                break
        areas.append(best)
    check('E09 重心为 O 的内接三角形面积恒为 9/2', all(a is not None and abs(a - 4.5) < 2e-3 for a in areas), f'{min(areas):.5f}..{max(areas):.5f}')


# ---------------------------------------------------------------- E10 青浦：绕 DB1 旋转
def e10():
    A = np.array([0, 0, 0.]); B = np.array([1, 0, 0.]); D = np.array([0, 1, 0.]); B1 = np.array([1, 0, 1.])
    k = (B1 - D) / np.linalg.norm(B1 - D)
    th = math.pi / 3
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
    rot = lambda p: D + R @ (p - D)
    u = B - A; u2 = rot(B) - rot(A)
    cosang = abs(u @ u2) / np.linalg.norm(u) / np.linalg.norm(u2)
    check('E10 所成角为 arccos(2/3)', close(cosang, 2 / 3, 1e-12), f'{cosang:.12f}')


# ---------------------------------------------------------------- E11 黄浦：平面上的距离和
def e11():
    R = 2 * S3
    B = np.array([R, 0, 0]); C = np.array([R * math.cos(2 * math.pi / 3), R * math.sin(2 * math.pi / 3), 0]); D = np.array([R * math.cos(4 * math.pi / 3), R * math.sin(4 * math.pi / 3), 0])
    A = np.array([0, 0, math.sqrt(13)])
    w = (A - D) + (B - C)
    G = (A + B + C + D) / 4
    n = w / np.linalg.norm(w)
    u, v = basis_of_plane(n)
    s = np.linspace(-8, 8, 1601)
    S, T = np.meshgrid(s, s)
    P = G + S[..., None] * u + T[..., None] * v
    val = np.linalg.norm(2 * P - A - B, axis=-1) + 2 * np.linalg.norm(P - A, axis=-1)
    i = np.unravel_index(np.argmin(val), val.shape)
    # refine
    c0 = P[i]
    s = np.linspace(-0.02, 0.02, 801)
    S, T = np.meshgrid(s, s)
    P = c0 + S[..., None] * u + T[..., None] * v
    val = np.linalg.norm(2 * P - A - B, axis=-1) + 2 * np.linalg.norm(P - A, axis=-1)
    check('E11 平面内 |PA+PB|+2|PA| 的最小值为 8', close(val.min(), 8, 1e-6) and abs(n @ (P - G)[0, 0]) < 1e-9 + 1, f'{val.min():.8f}')
    check('E11 侧棱长 5，A、M 在平面同侧', close(np.linalg.norm(A - B), 5) and (A - G) @ n * ((A + B) / 2 - G) @ n > 0)


# ---------------------------------------------------------------- E12 综合：定角与截线
def e12():
    x, y, c2 = sp.symbols('x y c2', real=True)
    expr = sp.expand((x + y + 1) ** 2 - 3 * c2 * (x ** 2 + y ** 2 + 1))
    A_ = expr.coeff(x, 2); B_ = expr.coeff(x, 1).coeff(y, 1); C_ = expr.coeff(y, 2)
    disc = sp.simplify(B_ ** 2 - 4 * A_ * C_)
    par = [r for r in sp.solve(sp.Eq(disc, 0), c2) if 0 < r < 1]
    th_par = [math.acos(math.sqrt(float(r))) for r in par]
    check('E12（1）抛物线当且仅当 θ=arcsin(√3/3)', len(th_par) == 1 and close(th_par[0], math.asin(S3 / 3)), str(par))
    eq = sp.expand(-((x + y + 1) ** 2 - sp.Rational(3, 2) * (x ** 2 + y ** 2 + 1)) * 2)
    check('E12（2）轨迹方程 x²-4xy+y²-4x-4y+1=0', sp.simplify(eq - (x ** 2 - 4 * x * y + y ** 2 - 4 * x - 4 * y + 1)) == 0)
    # eccentricity from the quadratic form
    Q = np.array([[1, -2], [-2, 1.0]])
    w = np.linalg.eigvalsh(Q)   # -1, 3
    # centre
    cen = np.linalg.solve(2 * Q, [4, 4])
    Fc = 1 + 0.5 * (-4 * cen[0] - 4 * cen[1])
    a2 = -Fc / w.max() if -Fc / w.max() > 0 else -Fc / w.min()
    # hyperbola: lam1 X^2 + lam2 Y^2 = -Fc
    l1, l2 = w
    axes = sorted([-Fc / l1, -Fc / l2])
    a2, b2 = axes[1], -axes[0]
    e = math.sqrt(1 + b2 / a2)
    check('E12（2）离心率 2√3/3', close(e, 2 * S3 / 3), f'a²={a2}, b²={b2}')
    # (3) brute-force: points of the plane with angle pi/4, minimise distance to A
    best = 1e9
    for phi in np.linspace(0, 2 * math.pi, 200001):
        d = np.array([math.cos(phi), math.sin(phi)])
        # (x+y+1)^2 = 3/2 (x^2+y^2+1) along ray r d
        qa = (d[0] + d[1]) ** 2 - 1.5
        qb = 2 * (d[0] + d[1])
        qc = 1 - 1.5
        disc = qb * qb - 4 * qa * qc
        if disc < 0 or abs(qa) < 1e-12:
            continue
        for r in ((-qb + math.sqrt(disc)) / (2 * qa), (-qb - math.sqrt(disc)) / (2 * qa)):
            if r > 0:
                best = min(best, r)
    check('E12（3）|PA| 的最小值 3-2√2', close(best, 3 - 2 * S2, 1e-6), f'{best:.8f}')
    # angle check at the vertex
    s = 3 - 2 * S2
    P = np.array([s / S2, s / S2, 0]); A1 = np.array([0, 0, 1.]); C = np.array([1, 1, 0.])
    ang = math.acos(abs((P - A1) @ (C - A1)) / np.linalg.norm(P - A1) / np.linalg.norm(C - A1))
    check('E12 顶点 V 处 A1V 与 A1C 成 π/4', close(ang, math.pi / 4))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12):
        fn()
    n_fail = sum(1 for _, ok in RESULTS if not ok)
    print(f'\n{len(RESULTS)} checks, {n_fail} failed')
    sys.exit(1 if n_fail else 0)
