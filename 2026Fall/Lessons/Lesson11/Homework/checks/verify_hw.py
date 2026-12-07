#!/usr/bin/env python3
"""第十一课课后作业（MMS1、MMS2）答案的独立验算．

    python3 -I verify_hw.py

每项用坐标、数值搜索或随机采样独立计算，打印 PASS；全部通过时以 0 退出．
"""
import itertools
import math
import random
import sys

import numpy as np

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name)


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def angle_lines(u, v):
    u, v = np.asarray(u, float), np.asarray(v, float)
    return math.acos(min(1.0, abs(u @ v) / np.linalg.norm(u) / np.linalg.norm(v)))


def normal(a, b, c):
    a, b, c = (np.asarray(x, float) for x in (a, b, c))
    return np.cross(b - a, c - a)


def dist_point_plane(p, a, b, c):
    n = normal(a, b, c)
    return abs((np.asarray(p, float) - np.asarray(a, float)) @ n) / np.linalg.norm(n)


def dihedral(p, a, b, q):
    """二面角 P-AB-Q 的大小：在棱上取垂足，比较两个半平面内垂直于棱的向量．"""
    p, a, b, q = (np.asarray(x, float) for x in (p, a, b, q))
    e = (b - a) / np.linalg.norm(b - a)
    u = (p - a) - ((p - a) @ e) * e
    v = (q - a) - ((q - a) @ e) * e
    return math.acos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))


def line_plane_angle(p, q, a, b, c):
    n = normal(a, b, c)
    d = np.asarray(q, float) - np.asarray(p, float)
    return math.asin(abs(d @ n) / np.linalg.norm(d) / np.linalg.norm(n))


# ---------------- MMS1 ----------------
# 1.1 宝山 2026 T11：圆柱 OA=3，A1B 与底面成 30°，∠AOP=120°，求 cos
A = np.array([-3, 0, 0.]); B = np.array([3, 0, 0.])
h = 6 * math.tan(math.radians(30))
A1 = np.array([-3, 0, h])
ok = True
for s in (1, -1):
    ang = math.radians(60)
    P = np.array([3 * math.cos(ang), s * 3 * math.sin(ang), 0])
    ok &= close(math.degrees(math.acos((A - np.zeros(3)) @ (P) / 9)), 120)
    ok &= close(math.cos(angle_lines(B - A1, P - A)), 0.75)
ok &= close(math.degrees(line_plane_angle(A1, B, [0, 0, 0], [1, 0, 0], [0, 1, 0])), 30)
check('MMS1 1.1 cos = 3/4（P 在 AB 两侧均同）', ok)

# 1.2 虹口 2026 T15：R=√3，二面角 A-BC-D=π/3，答案 D
R = math.sqrt(3)
B = np.array([-R, 0, 0.]); D = np.array([R, 0, 0.]); O = np.zeros(3); A = np.array([0, 0, R])


def config(phi):
    C = np.array([R * math.cos(phi), R * math.sin(phi), 0])
    E = (B + C) / 2
    return C, E


# 由二面角为 π/3 数值求出 C 的位置
phis = np.linspace(0.01, math.pi - 0.01, 200001)
vals = [abs(dihedral(A, B, config(f)[0], D) - math.pi / 3) for f in phis[::100]]
phi0 = phis[::100][int(np.argmin(vals))]
lo, hi = phi0 - 0.02, phi0 + 0.02
for _ in range(100):
    mid = (lo + hi) / 2
    if (dihedral(A, B, config(mid)[0], D) - math.pi / 3) * (dihedral(A, B, config(lo)[0], D) - math.pi / 3) <= 0:
        hi = mid
    else:
        lo = mid
