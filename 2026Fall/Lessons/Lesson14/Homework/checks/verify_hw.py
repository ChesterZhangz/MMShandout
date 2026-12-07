#!/usr/bin/env python3
"""第十四课（解析几何中的设点法）课后作业：两班每题答案的独立验算．

运行：python3 -I verify_hw.py
每项断言通过时打印 PASS，全部通过时以 0 退出．
"""
import math
import random
import sys

import numpy as np
import sympy as sp

random.seed(20261109)
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


# ---------------------------------------------------------------- MMS1
# M1-1 2025杨浦二模·T11：椭圆规，|AB|=14，e=4/5，求|BC|．
d = sp.symbols("d", positive=True)
sol = sp.solve(sp.Eq(1 - d**2 / (14 + d) ** 2, sp.Rational(16, 25)), d)
check("M1-1a |BC| 的方程唯一正解为 21", sol == [21])
ok = True
for _ in range(200):
    th = random.uniform(0, 2 * math.pi)
    A = np.array([14 * math.cos(th), 0.0])
    B = np.array([0.0, 14 * math.sin(th)])
    C = B + (B - A) * 21 / 14  # B 在 A、C 之间，|BC|=21
    ok &= abs(C[0] ** 2 / 21**2 + C[1] ** 2 / 35**2 - 1) < 1e-12
check("M1-1b 铅笔 C 的轨迹为 x^2/21^2+y^2/35^2=1，离心率 4/5", ok and abs(math.sqrt(1 - (21 / 35) ** 2) - 0.8) < 1e-12)

# M1-2 2024松江一模·T16：sqrt(x)+sqrt(y)=1．
u = np.linspace(0, 1, 200001)
dist = np.sqrt(u**4 + (1 - u) ** 4)
check("M1-2a 到原点距离的最小值为 sqrt2/4（不是 sqrt2/2），结论①错误",
      abs(dist.min() - math.sqrt(2) / 4) < 1e-9 and abs(dist.min() - math.sqrt(2) / 2) > 0.1)
x = sp.symbols("x", nonnegative=True)
area = sp.integrate((1 - sp.sqrt(x)) ** 2, (x, 0, 1))
below = all((1 - math.sqrt(t)) ** 2 <= 1 - t + 1e-15 for t in np.linspace(0, 1, 1001))
check("M1-2b 曲线在 x+y=1 下方，所围面积 1/6<=1/2，结论②正确，选 C", area == sp.Rational(1, 6) and below)

# M1-3 2022嘉定二模·T11：焦点(±2,0)，上顶点A，AF2 另一交点 B，|BF1|=3|BF2|．
a2, b2 = 12, 8
A = sp.Matrix([0, sp.sqrt(b2)])
F1, F2 = sp.Matrix([-2, 0]), sp.Matrix([2, 0])
lam = sp.symbols("lam")
P = F2 + lam * (F2 - A)
roots = sp.solve(sp.Eq(P[0] ** 2 / a2 + P[1] ** 2 / b2, 1), lam)
lam_B = [r for r in roots if r != -1][0]
Bpt = F2 + lam_B * (F2 - A)
check("M1-3a a^2=12,b^2=8 时另一交点 B=(3,-sqrt2)，且 |BF1|=3|BF2|",
      sp.simplify((Bpt - F1).norm() - 3 * (Bpt - F2).norm()) == 0 and a2 - b2 == 4)
bb = sp.symbols("bb", positive=True)  # b^2
lam_gen = bb / (bb + 8)  # λ=b^2/(a^2+4)，a^2=b^2+4
check("M1-3b 由 λ=b^2/(a^2+4)=1/2 唯一解出 b^2=8", sp.solve(sp.Eq(lam_gen, sp.Rational(1, 2)), bb) == [8])

# M1-4 2021崇明二模·T12：P(-3,a) 向圆 (x-1)^2+y^2=1 作切线．
def tangent_points(av):
    # 切点在切点弦 -4(x-1)+a y=1 与圆上
    X, Y = sp.symbols("X Y", real=True)
    return sp.solve([-4 * (X - 1) + av * Y - 1, (X - 1) ** 2 + Y**2 - 1], [X, Y], dict=True)


def cond_value(av):
    pts = tangent_points(av)
    (x1, y1), (x2, y2) = [(p[sp.Symbol("X", real=True)], p[sp.Symbol("Y", real=True)]) for p in pts]
    return sp.simplify((x2 - x1) * (x2 + x1) + (y2 - y1) * (y2 + y1 - 2))


check("M1-4a a=4 时条件式等于 0", cond_value(4) == 0)
check("M1-4b a=0,1,-4,3 时条件式不为 0", all(cond_value(v) != 0 for v in [0, 1, -4, 3]))

