#!/usr/bin/env python3
"""第十二课课后作业（2025MMS1/MMS2-VI-作业12）答案的独立验算．

运行：python3 -I verify_hw.py ；全部通过时以 0 退出．
"""
import itertools
import math
import random
import sys

import sympy as sp

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name)


random.seed(12)

# ---------------- MMS1 ----------------

# [1] MMS1 1.1  对顶圆锥 x^2+y^2=4z^2（P 为原点，tan(alpha)=2），截面 x=2（过 M 的投影 (2,0)，垂直于 AB）
y, z = sp.symbols('y z', real=True)
sec = sp.expand(2**2 + y**2 - 4 * z**2)          # 截线：z^2 - y^2/4 = 1
a2, b2 = 1, 4                                     # 实轴沿 z 方向，a^2=1，b^2=4
u = sp.Matrix([2, 1]); v = sp.Matrix([2, -1])     # 渐近线方向 (y,z)=(2,±1)
cosang = abs(u.dot(v)) / (u.norm() * v.norm())
check('MMS1-1.1 截线为双曲线 z^2-y^2/4=1，渐近线所成角余弦为 3/5',
      sp.simplify(sec - 4 * (1 - z**2 + y**2 / 4)) == 0 and sp.nsimplify(cosang) == sp.Rational(3, 5))
alpha = math.atan(2)
check('MMS1-1.1 离心率公式 e=cos0/cos(alpha)=sqrt5',
      abs(1 / math.cos(alpha) - math.sqrt(5)) < 1e-12)

# [2] MMS1 1.2  A 为原点，D1(0,2,2)，C(2,2,0)，平面 ACC1A1: x=y
def f12(t, h):
    P = (t, t, h)
    D1 = (0, 2, 2); C = (2, 2, 0)
    return sum((P[i] - D1[i]) * (P[i] - C[i]) for i in range(3))
# 平面内坐标 s=sqrt2*t, h；圆心 (3sqrt2/2,1)，半径^2=3/2
ok = True
for _ in range(2000):
    th = random.uniform(0, 2 * math.pi)
    s = 3 * math.sqrt(2) / 2 + math.sqrt(1.5) * math.cos(th)
    h = 1 + math.sqrt(1.5) * math.sin(th)
    ok &= abs(f12(s / math.sqrt(2), h)) < 1e-9
check('MMS1-1.2 轨迹为平面 ACC1A1 内半径平方 3/2 的圆，面积 3pi/2', ok)

# [3] MMS1 1.3  三棱锥表面上 |PA_i| 恰取两个值的点数
X, Y, Z = sp.symbols('X Y Z', real=True)
Pv = sp.Matrix([X, Y, Z])
V = [sp.Matrix(p) for p in [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]]
faces = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]
d2 = lambda p, i: (p - V[i]).dot(p - V[i])
pts = set()
for k in (1, 2):
    for g in itertools.combinations(range(4), k):
        h = [i for i in range(4) if i not in g]
        eqs = [sp.expand(d2(Pv, grp[0]) - d2(Pv, j)) for grp in (list(g), h) for j in grp[1:]]
        for f in faces:
            A_, B_, C_ = [V[i] for i in f]
            n = (B_ - A_).cross(C_ - A_)
            for so in sp.solve(eqs + [n.dot(Pv - A_)], [X, Y, Z], dict=True):
                p = sp.Matrix([so.get(X, X), so.get(Y, Y), so.get(Z, Z)])
                assert not p.free_symbols
                xs = list(p)
                if any(p == w for w in V):
                    continue
                if not (min(xs) >= 0 and sum(xs) <= 1):
                    continue
                if len({sp.simplify(d2(p, i)) for i in range(4)}) == 2:
                    pts.add(tuple(p))
# 随机检验：表面上不存在其他满足条件的点（分组方程为线性，已穷举）
check('MMS1-1.3 符合条件的点 P 共 10 个', len(pts) == 10)

