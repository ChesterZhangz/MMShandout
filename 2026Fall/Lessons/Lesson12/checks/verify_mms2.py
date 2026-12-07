#!/usr/bin/env python3
"""第十二课 MMS2：逐题独立验算（数值采样、坐标计算与符号计算，均从题设出发）。

    python3 Lessons/Lesson12/checks/verify_mms2.py
"""
import math
import sys

import numpy as np
import sympy as sp

RESULTS = []
S2, S3 = math.sqrt(2), math.sqrt(3)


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


def conic_axes(pts2):
    x, y = pts2[:, 0], pts2[:, 1]
    M = np.column_stack([x * x, x * y, y * y, x, y, np.ones_like(x)])
    A, B, C, D, E, F = np.linalg.svd(M)[2][-1]
    Q = np.array([[A, B / 2], [B / 2, C]])
    c = np.linalg.solve(2 * Q, [-D, -E])
    Fc = F + 0.5 * (D * c[0] + E * c[1])
    ax = np.sqrt(-Fc / np.linalg.eigvalsh(Q))
    return max(ax), min(ax), c


# ---------------------------------------------------------------- E01 阳光下的球
def e01():
    O1 = np.array([0, 0, 1.0]); d = np.array([math.cos(math.pi / 3), 0, -math.sin(math.pi / 3)])
    u, v = basis_of_plane(d)
    pts = []
    for t in np.linspace(0, 2 * math.pi, 721)[:-1]:
        q = O1 + math.cos(t) * u + math.sin(t) * v          # tangent point (ray direction d tangent to the sphere)
        lam = -q[2] / d[2]
        pts.append((q + lam * d)[:2])
    pts = np.array(pts)
    a, b, cen = conic_axes(pts)
    c = math.sqrt(a * a - b * b)
    T = np.zeros(2)
    sums = [np.linalg.norm(p - T) + np.linalg.norm(p - (2 * cen - T)) for p in pts]
    check('E01 长轴长 4√3/3，离心率 1/2', close(2 * a, 4 * S3 / 3) and close(b, 1) and close(c / a, 0.5), f'a={a:.6f}, b={b:.6f}')
    check('E01 切点 T 为焦点', max(sums) - min(sums) < 1e-9 and close(np.linalg.norm(cen - T), c))


# ---------------------------------------------------------------- E02 圆锥面的截线
def e02():
    al = math.pi / 6

    def section_points(be, SM=2.0):
        n = np.array([math.cos(be), 0, math.sin(be)])
        M = np.array([0, 0, -SM])
        out = []
        for t in np.linspace(0, 2 * math.pi, 721)[:-1]:
            dd = np.array([math.sin(al) * math.cos(t), math.sin(al) * math.sin(t), -math.cos(al)])
            for sgn in (1, -1):
                lam = n @ M / (n @ (sgn * dd)) if abs(n @ dd) > 1e-12 else None
                if lam is not None and lam > 0:
                    out.append(lam * sgn * dd)
        u, v = basis_of_plane(n)
        P = np.array(out)
        return np.column_stack([(P - M) @ u, (P - M) @ v])

    p2 = section_points(math.pi / 3)
    a, b, _ = conic_axes(p2)
    e = math.sqrt(a * a - b * b) / a
    check('E02 与轴成 π/3：椭圆，e=√3/3，2a=3，b²=3/2（SM=2）', close(e, S3 / 3) and close(2 * a, 3) and close(b * b, 1.5), f'e={e:.6f}')
    # parabola iff the plane's angle with the axis equals al: test discriminant of the fitted conic
    x, y, z, k = sp.symbols('x y z k', real=True)
    cone = x ** 2 + y ** 2 - z ** 2 / 3                       # half-angle pi/6 about the z axis
    res = []
    for th in (math.pi / 6, math.pi / 4, math.pi / 3, 5 * math.pi / 12):   # angle with the base plane
        be = math.pi / 2 - th                                 # angle with the axis
        # plane z = -2 + x * tan(th) has angle th with the base
        expr = sp.expand(cone.subs(z, -2 + x * sp.tan(sp.Float(th))))
        A_ = float(expr.coeff(x, 2)); C_ = float(expr.coeff(y, 2)); B_ = float(expr.coeff(x, 1).coeff(y, 1))
        res.append((round(math.degrees(th)), B_ * B_ - 4 * A_ * C_))
    par = [t for t, dsc in res if abs(dsc) < 1e-9]
    check('E02 抛物线当且仅当与底面成 π/3', par == [60], str(res))