# M1-5 2026杨浦一模·T20（3）：x^2/4+y^2/2=1，M 为 PN 中点，QM=2MB．
X0, Y0 = sp.symbols("X0 Y0", positive=True)
s = sp.solve([X0**2 / 4 + Y0**2 / 2 - 1, (X0 / 2) ** 2 / 4 + (5 * Y0 / 4) ** 2 / 2 - 1], [X0, Y0], dict=True)[0]
x0, y0 = s[X0], s[Y0]
Pp, Mp = sp.Matrix([x0, y0]), sp.Matrix([0, y0 / 2])
Qp = sp.Matrix([x0, -y0])
Bp = Mp + (Mp - Qp) / 2
t = sp.symbols("t")
Lp = Mp + t * (Mp - Pp)
ts = [r for r in sp.solve(sp.Eq(Lp[0] ** 2 / 4 + Lp[1] ** 2 / 2, 1), t) if sp.simplify(r + 1) != 0]
Ap = Mp + ts[0] * (Mp - Pp)
kAB = sp.simplify((Bp[1] - Ap[1]) / (Bp[0] - Ap[0]))
check("M1-5a x0^2=12/7, y0^2=8/7, λ=3/2", sp.simplify(x0**2 - sp.Rational(12, 7)) == 0
      and sp.simplify(y0**2 - sp.Rational(8, 7)) == 0 and sp.simplify(ts[0] - sp.Rational(3, 2)) == 0)
check("M1-5b 直线 AB 的斜率为 sqrt6/2，且 A、B 都在椭圆上",
      sp.simplify(kAB - sp.sqrt(6) / 2) == 0
      and sp.simplify(Ap[0] ** 2 / 4 + Ap[1] ** 2 / 2 - 1) == 0
      and sp.simplify(Bp[0] ** 2 / 4 + Bp[1] ** 2 / 2 - 1) == 0)

# M1-6 2026虹口一模·T20（3）：x^2/2+y^2=1，过 P(p,0) 的两条垂直弦的中点连线过 (2p/3,0)．
def chord_mid_numeric(p, k):
    # 直线 y=k(x-p) 与椭圆的两交点之中点（数值求解，独立于点差法）
    a_, b_, c_ = 0.5 + k * k, -2 * k * k * p, k * k * p * p - 1
    r = np.roots([a_, b_, c_])
    xs = r.real
    ys = k * (xs - p)
    return np.array([xs.mean(), ys.mean()]), np.array([xs[0], ys[0]])


ok = True
for _ in range(300):
    k = random.choice([-1, 1]) * random.uniform(0.2, 5)
    M, Q = chord_mid_numeric(-0.5, k)
    N, _ = chord_mid_numeric(-0.5, -1 / k)
    T = np.array([-1 / 3, 0])
    cross = (M - T)[0] * (N - T)[1] - (M - T)[1] * (N - T)[0]
    Pv = np.array([-0.5, 0])
    ok &= abs(cross) < 1e-10 and abs(np.dot(M - Pv, N - Pv)) < 1e-10
    ok &= min(np.linalg.norm(M - N), np.linalg.norm(M - Pv), np.linalg.norm(N - Pv), np.linalg.norm(Q - M)) > 1e-6
check("M1-6a p=-1/2 时 PM⊥PN 且 MN 恒过 (-1/3,0)", ok)
bad = False
for p in [-1.2, -0.3, 0.4, 1.0]:
    M, _ = chord_mid_numeric(p, 2.0)
    N, _ = chord_mid_numeric(p, -0.5)
    T = np.array([-1 / 3, 0])
    cross = (M - T)[0] * (N - T)[1] - (M - T)[1] * (N - T)[0]
    bad |= abs(cross) < 1e-8
kk, pp = sp.symbols("k p", real=True)
xM, yM = 2 * kk**2 * pp / (1 + 2 * kk**2), -kk * pp / (1 + 2 * kk**2)
xN, yN = 2 * pp / (kk**2 + 2), kk * pp / (kk**2 + 2)
fixed = sp.simplify(yM * (xN - 2 * pp / 3) - yN * (xM - 2 * pp / 3))
check("M1-6b 其余 p 不满足；符号验算 MN 过 (2p/3,0)", (not bad) and fixed == 0)

# ---------------------------------------------------------------- MMS2
# M2-1 2024奉贤一模·T11：圆 (x-1)^2+y^2=1 上的点到 y=2 与 x=-1 的距离和最小值．
th = np.linspace(0, 2 * math.pi, 400001)
px, py = 1 + np.cos(th), np.sin(th)
ssum = np.abs(py - 2) + np.abs(px + 1)
check("M2-1 最小值为 4-sqrt2", abs(ssum.min() - (4 - math.sqrt(2))) < 1e-9)

# M2-2 2022普陀一模·T15（改填空）：x^2/4-y^2=1 右支，F2M·F2F1>0，|MF1|+|MF2| 的范围．
c = math.sqrt(5)
vals = []
for xm in np.linspace(2, 2.3, 30001):
    for sgn in (1, -1):
        ym = sgn * math.sqrt(max(xm * xm / 4 - 1, 0))
        if (xm - c) * (-2 * c) > 0:
            vals.append(math.hypot(xm + c, ym) + math.hypot(xm - c, ym))
vals = np.array(vals)
check("M2-2 取值范围为 [2sqrt5,5)：最小值 2sqrt5 可取，上确界 5 不可取",
      abs(vals.min() - 2 * math.sqrt(5)) < 1e-12 and vals.max() < 5 and 5 - vals.max() < 1e-3
      and 2 * math.sqrt(5) <= 2 * math.sqrt(6) < 5)

