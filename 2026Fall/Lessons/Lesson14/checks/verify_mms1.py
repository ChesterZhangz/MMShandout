#!/usr/bin/env python3
"""第十四课 MMS1 例题答案的独立验算（数值与符号）。

每道题由题干出发重新计算：求交点用 numpy 解方程，最值用网格搜索，
不依赖讲义中的推导公式。运行：python3 Lessons/Lesson14/checks/verify_mms1.py
"""
import math
import numpy as np
import sympy as sp

rng = np.random.default_rng(14)
results = []


def check(name, cond, info=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + info if info else ''))


def line_conic(px, py, dx, dy, A, B, C, D, E, F):
    """交点：(px+s dx, py+s dy) 代入 Ax^2+Bxy+Cy^2+Dx+Ey+F=0，返回实根 s。"""
    a = A * dx * dx + B * dx * dy + C * dy * dy
    b = 2 * A * px * dx + B * (px * dy + py * dx) + 2 * C * py * dy + D * dx + E * dy
    c = A * px * px + B * px * py + C * py * py + D * px + E * py + F
    if abs(a) < 1e-14:
        return [] if abs(b) < 1e-14 else [-c / b]
    disc = b * b - 4 * a * c
    if disc < -1e-12:
        return []
    disc = max(disc, 0.0)
    return [(-b - math.sqrt(disc)) / (2 * a), (-b + math.sqrt(disc)) / (2 * a)]


# ---------------- 例1：x^2/4+y^2=1，A 第一象限，B 第二象限，OA⊥OB，面积范围 [4/5,1)
areas = []
for th in np.linspace(1e-4, math.pi / 2 - 1e-4, 20001):
    ra = 1 / math.sqrt(math.cos(th) ** 2 / 4 + math.sin(th) ** 2)
    rb = 1 / math.sqrt(math.cos(th + math.pi / 2) ** 2 / 4 + math.sin(th + math.pi / 2) ** 2)
    areas.append(ra * rb / 2)
areas = np.array(areas)
check('例1 最小值 4/5', abs(areas.min() - 0.8) < 1e-6, f'min={areas.min():.6f}')
check('例1 上界 1 不可达', areas.max() < 1 and areas.max() > 0.9999, f'max={areas.max():.6f}')

# ---------------- 例2：x^2-y^2/b^2=1，AF·BF=0，|AF|=|BF| ⇒ b^2=3；∠EFA=2∠EAF
bb = sp.symbols('bb', positive=True)
c = sp.sqrt(1 + bb)
sol = sp.solve(sp.Eq(1 + c, bb), bb)
check('例2 b^2=3', sol == [3], str(sol))
ok = True
for x0v in np.linspace(1.001, 30, 3000):
    y0v = math.sqrt(3 * (x0v ** 2 - 1))
    A_, F_, E_ = np.array([-1.0, 0]), np.array([2.0, 0]), np.array([x0v, y0v])
    def ang(P, Q, R):
        u, v = Q - P, R - P
        return math.acos(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v))
    al, be = ang(A_, F_, E_), ang(F_, A_, E_)
    ok &= abs(be - 2 * al) < 1e-9
check('例2 ∠EFA=2∠EAF（3000 个点）', ok)

# ---------------- 例3（由第八课移入）：y^2=4x，M 在准线上，MA、MB 的中点在抛物线上，|n| 的最小值 2√2
U = sp.symbols('U', real=True)
def n_of(m):
    coeffs = [float(cf) for cf in sp.Poly(sp.expand(((U + m) / 2)**2 - 2 * (U**2 / 4 - 1)), U).all_coeffs()]
    us = sorted(r.real for r in np.roots(coeffs) if abs(r.imag) < 1e-12)
    if len(us) != 2:
        return None
    A = np.array([us[0]**2 / 4, us[0]]); B = np.array([us[1]**2 / 4, us[1]])
    if abs(A[0] - B[0]) < 1e-12:
        return None
    k = (B[1] - A[1]) / (B[0] - A[0])
    return A[1] - k * A[0]
vals = [abs(n_of(m)) for m in np.linspace(-8, 8, 1601) if abs(m) > 1e-9 and n_of(m) is not None]
best = min(vals)
check('例3 |n| 最小值 2√2（m=±2√2 时取到）', abs(best - 2 * math.sqrt(2)) < 1e-4 and abs(abs(n_of(2 * math.sqrt(2))) - 2 * math.sqrt(2)) < 1e-9, f'{best:.6f}')