# ---------------------------------------------------------------- E03 面积为定值
def e03():
    A = np.zeros(3); Bv = np.array([0, S3, 1.0])     # |AB|=2, angle with z=0 is pi/6
    u = Bv / 2
    pts = []
    for phi in np.linspace(0, 2 * math.pi, 1441)[:-1]:
        w = np.array([math.cos(phi), math.sin(phi), 0])
        # distance from r*w to line AB equals 1: r*|w x u| = 1
        cr = np.linalg.norm(np.cross(w, u))
        pts.append(w[:2] / cr)
    pts = np.array(pts)
    a, b, cen = conic_axes(pts)
    area = [0.5 * 2 * np.linalg.norm(np.cross(np.array([p[0], p[1], 0]), u)) for p in pts[::37]]
    check('E03 椭圆以 A 为中心，长轴 4，e=√3/2', close(2 * a, 4) and close(b, 1) and np.linalg.norm(cen) < 1e-9 and close(math.sqrt(a * a - b * b) / a, S3 / 2),
          f'a={a:.6f}, b={b:.6f}')
    check('E03 轨迹上 △ABP 的面积为 1', all(close(x, 1) for x in area))


# ---------------------------------------------------------------- E04 松江：表面上到 A 距离为定值的曲线
def e04():
    r = 2 / S3
    total = 0.0
    faces = []
    for axis in range(3):
        for val in (0.0, 1.0):
            faces.append((axis, val))
    for axis, val in faces:
        others = [i for i in range(3) if i != axis]
        d = val                                       # distance from A=(0,0,0) to the face plane
        if d >= r:
            continue
        rho = math.sqrt(r * r - d * d)
        ts = np.linspace(0, 2 * math.pi, 400001)
        X = rho * np.cos(ts); Y = rho * np.sin(ts)    # centre = projection of A = origin of the face coordinates
        inside = (X >= -1e-12) & (X <= 1 + 1e-12) & (Y >= -1e-12) & (Y <= 1 + 1e-12)
        total += rho * (ts[1] - ts[0]) * np.sum(inside[:-1] & inside[1:])
    check('E04 曲线长度 5√3π/6', close(total, 5 * S3 * math.pi / 6, 1e-4), f'{total:.6f} vs {5 * S3 * math.pi / 6:.6f}')


# ---------------------------------------------------------------- E05 平面 ACC1A1 内满足 D1P·CP=0 的点
def e05():
    # D 为原点，DA、DC、DD1 为坐标轴，棱长 2
    A = np.array([2.0, 0, 0]); C = np.array([0.0, 2, 0]); A1 = np.array([2.0, 0, 2]); D1 = np.array([0.0, 0, 2])
    u = (C - A) / np.linalg.norm(C - A); v = (A1 - A) / 2           # 平面 ACC1A1 的正交单位基
    g = np.linspace(-1, 4, 2501)
    U, V = np.meshgrid(g, np.linspace(-1, 3, 2001))
    P = A + U[..., None] * u + V[..., None] * v
    F = np.einsum('ijk,ijk->ij', P - D1, P - C)                     # D1P·CP
    area = np.count_nonzero(F <= 0) * (g[1] - g[0]) * (4 / 2000)
    check('E05 区域面积 3π/2（网格计数）', abs(area - 1.5 * math.pi) < 2e-2, f'{area:.4f}')
    # 球心 M、半径、到平面的距离与截面圆半径
    M = (D1 + C) / 2; R = np.linalg.norm(D1 - C) / 2
    n = np.cross(u, v); d = abs(np.dot(M - A, n))
    check('E05 R=√2，d=√2/2，r²=3/2', close(R, S2) and close(d, S2 / 2) and close(R * R - d * d, 1.5))
    # 解法二：D1 的射影 D1' 为 A1C1 的中点，D1D1'=√2，D1'C=√6
    D1p = D1 - np.dot(D1 - A, n) * n
    check("E05 D1' 为 A1C1 的中点，D1'C=√6", np.allclose(D1p, [1, 1, 2]) and close(np.linalg.norm(D1p - C), math.sqrt(6)))
    # 圆有一部分在矩形 ACC1A1 之外（平面无界）
    check('E05 圆超出矩形：中心 (3√2/2,1)，半径 √6/2 > 2√2-3√2/2', math.sqrt(6) / 2 > 2 * S2 - 1.5 * S2)