# M2-3 2026宝山一模·T20（1）（2）．
aa = sp.symbols("aa", positive=True)
a_sq = sp.solve(sp.Eq(4 / aa - 1 / aa, 1), aa)
check("M2-3a 双曲线为 x^2/3-y^2/3=1（a=b，过 (2,-1)）", a_sq == [3])
best = math.inf
for xs_ in np.concatenate([np.linspace(math.sqrt(3), 12, 400001), -np.linspace(math.sqrt(3), 12, 4001)]):
    ys2 = xs_ * xs_ - 3
    st2 = (xs_ - 4) ** 2 + ys2 - 1
    best = min(best, st2)
check("M2-3b |ST| 的最小值为 2（S=(2,±1)），且 S 恒在圆 E 外", abs(math.sqrt(best) - 2) < 1e-6
      and all((xx - 4) ** 2 + xx * xx - 3 > 1 for xx in np.linspace(math.sqrt(3), 50, 1000)))

# M2-4 2026虹口一模·T10：x^2=-2y，切点 E(-t,-t^2/2)，梯形面积最小时 |EF|．
pq = sp.symbols("pq", positive=True)
check("M2-4a 由 E(-3,-4.5) 在 x^2=-2py 上得 p=1", sp.solve(sp.Eq(9, 2 * pq * sp.Rational(9, 2)), pq) == [1])
best_t, best_S = None, math.inf
for tv in np.linspace(5 - math.sqrt(5), 5, 200001):
    Ax = -tv / 2
    Bx = (-10 - tv * tv / 2) / tv
    if not (-5 <= Bx and -5 <= Ax and tv * tv / 2 <= 10):
        continue
    S = (2 * abs(Ax) + 2 * abs(Bx)) / 2 * 10
    if S < best_S:
        best_S, best_t = S, tv
check("M2-4b 最小面积 20sqrt10，此时 |EF|=2sqrt10≈6.32",
      abs(best_S - 20 * math.sqrt(10)) < 1e-6 and round(2 * best_t, 2) == 6.32)

# M2-5 2022青浦一模·T16：切点弦到原点的距离恒为 1/2，所求面积 π/4．
ok = True
for _ in range(500):
    al = random.uniform(0, 2 * math.pi)
    P0 = np.array([2 * math.cos(al), 2 * math.sin(al)])
    # 独立求切点：切点 T 满足 |T|=1 且 OT⊥PT
    beta = math.acos(1 / 2)
    T1 = np.array([math.cos(al + beta), math.sin(al + beta)])
    T2 = np.array([math.cos(al - beta), math.sin(al - beta)])
    ok &= abs(np.dot(T1, P0 - T1)) < 1e-12 and abs(np.dot(T2, P0 - T2)) < 1e-12
    n = T2 - T1
    distO = abs(T1[0] * n[1] - T1[1] * n[0]) / np.linalg.norm(n)
    ok &= abs(distO - 0.5) < 1e-12
# 半径介于 1/2 与 1 之间的点都在某条切点弦上
for _ in range(200):
    r = random.uniform(0.5, 0.999)
    g = random.uniform(0, 2 * math.pi)
    Xp = np.array([r * math.cos(g), r * math.sin(g)])
    # 取单位法向 n 使 n·X=1/2，切点弦 n·x=1/2 对应 P=2n
    phi = math.acos(0.5 / r)
    nv = np.array([math.cos(g + phi), math.sin(g + phi)])
    ok &= abs(np.dot(nv, Xp) - 0.5) < 1e-12
check("M2-5 不与切点弦相交的区域为半径 1/2 的圆内部，面积 π/4，选 B", ok)

# M2-6 2026嘉定一模·T20（3）：y=x^2，A(1,2)，两切线交点 D 在 y=2x-2 上，且取遍该直线．
ok = True
for _ in range(300):
    k = random.uniform(-20, 20)
    r = np.roots([1, -k, k - 2])  # x^2 = k(x-1)+2
    x1, x2 = r.real
    Dx = (x1 + x2) / 2
    Dy = x1 * x2
    # 独立求两切线交点：y=2x1 x - x1^2 与 y=2x2 x - x2^2
    Mat = np.array([[2 * x1, -1], [2 * x2, -1]])
    rhs = np.array([x1 * x1, x2 * x2])
    Dv = np.linalg.solve(Mat, rhs)
    ok &= abs(Dv[0] - Dx) < 1e-8 and abs(Dv[1] - Dy) < 1e-7 and abs(Dv[1] - (2 * Dv[0] - 2)) < 1e-7
for uu in np.linspace(-30, 30, 121):
    ok &= 4 * uu * uu - 4 * (2 * uu - 2) > 0
check("M2-6 D 的轨迹为整条直线 y=2x-2", ok)

failed = [n for n, c_ in results if not c_]
print(f"\n{len(results) - len(failed)}/{len(results)} 项通过")
sys.exit(1 if failed else 0)