# ---------------- 例5：x^2/4+y^2=1，P(4,t)，CD 过 (1,0)
ok = True
for t in rng.uniform(-6, 6, 300):
    if abs(t) < 1e-3:
        continue
    sA = [s for s in line_conic(-2, 0, 6, t, 1, 0, 4, 0, 0, -4) if abs(s) > 1e-9][0]
    sB = [s for s in line_conic(2, 0, 2, t, 1, 0, 4, 0, 0, -4) if abs(s) > 1e-9][0]
    C_ = np.array([-2 + 6 * sA, t * sA])
    D_ = np.array([2 + 2 * sB, t * sB])
    cr = (C_[0] - 1) * (D_[1] - 0) - (C_[1] - 0) * (D_[0] - 1)
    ok &= abs(cr) < 1e-9
check('例5 CD 过定点 (1,0)', ok)

# ---------------- 例6：x^2/4+y^2/3=1
def second_point(P, F):
    d = (P[0] - F[0], P[1] - F[1])
    ss = line_conic(F[0], F[1], d[0], d[1], 3, 0, 4, 0, 0, -12)
    s = [v for v in ss if abs(v - 1) > 1e-9][0]
    return np.array([F[0] + s * d[0], F[1] + s * d[1]])

P_ = np.array([1, 1.5])
Q1, Q2 = second_point(P_, (-1, 0)), second_point(P_, (1, 0))
check('例6（1）直线 3x+10y+12=0', abs(3 * Q1[0] + 10 * Q1[1] + 12) < 1e-9 and abs(3 * Q2[0] + 10 * Q2[1] + 12) < 1e-9)


def inter(p1, p2, p3, p4):
    M = np.array([[p2[0] - p1[0], p3[0] - p4[0]], [p2[1] - p1[1], p3[1] - p4[1]]])
    st = np.linalg.solve(M, np.array([p3[0] - p1[0], p3[1] - p1[1]]))
    return st


def tri(a_, b_, c_):
    return abs((b_[0] - a_[0]) * (c_[1] - a_[1]) - (c_[0] - a_[0]) * (b_[1] - a_[1])) / 2


best, onseg = -1, True
for th in np.linspace(1e-4, math.pi / 2 - 1e-4, 40001):
    P_ = np.array([2 * math.cos(th), math.sqrt(3) * math.sin(th)])
    F1, F2 = np.array([-1.0, 0]), np.array([1.0, 0])
    Q1, Q2 = second_point(P_, F1), second_point(P_, F2)
    st = inter(Q1, F2, Q2, F1)     # R = Q1+s(F2-Q1) = Q2+t(F1-Q2)
    onseg &= (0 < st[0] < 1) and (0 < st[1] < 1)
    R_ = Q1 + st[0] * (F2 - Q1)
    val = tri(F2, Q2, R_) - tri(F1, Q1, R_)
    best = max(best, val)
check('例6（2）R 在两条线段上', onseg)
check('例6（2）S2-S1 最大值 4√3/5', abs(best - 4 * math.sqrt(3) / 5) < 1e-7, f'{best:.8f} vs {4*math.sqrt(3)/5:.8f}')

# ---------------- 例4：x^2-y^2/2=1，渐近线 y=±√2x，F2(√3,0)
ok = True
r2 = math.sqrt(2)
for kv in rng.uniform(-8, 8, 400):
    if abs(kv) < 1e-2 or abs(abs(kv) - r2) < 1e-2:
        continue
    xc = kv * math.sqrt(3) / (kv - r2)
    xd = kv * math.sqrt(3) / (kv + r2)
    C_, D_ = np.array([xc, r2 * xc]), np.array([xd, -r2 * xd])
    M_ = (C_ + D_) / 2
    Pp = [M_ + s * np.array([1, r2]) for s in line_conic(M_[0], M_[1], 1, r2, 2, 0, -1, 0, 0, -2)]
    Qq = [M_ + s * np.array([1, -r2]) for s in line_conic(M_[0], M_[1], 1, -r2, 2, 0, -1, 0, 0, -2)]
    if len(Pp) != 1 or len(Qq) != 1:
        ok = False
        continue
    sl = (Qq[0][1] - Pp[0][1]) / (Qq[0][0] - Pp[0][0])
    ok &= abs(sl - kv) < 1e-7 * max(1, abs(kv))