# ---------------------------------------------------------------- E06 侧面内的抛物线
def e06():
    rng = np.random.default_rng(3)
    ok = True
    for _ in range(2000):
        xx = rng.uniform(0, 2)
        yy = xx * xx / 4 + 1
        P = np.array([2.0, xx, yy])                   # face x=2 (A origin, AB x, AD y, AA1 z), face coords (BC, BB1)
        A1 = np.array([0, 0, 2.0]); B1 = np.array([2, 0, 2.0])
        d_line = np.linalg.norm(np.cross(P - A1, B1 - A1)) / np.linalg.norm(B1 - A1)
        ok &= close(d_line, P[2], 1e-12)
    # converse on a grid: points of the face satisfying the condition lie on the curve
    g = np.linspace(0, 2, 801)
    U, V = np.meshgrid(g, g)
    d_line = np.sqrt(U ** 2 + (V - 2) ** 2)
    mask = np.abs(d_line - V) < 2e-3
    ok2 = np.all(np.abs(V[mask] - (U[mask] ** 2 / 4 + 1)) < 1e-2)
    xs = np.linspace(0, 2, 200001)
    PA = np.sqrt(4 + xs ** 2 + (xs ** 2 / 4 + 1) ** 2)
    check('E06 轨迹 y=x²/4+1（0≤x≤2）', ok and ok2)
    check('E06 |PA| 的最小值 √5，在 BB1 中点取到', close(PA.min(), math.sqrt(5)) and xs[np.argmin(PA)] < 1e-9)


# ---------------------------------------------------------------- E07 旗杆
def e07():
    ok = True
    for phi in np.linspace(0, 2 * math.pi, 721)[:-1]:
        x, y = -16 + 24 * math.cos(phi), 24 * math.sin(phi)
        a1 = math.atan2(10, math.hypot(x, y)); a2 = math.atan2(15, math.hypot(x - 20, y))
        ok &= abs(a1 - a2) < 1e-12
    # converse: equal angles on a grid imply the circle
    g = np.linspace(-45, 15, 1201)
    X, Y = np.meshgrid(g, g)
    F = 10 * np.hypot(X - 20, Y) - 15 * np.hypot(X, Y)
    near = np.abs(F) < 0.05
    ok2 = np.all(np.abs(np.hypot(X[near] + 16, Y[near]) - 24) < 0.2)
    check('E07 轨迹为圆 (x+16)²+y²=24²，选 B', ok and ok2)


# ---------------------------------------------------------------- E08 闵行（题池）
def e08():
    verts = [(3 * S2, 0), (3, 3), (-3 * S2, 0), (-3, -3)]
    f = lambda x, y: abs(y) + abs(x - y) / S2 - 3
    ok = all(abs(f(*v)) < 1e-12 for v in verts)
    for i in range(4):
        A, B = verts[i], verts[(i + 1) % 4]
        ok &= all(abs(f(A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]))) < 1e-12 for t in np.linspace(0, 1, 101))
    area = 0.5 * abs(sum(verts[i][0] * verts[(i + 1) % 4][1] - verts[(i + 1) % 4][0] * verts[i][1] for i in range(4)))
    xs = np.linspace(-5, 5, 2001)
    X, Y = np.meshgrid(xs, xs)
    est = np.sum(np.abs(Y) + np.abs(X - Y) / S2 <= 3) * (xs[1] - xs[0]) ** 2
    check('E08 轨迹为平行四边形，面积 18√2，选 B', ok and close(area, 18 * S2) and abs(est - area) < 0.05, f'{area:.6f}, {est:.4f}')


# ---------------------------------------------------------------- E09 心形线
def e09():
    best = 0
    poly = []
    for t in np.linspace(0, 2 * math.pi, 20001)[:-1]:
        c, s = math.cos(t), math.sin(t)
        # rho^2 = 1 + rho^2 |c| s  -> rho^2 (1 - |c| s) = 1
        k = 1 - abs(c) * s
        rho = math.sqrt(1 / k)
        best = max(best, rho)
        poly.append((rho * c, rho * s))
    poly = np.array(poly)
    area = 0.5 * abs(np.dot(poly[:, 0], np.roll(poly[:, 1], -1)) - np.dot(poly[:, 1], np.roll(poly[:, 0], -1)))
    lat = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if i * i + j * j == 1 + abs(i) * j]
    check('E09 最大距离 √2，面积大于 3，选 A', close(best, S2, 1e-6) and area > 3 and len(lat) == 6, f'max={best:.6f}, area={area:.5f}, 整点 {lat}')


# ---------------------------------------------------------------- E10 x|x|/4+y|y|/3=-1
def e10():
    ok_unique = True; ys = []
    xs = np.linspace(-6, 6, 2401)
    for x0 in xs:
        sols = []
        for sgn in (1, -1):                      # y>=0 : y^2/3 = -1 - x|x|/4 ; y<0 : -y^2/3 = -1 - x|x|/4
            rhs = (-1 - x0 * abs(x0) / 4) * 3 * sgn
            if rhs >= 0:
                y0 = sgn * math.sqrt(rhs)
                if (sgn == 1 and y0 >= 0) or (sgn == -1 and y0 < 0):
                    sols.append(y0)
        sols = sorted(set(round(v, 12) for v in sols))
        ok_unique &= len(sols) == 1
        ys.append(sols[0] if sols else None)
    dec = all(ys[i] > ys[i + 1] for i in range(len(ys) - 1))
    check('E10 每条竖直线恰交一点，且函数严格减，选 A', ok_unique and dec)