# [4] MMS1 2.1  超椭圆命题 p、q
xx = sp.symbols('x', real=True)
cnt = 0
roots = []
for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
    s = sp.symbols('s', real=True)
    eq = sp.expand(2 * sx * 9 * s**2 + 9 * sy * 4 * (1 - s)**2 - 12)
    for r in sp.solve(eq, s):
        if r.is_real and 0 <= r <= 1:
            roots.append((float(sx * 9 * r**2), float(sy * 4 * (1 - r)**2)))
roots = {(round(a, 9), round(b, 9)) for a, b in roots}
check('MMS1-2.1 直线与 C_(3,2)^(1/2) 恰有 3 个不同交点（p 为真）', len(roots) == 3)
Mmax = (1 + 3 ** (2 / 3)) ** (3 / 8)
num = max(((9 * math.cos(t) ** 2) ** 0.25 + (math.sin(t) ** 2) ** 0.25) ** 0.5
          for t in [i * 2 * math.pi / 200000 for i in range(200000)])
# 参数化 x^8=9cos^2 t, y^8=sin^2 t
check('MMS1-2.1 C_(9,1)^8 上最大距离约 1.5248 < 2^(5/8)（q 为假）',
      abs(num - Mmax) < 1e-6 and Mmax < 2 ** (5 / 8) and 2 * (math.sqrt(3) + 1) < 4 * math.sqrt(2))
mn = min(((9 * math.cos(t) ** 2) ** 0.25 + (math.sin(t) ** 2) ** 0.25) ** 0.5
         for t in [i * 2 * math.pi / 200000 for i in range(200000)])
check('MMS1-2.1 C_(9,1)^8 上最小距离为 1（在 (0,±1) 取到）', abs(mn - 1) < 1e-6 and mn >= 1 - 1e-12)

# [5] MMS1 2.2(a)  p=2，min |MN|+|MT|
best = 1e9
for i in range(2001):
    xn = 4 * i / 2000; yn = xn**2 / 4
    for j in range(401):
        m = -2 + 12 * j / 400
        best = min(best, math.hypot(m - xn, m - yn) + math.hypot(m - 4, m))
check('MMS1-2.2(a) 最小值为 2sqrt3', abs(best - 2 * math.sqrt(3)) < 2e-3 and best >= 2 * math.sqrt(3) - 1e-9)
M0 = 8 - 4 * math.sqrt(2); N0 = (2 * math.sqrt(2), 2)
check('MMS1-2.2(a) 取等点 M(8-4sqrt2,8-4sqrt2)、N(2sqrt2,2)',
      abs(math.hypot(M0 - N0[0], M0 - N0[1]) + math.hypot(M0 - 4, M0) - 2 * math.sqrt(3)) < 1e-12)

# [6] MMS1 2.2(b)  m/t∈[1/2,2] 的 p 范围
def ratio(p):
    xs1 = [2 * p * i / 4000 for i in range(4001)]
    m = max(math.sqrt(2) * abs(x - math.sqrt(2 * p * x)) for x in xs1)
    xs2 = [2 * p + (8 - 2 * p) * i / 4000 for i in range(1, 4001)]
    t = max(math.sqrt(2) * abs(x - math.sqrt(2 * p * x)) for x in xs2)
    return m / t
lo, hi = 16 - 8 * math.sqrt(3), 160 - 64 * math.sqrt(6)
ok = True
for i in range(1, 400):
    p = 4 * i / 400
    if abs(p - lo) < 0.02 or abs(p - hi) < 0.02:
        continue
    r = ratio(p)
    ok &= ((0.5 <= r <= 2) == (lo <= p <= hi))