check('例4 PQ 的斜率等于 k', ok)

# ---------------- 例7：C1：y^2=4ax，C2：x^2=4y，公切线切点 Q、R，△PQR 直角 ⇒ a=√2/4 或 2√2
def pqr(av):
    # 公切线 y=kx+m：与 C2 相切 m=-k^2；与 C1 相切 km=a
    kk = -av ** (1 / 3)
    m = -kk * kk
    R_ = np.array([2 * kk, kk * kk])
    yq = 2 * av / kk
    Q_ = np.array([yq * yq / (4 * av), yq])
    # 验证 Q、R 在切线上且为切点
    assert abs(Q_[1] - (kk * Q_[0] + m)) < 1e-9 and abs(R_[1] - (kk * R_[0] + m)) < 1e-9
    xp = 4 * av ** (1 / 3)
    P_ = np.array([xp, xp * xp / 4])
    assert abs(P_[1] ** 2 - 4 * av * P_[0]) < 1e-7
    return P_, Q_, R_

sols = []
grid = np.exp(np.linspace(math.log(0.01), math.log(100), 200001))
def fs(av):
    P_, Q_, R_ = pqr(av)
    return [np.dot(Q_ - P_, R_ - P_), np.dot(P_ - Q_, R_ - Q_), np.dot(P_ - R_, Q_ - R_)]
vals = np.array([fs(av) for av in grid[::50]])
for j in range(3):
    sg = np.sign(vals[:, j])
    for i in np.where(sg[:-1] * sg[1:] < 0)[0]:
        lo, hi = grid[::50][i], grid[::50][i + 1]
        for _ in range(80):
            mid = (lo + hi) / 2
            if np.sign(fs(mid)[j]) == np.sign(fs(lo)[j]):
                lo = mid
            else:
                hi = mid
        sols.append((lo + hi) / 2)
sols.sort()
check('例7 a=√2/4 或 2√2', len(sols) == 2 and abs(sols[0] - math.sqrt(2) / 4) < 1e-8 and abs(sols[1] - 2 * math.sqrt(2)) < 1e-8, str(sols))

# ---------------- 例8：x^2=4y，F(0,1)，圆 x^2+(y-1)^2=1，面积之和最小值 2
best = 1e9
for kv in np.linspace(-5, 5, 20001):
    xs = sorted(np.roots([1, -4 * kv, -4]).real)
    A_ = np.array([xs[0], xs[0] ** 2 / 4]); B_ = np.array([xs[1], xs[1] ** 2 / 4])
    u = np.array([1, kv]) / math.hypot(1, kv)
    F_ = np.array([0, 1.0])
    C_, D_ = F_ - u, F_ + u
    # 切线交点：y=x1 x/2 - x1^2/4
    M = np.array([[xs[0] / 2, -1], [xs[1] / 2, -1]])
    P_ = np.linalg.solve(M, np.array([xs[0] ** 2 / 4, xs[1] ** 2 / 4]))
    S = tri(A_, C_, P_) + tri(B_, D_, P_)
    best = min(best, S)
check('例8 面积之和最小值 2', abs(best - 2) < 1e-9, f'{best:.10f}')

# ---------------- 例9：Q_P 的轨迹与 f(P) 的范围，答案 C
fv, onarc, onseg = [], 0, 0
for phi in np.linspace(0, 2 * math.pi, 20001):
    pa, pb = 4 + 2 * math.cos(phi), 2 + 2 * math.sin(phi)
    qx = min(max(0, pa - 1), pa + 1)
    qy = min(max(0, pb - 1), pb + 1)
    fv.append(math.hypot(qx, qy))
    if abs((qx - 3) ** 2 + (qy - 1) ** 2 - 4) < 1e-9:
        onarc += 1
    elif abs(qy) < 1e-12:
        onseg += 1
fv = np.array(fv)
check('例9 ① 轨迹含 x 轴上的线段（不是圆）', onseg > 0 and onarc > 0)
check('例9 ② f(P) 范围 [√10-2,√10+2]', abs(fv.min() - (math.sqrt(10) - 2)) < 1e-4 and abs(fv.max() - (math.sqrt(10) + 2)) < 1e-4)