# ---------------------------------------------------------------- E11 宝山：圆锥中的周长最小值
def e11():
    S = np.array([0, 0, 1.0]); A = np.array([0, -1, 0.]); C = np.array([0, 1, 0.]); B = np.array([1, 0, 0.])
    t = np.linspace(0, 1, 2000001)
    E = A[None, :] + t[:, None] * (B - A)[None, :]
    per = np.linalg.norm(E - S, axis=1) + np.linalg.norm(E - C, axis=1) + np.linalg.norm(S - C)
    check('E11 周长最小值 1+√2+√3', close(per.min(), 1 + S2 + S3, 1e-9) and abs(np.linalg.norm(A - B) - np.linalg.norm(B - C)) < 1e-12, f'{per.min():.10f}')


# ---------------------------------------------------------------- E12 宝山：遮阳篷
def e12():
    h = 3 * S2
    A = np.array([3 * S2, 0, 0]); B = np.array([-3 * S2, 0, 0])
    sun = np.array([0, math.cos(math.pi / 6), -math.sin(math.pi / 6)])   # rays travel toward +y (east), downward
    best = (0, None)
    for deg in np.linspace(0.5, 179.5, 3591):
        th = math.radians(deg)
        C = np.array([0, h * math.cos(th), h * math.sin(th)])
        Cp = C + (-C[2] / sun[2]) * sun
        area = 0.5 * np.linalg.norm(np.cross(B - A, Cp - A))
        if area > best[0]:
            best = (area, deg)
    check('E12 遮阳篷与地面成 60° 时影子面积最大（最大值 36）', abs(best[1] - 60) < 0.06 and close(best[0], 36, 1e-6), f'{best}')


# ---------------------------------------------------------------- E13 浦东：圆柱中的光线
def e13():
    O = np.array([0, 0, 1.5])
    n_phi, n_t = 2000, 2000
    phis = np.linspace(0, math.pi, n_phi + 1)
    ts = np.linspace(-1, 1, n_t + 1)
    area = 0.0
    for i in range(n_phi):
        ph = (phis[i] + phis[i + 1]) / 2
        A = np.array([math.cos(ph), math.sin(ph), 3])
        dA = np.array([-math.sin(ph), math.cos(ph), 0])
        for_t = (ts[:-1] + ts[1:]) / 2
        # surface X(phi,t) = O + t (A - O); X_phi = t dA ; X_t = A - O
        cr = np.linalg.norm(np.cross(dA, A - O))
        area += np.sum(np.abs(for_t) * cr) * (phis[1] - phis[0]) * (ts[1] - ts[0])
    check('E13 扫过的面积 √13π/2', close(area, math.sqrt(13) * math.pi / 2, 1e-5), f'{area:.6f}')


# ---------------------------------------------------------------- E14 普陀：扶梯
def e14():
    L = 4 / (1 / 3)                                  # escalator length
    chord = math.sqrt(L * L - 16)
    ang = 2 * math.asin(chord / 16)
    walk = 8 * ang / 2
    p = lambda deg, z: np.array([8 * math.cos(math.radians(deg)), 8 * math.sin(math.radians(deg)), z])
    A, B, C, D = p(0, -4), p(-90, 0), p(-45, 0), p(45, 4)
    ok_len = close(np.linalg.norm(B - A), 12) and close(np.linalg.norm(D - C), 12)
    ok_ang = close(math.asin(4 / np.linalg.norm(B - A)), math.asin(1 / 3)) and close(math.asin(4 / np.linalg.norm(D - C)), math.asin(1 / 3))
    cosv = abs((B - A) @ (D - C)) / np.linalg.norm(B - A) / np.linalg.norm(D - C)
    check('E14（1）步行路程 2π', close(walk, 2 * math.pi) and close(ang, math.pi / 2))
    check('E14（2）cos=(4√2-1)/9', ok_len and ok_ang and close(cosv, (4 * S2 - 1) / 9), f'{cosv:.10f}')


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14):
        fn()
    n_fail = sum(1 for _, ok in RESULTS if not ok)
    print(f'\n{len(RESULTS)} checks, {n_fail} failed')
    sys.exit(1 if n_fail else 0)