C, E = config(lo)
check('MMS1 1.2 二面角 A-BC-D = π/3 时 CD=2', close(np.linalg.norm(C - D), 2, 1e-7))
optA = close(angle_lines(E - A, D - C), math.pi / 6, 1e-6)
optB = close(line_plane_angle(E, A, A, B, D), math.pi / 6, 1e-6)
abe = math.acos((A - B) @ (E - B) / np.linalg.norm(A - B) / np.linalg.norm(E - B))
optC = close(math.sin(2 * abe), math.sqrt(2) / 3, 1e-6)
optD = close(0.5 * np.linalg.norm(np.cross(E - B, D - B)), math.sqrt(2), 1e-6)
check('MMS1 1.2 仅选项 D 成立', (not optA) and (not optB) and (not optC) and optD)
check('MMS1 1.2 选项 A 的角为 π/3、B 的正弦为 √6/6、C 的值为 2√2/3',
      close(angle_lines(E - A, D - C), math.pi / 3, 1e-6)
      and close(math.sin(line_plane_angle(E, A, A, B, D)), math.sqrt(6) / 6, 1e-6)
      and close(math.sin(2 * abe), 2 * math.sqrt(2) / 3, 1e-6))

# 2.1 黄浦 2025 二模 T9：棱长 2 的正方体，A 在 α 与平面 BCD 之间，A 到 α 距离 2
A = np.zeros(3); B = np.array([2, 0, 0.]); C = np.array([0, 2, 0.]); D = np.array([0, 0, 2.])
n = np.array([1, 1, 1.]) / math.sqrt(3)  # 平面 BCD 的单位法向量，指向远离 A 的一侧
dA_BCD = dist_point_plane(A, B, C, D)
# α：法向量 n，位于 A 的另一侧（-n 方向）距离 2
alpha_c = A - 2 * n
BB1 = abs((B - alpha_c) @ n)
check('MMS1 2.1 BB1 = 2 + 2√3/3 ≈ 3.15', close(dA_BCD, 2 * math.sqrt(3) / 3) and close(BB1, 2 + 2 * math.sqrt(3) / 3)
      and round(BB1, 2) == 3.15)

# 2.2 黄浦 2025 二模 T16：随机四面体，枚举所有满足条件的平面，统计不同距离个数
random.seed(11)
fr = [1 / 3, 1 / 2, 2 / 3]


def counts_for_tetra(V):
    found = set()
    labels = range(4)
    edges = list(itertools.combinations(labels, 2))
    # 枚举平面：由三条棱上的分点确定（端点比例取 1/3、1/2、2/3）
    pts = []
    for (i, j) in edges:
        for t in fr:
            pts.append(((i, j), V[i] + t * (V[j] - V[i])))
    for (e1, p1), (e2, p2), (e3, p3) in itertools.combinations(pts, 3):
        if len({e1, e2, e3}) < 3:
            continue
        nn = np.cross(p2 - p1, p3 - p1)
        if np.linalg.norm(nn) < 1e-9:
            continue
        nn = nn / np.linalg.norm(nn)
        sd = [(V[k] - p1) @ nn for k in labels]
        if min(abs(x) for x in sd) < 1e-9:
            continue
        if all(x > 0 for x in sd) or all(x < 0 for x in sd):
            continue
        # 条件②：与每条棱的交点必须是中点或三等分点
        good = True
        for (i, j) in edges:
            if sd[i] * sd[j] < 0:
                t = sd[i] / (sd[i] - sd[j])
                if min(abs(t - f) for f in fr) > 1e-7:
                    good = False
                    break
        if not good:
            continue
        d = sorted(abs(x) for x in sd)
        distinct = 1 + sum(1 for a, b in zip(d, d[1:]) if abs(a - b) > 1e-7 * max(1, b))
        found.add(distinct)
    return found


allfound = set()
for _ in range(5):
    V = [np.array([random.uniform(-3, 3) for _ in range(3)]) for _ in range(4)]
    allfound |= counts_for_tetra(V)
check('MMS1 2.2 不同值个数的集合为 {1,2,3}', allfound == {1, 2, 3})