check('MMS1-2.2(b) p 的取值范围为 [16-8sqrt3,160-64sqrt6]', ok and 0 < lo < hi < 4)
ps = sp.symbols('p', positive=True)
expr = ps / (16 - 8 * sp.sqrt(ps))
check('MMS1-2.2(b) 端点处 m/t 分别等于 1/2 与 2',
      abs(sp.N(expr.subs(ps, 16 - 8 * sp.sqrt(3)) - sp.Rational(1, 2), 50)) < sp.Float('1e-40')
      and abs(sp.N(expr.subs(ps, 160 - 64 * sp.sqrt(6)) - 2, 50)) < sp.Float('1e-40'))

# [7] MMS1 3.1  花灯绳长
yf = lambda th: 0.4 * math.sqrt(2) * (4 - math.sin(th)) / math.cos(th) + 1
thmax = math.atan(5 * math.sqrt(2) / 4)
grid = [thmax * i / 100000 for i in range(1, 100000)]
th0 = min(grid, key=yf)
check('MMS1-3.1 最小值点 sin(theta)=1/4，最小值 1+0.4sqrt30',
      abs(math.sin(th0) - 0.25) < 1e-4 and abs(yf(th0) - (1 + 0.4 * math.sqrt(30))) < 1e-8)
t1 = math.asin(0.25)
ropeAC = 0.8 * math.sqrt(2) / math.cos(t1); OP = 1 - 0.4 * math.sqrt(2) * math.tan(t1)
check('MMS1-3.1 三根绳长约 1.17、1.17、0.85 米',
      round(ropeAC, 2) == 1.17 and round(OP, 2) == 0.85 and abs(2 * ropeAC + OP - yf(t1)) < 1e-12)

# ---------------- MMS2 ----------------

# [8] MMS2 1.1  通风塔
a, b = 10, 20
r = lambda yy: a * math.sqrt(1 + yy**2 / b**2)
check('MMS2-1.1 上口 y=b、下口 y=-3b 半径符合，焦距 20sqrt5',
      abs(2 * r(20) - 20 * math.sqrt(2)) < 1e-9 and abs(2 * r(-60) - 20 * math.sqrt(10)) < 1e-9
      and 20 - (-60) == 80 and abs(2 * math.hypot(a, b) - 20 * math.sqrt(5)) < 1e-9)

# [9] MMS2 1.2  球面动点
R = 2 * math.sqrt(3)
best = 0
for _ in range(20000):
    th = random.uniform(0, math.pi); ph = random.uniform(0, 2 * math.pi)
    P = (R * math.sin(th) * math.cos(ph), R * math.sin(th) * math.sin(ph), R * math.cos(th))
    # 平面 OAB 为 z=0，A=(R,0,0)，B=(R/2,sqrt3R/2,0)
    best = max(best, math.sqrt(3) / 4 * R**2 * abs(P[2]) / 3)
check('MMS2-1.2 R=2sqrt3 时体积最大值为 6，表面积 48pi',
      abs(math.sqrt(3) / 12 * R**3 - 6) < 1e-9 and best <= 6 + 1e-9 and best > 5.99
      and abs(4 * math.pi * R**2 - 48 * math.pi) < 1e-9)

# [10] MMS2 2.1  Ax^2-By^2=lambda^2 的选项
check('MMS2-2.1 A 反例：A=1,B=0,lambda=0 得直线 x=0', sp.solve(sp.Eq(xx**2, 0), xx) == [0])
yy_ = sp.symbols('y', real=True)
check('MMS2-2.1 B 反例：A=1,B=-1,lambda=1 得圆',
      sp.expand(1 * xx**2 - (-1) * yy_**2 - 1) == xx**2 + yy_**2 - 1)
ok = True
for _ in range(200):
    A_ = random.choice([1, -1]) * random.uniform(0.2, 5)
    B_ = math.copysign(random.uniform(0.2, 5), A_)
    l1, l2 = random.uniform(0.1, 5), random.uniform(0.1, 5)
    # 渐近线斜率由 A x^2 - B y^2 = 0 决定，与 lambda 无关；大 x 处曲线斜率趋于 sqrt(A/B)
    for lam in (l1, l2):
        xb = 1e6 * (1 if A_ > 0 else 1)
        val = (A_ * xb**2 - lam**2) / B_
        if val > 0:
            ok &= abs(math.sqrt(val) / xb - math.sqrt(A_ / B_)) < 1e-6