# ---------------- 例10：x^2/2+y^2=1，互相垂直的切线交点轨迹 x^2+y^2=3
ok = True
for kv in rng.uniform(-5, 5, 300):
    if abs(kv) < 1e-2:
        continue
    for s1 in (1, -1):
        for s2 in (1, -1):
            m1 = s1 * math.sqrt(2 * kv * kv + 1)
            m2 = s2 * math.sqrt(2 / kv ** 2 + 1)
            # 检查相切：代入后判别式为 0
            for kk, mm in ((kv, m1), (-1 / kv, m2)):
                disc = (4 * kk * mm) ** 2 - 4 * (1 + 2 * kk * kk) * (2 * mm * mm - 2)
                ok &= abs(disc) < 1e-7 * (1 + mm * mm * kk * kk)
            Pp = np.linalg.solve(np.array([[kv, -1], [-1 / kv, -1]]), np.array([-m1, -m2]))
            ok &= abs(Pp @ Pp - 3) < 1e-8
# 纯粹性：圆上的点（x^2≠2）作两条切线斜率之积为 -1
for ph in rng.uniform(0, 2 * math.pi, 300):
    px, py = math.sqrt(3) * math.cos(ph), math.sqrt(3) * math.sin(ph)
    if abs(px * px - 2) < 1e-3:
        continue
    ks = np.roots([px * px - 2, -2 * px * py, py * py - 1])
    ok &= np.all(np.abs(ks.imag) < 1e-9) and abs(ks[0].real * ks[1].real + 1) < 1e-8
check('例10 轨迹 x^2+y^2=3（完备性与纯粹性）', ok)

# ---------------- 例11：x^2/8+y^2/4=1
vals = []
for xv in np.linspace(1e-6, 2 * math.sqrt(2) - 1e-6, 200001):
    yv = math.sqrt(4 - xv * xv / 2)
    vals.append(math.hypot(4 - 4 * xv, -4 * yv))
vals = np.array(vals)
check('例11（1）范围 [4√3,4√5)', abs(vals.min() - 4 * math.sqrt(3)) < 1e-6 and vals.max() < 4 * math.sqrt(5) and vals.max() > 4 * math.sqrt(5) - 1e-4)
best = 0
for th in np.linspace(1e-4, math.pi / 2 - 1e-4, 40001):
    A_ = np.array([2 * math.sqrt(2) * math.cos(th), 2 * math.sin(th)])
    B_, E_ = -A_, np.array([A_[0], 0])
    d = E_ - B_
    ss = [s for s in line_conic(B_[0], B_[1], d[0], d[1], 1, 0, 2, 0, 0, -8) if abs(s) > 1e-9]
    C_ = B_ + ss[0] * d
    best = max(best, tri(A_, B_, C_))
check('例11（2）面积最大值 32/9', abs(best - 32 / 9) < 1e-7, f'{best:.8f}')

# ---------------- 例12：y^2=4x，P(s,t)，法线与抛物线的另一个交点 Q，|PQ|=4(s+1)^{3/2}/s，最小值 6√3
ok, best, sbest = True, 1e9, None
for sv in np.linspace(0.01, 20, 40000):
    tv = 2 * math.sqrt(sv)
    # 切线斜率由隐函数求导 2y y'=4 ⇒ y'=2/t；法线方向 (1,-t/2)
    d = (1.0, -tv / 2)
    ss = [u for u in line_conic(sv, tv, d[0], d[1], 0, 0, 1, -4, 0, 0) if abs(u) > 1e-9]
    Q_ = np.array([sv + ss[0] * d[0], tv + ss[0] * d[1]])
    L = math.hypot(Q_[0] - sv, Q_[1] - tv)
    ok &= abs(L - 4 * (sv + 1) ** 1.5 / sv) < 1e-7 * L
    if L < best:
        best, sbest = L, sv
check('例12 |PQ|=4(s+1)^{3/2}/s', ok)
check('例12 最小值 6√3（s=2）', abs(best - 6 * math.sqrt(3)) < 1e-6 and abs(sbest - 2) < 1e-2, f'{best:.8f} at s={sbest:.4f}')

n_fail = sum(1 for _, okk in results if not okk)
print(f'{len(results)} checks, {n_fail} failed')
raise SystemExit(1 if n_fail else 0)