# 3.1 长宁 2026 T19(2)：二面角 Q-AC-D 的余弦值 1/3
A = np.zeros(3); B = np.array([1, 0, 0.]); C = np.array([1, 1, 0.]); D = np.array([0, 2, 0.])
PA = math.sqrt(2) * math.sqrt(2)
P = np.array([0, 0, PA])
check('MMS1 3.1 PC 与底面成 arctan√2', close(math.tan(line_plane_angle(P, C, A, B, D)), math.sqrt(2)))
# 由 PB ∥ 平面 AQC 数值求 Q
best = None
for k in range(1, 100000):
    lam = k / 100000
    Q = P + lam * (D - P)
    nn = normal(A, Q, C)
    v = abs((B - P) @ nn) / np.linalg.norm(nn)
    if best is None or v < best[0]:
        best = (v, lam, Q)
_, lam, Q = best
check('MMS1 3.1 PQ:QD = 1:2', close(lam, 1 / 3, 1e-4))
Q = P + (D - P) / 3
check('MMS1 3.1 cos(二面角 Q-AC-D) = 1/3', close(math.cos(dihedral(Q, A, C, D)), 1 / 3))

# 3.2 普陀 2024 T18(2)：折叠后二面角 P-BC-E
E = np.zeros(3); Bp = np.array([3, 0, 0.]); Dp = np.array([0, math.sqrt(3), 0.]); Cp = np.array([2, math.sqrt(3), 0.])
Aorig = np.array([-1, 0, 0.])
ok = close(np.linalg.norm(Bp - Cp), np.linalg.norm(Aorig - Dp)) and close(np.linalg.norm(Dp - Cp), 2) \
    and close(math.degrees(math.acos((Aorig - Bp) @ (Cp - Bp) / 4 / 2)), 60)
check('MMS1 3.2 翻折前等腰梯形数据（AE=1，DE=√3，EB=3）', ok)
angs = []
for phi in np.linspace(0.001, math.pi - 0.001, 20001):
    Pp = np.array([math.cos(phi), 0, math.sin(phi)])  # 绕 DE 旋转，PE=1
    if close(line_plane_angle(E, Pp, E, Bp, Cp), math.pi / 3, 2e-4):
        angs.append(round(math.tan(dihedral(Pp, Bp, Cp, E)), 3))
check('MMS1 3.2 二面角 P-BC-E 的正切值为 2/5 或 2/7', set(angs) <= {0.4, 0.286} and {0.4, 0.286} <= set(angs))
for phi in (math.pi / 3, 2 * math.pi / 3):
    Pp = np.array([math.cos(phi), 0, math.sin(phi)])
    t = math.tan(dihedral(Pp, Bp, Cp, E))
    ok = close(t, 2 / 5) if phi < 1.5 else close(t, 2 / 7)
    check(f'MMS1 3.2 ∠PEB={phi:.4f} 时 tan 精确值', ok and close(np.linalg.norm(Pp - Dp), 2))

# ---------------- MMS2 ----------------
# 1.1 奉贤 2026 T7：正四棱台中 AA1 ⊥ D1B1（随机尺寸）
ok = True
for _ in range(20):
    a, b, hgt = random.uniform(1, 5), random.uniform(0.2, 0.9), random.uniform(0.5, 4)
    b *= a
    A = np.array([a, 0, 0]); A1 = np.array([b, 0, hgt])
    B1 = np.array([0, b, hgt]); D1 = np.array([0, -b, hgt])
    ok &= close(angle_lines(A1 - A, B1 - D1), math.pi / 2)
check('MMS2 1.1 异面直线 AA1 与 D1B1 所成角为 π/2', ok)