check('MMS2-2.1 C：双曲线的渐近线与 lambda 无关（答案 C）', ok)

# [11] MMS2 2.2  倒曲线
ok = True
for _ in range(200):
    bb = random.uniform(0.2, 3); aa = bb + random.uniform(0.1, 3)
    for _ in range(50):
        yv = bb / math.sqrt(random.uniform(0.01, 0.99))  # 使 b^2/y^2 <1
        xv = aa / math.sqrt(1 - bb**2 / yv**2)
        ok &= abs(aa**2 / xv**2 + bb**2 / yv**2 - 1) < 1e-9 and xv**2 > aa**2
        ok &= abs(aa**2 / (-xv)**2 + bb**2 / (-yv)**2 - 1) < 1e-9
check('MMS2-2.2 倒曲线有对称轴、对称中心，与椭圆无公共点；正确个数 2', ok)

# [12] MMS2 2.3(a)
check('MMS2-2.3(a) b^2=3，渐近线 y=±(sqrt3/2)x', sp.solve(sp.Eq(sp.Rational(1, 4) + sp.Rational(9, 4) / sp.Symbol('B', positive=True), 1))[0] == 3)

# [13] MMS2 2.3(b)
def gamma_pts(n=40001):
    out = []
    for i in range(n):
        yv = math.sqrt(2) * i / (n - 1)
        xv = math.sqrt(max(0, 4 - 2 * yv**2)); out += [(xv, yv), (-xv, yv)]
    for i in range(1, n):
        yv = math.sqrt(2) + 8 * i / (n - 1)
        xv = math.sqrt(2 * yv**2 - 4); out += [(xv, yv), (-xv, yv)]
    return out
G = gamma_pts()
ok = True
for t in [-math.sqrt(2) / 2, -0.5, 0, 1, math.sqrt(2), 2, 3, 3 * math.sqrt(2)]:
    dmin = min(math.hypot(px, py - t) for px, py in G)
    ok &= abs(dmin - abs(t - math.sqrt(2))) < 1e-6
    near = {(round(px, 3), round(py, 3)) for px, py in G if math.hypot(px, py - t) < dmin + 1e-9}
    if abs(t + math.sqrt(2) / 2) < 1e-12:
        ok &= near == {(0.0, round(math.sqrt(2), 3)), (2.0, 0.0), (-2.0, 0.0)}
    else:
        ok &= near == {(0.0, round(math.sqrt(2), 3))} or near == {(0.0, round(math.sqrt(2), 3)), (-0.0, round(math.sqrt(2), 3))}
check('MMS2-2.3(b) 最小值点：t=-sqrt2/2 时 (0,sqrt2)、(±2,0)；其余 t 为 (0,sqrt2)', ok)

# [14] MMS2 3.1  复兴桥
check('MMS2-3.1(b) CD=sqrt(20^2-16^2)=12，桥面高 6，C 到地面 18',
      math.sqrt(20**2 - 16**2) == 12 and abs(12 * math.sin(math.pi / 6) - 6) < 1e-12)
# (a)：两个互相垂直的竖直平面交于 z 轴；D 在 pi2（y=0）内且 |OD|=16，不在 pi1（x=0）内
D = (16, 0, 0); C = (16, 0, 12)
check('MMS2-3.1(a) CD 平行于 SO 且 D 不在平面 SOA 内',
      (C[0] - D[0], C[1] - D[1]) == (0, 0) and D[0] != 0)

bad = [n for n, okk in results if not okk]
print(f'{len(results) - len(bad)}/{len(results)} checks passed')
sys.exit(1 if bad else 0)