# 1.2 普陀 2026 T8：翻折后 PC 与平面 BDC 所成角的正弦 √3/4
Af = np.zeros(3); Cf = np.array([5, 0, 0.]); Df = np.array([2, 0, 0.]); Bf = np.array([1, math.sqrt(3), 0.])
M = (Bf + Df) / 2
u = (Bf - Df) / np.linalg.norm(Bf - Df)
Pf = M + math.sqrt(3) * np.array([0, 0, 1.])  # 平面 PBD ⊥ 平面 BDC
ok = close(np.linalg.norm(Pf - Bf), 2) and close(np.linalg.norm(Pf - Df), 2)
check('MMS2 1.2 sin = √3/4', ok and close(math.sin(line_plane_angle(Pf, Cf, Bf, Df, Cf)), math.sqrt(3) / 4))

# 2.1 虹口 2025 T9：AC·BD = -1
B = np.array([-1, 0, 0.]); C = np.array([1, 0, 0.]); D = np.array([1, 2, 0.])
A = np.array([0, math.sqrt(3) * math.cos(math.pi / 6), math.sqrt(3) * math.sin(math.pi / 6)])
ok = close(np.linalg.norm(A - B), 2) and close(np.linalg.norm(A - C), 2) and close(dihedral(A, B, C, D), math.pi / 6)
check('MMS2 2.1 AC·BD = -1', ok and close((C - A) @ (D - B), -1))

# 2.2 黄浦 2023 二模 T15：仅 D 存在
B = np.array([-1, 0, 0.]); D = np.array([1, 0, 0.]); C = np.array([1, 2, 0.]); E = np.zeros(3)
res = {'A': False, 'B': False, 'C': False, 'D': False}
for al in np.linspace(1e-4, math.pi - 1e-4, 100001):
    A = np.array([0, math.cos(al), math.sin(al)])
    F = (A + C) / 2
    res['A'] |= abs((C - A) @ (D - B)) < 1e-6
    res['B'] |= abs((F - E) @ (D - B)) < 1e-6
    res['C'] |= abs((F - E) @ (D - C)) < 1e-6
    res['D'] |= abs((B - A) @ (D - C)) < 1e-4
A = np.array([0, 0, 1.])
check('MMS2 2.2 只有 D 成立（α=π/2 时 AB⊥CD）', res == {'A': False, 'B': False, 'C': False, 'D': True}
      and close(dihedral(A, B, D, C), math.pi / 2) and close((B - A) @ (D - C), 0))

# 3.1 虹口 2026 T17(2)：A 到平面 EBD 的距离 √6/3（坐标与等体积两种计算）
C = np.zeros(3); B = np.array([2, 0, 0.]); D = np.array([0, 2, 0.]); A = np.array([2, 2, 0.]); E = np.array([0, 0, 1.])
d1 = dist_point_plane(A, E, B, D)
V = abs(np.cross(B - E, D - E) @ (A - E)) / 6
S = 0.5 * np.linalg.norm(np.cross(B - E, D - E))
check('MMS2 3.1 距离 = √6/3', close(d1, math.sqrt(6) / 3) and close(3 * V / S, math.sqrt(6) / 3))

# 3.2 崇明 2026 T18(2)：异面直线所成角 60°，体积 2/3
s2 = math.sqrt(2)
sols = []
for k in range(0, 300001):
    t = 3 * k / 300000
    Ct = np.array([0, s2, 3.]); Et = np.array([s2, 0, t])
    if abs(math.degrees(angle_lines([0, s2, 0], Et - Ct)) - 60) < 1e-3:
        sols.append(round(t, 3))
check('MMS2 3.2 [0,3] 内唯一解 t=1', set(sols) == {1.0})
A1 = np.array([0, 0, 3.]); B1 = np.array([s2, 0, 3.]); C1 = np.array([0, s2, 3.]); E = np.array([s2, 0, 1.])
vol = abs(np.cross(A1 - B1, C1 - B1) @ (E - B1)) / 6
check('MMS2 3.2 体积 = 2/3', close(vol, 2 / 3))

bad = [n for n, ok in results if not ok]
print(f'{len(results) - len(bad)}/{len(results)} PASS')
sys.exit(1 if bad else 0)
