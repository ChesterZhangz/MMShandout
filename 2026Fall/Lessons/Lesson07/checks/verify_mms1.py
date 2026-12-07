#!/usr/bin/env python3
"""第七课 MMS1：例题答案的独立验算。

每一项均由题设出发重新计算（数值扫描、随机取样或符号求解），
不复用讲义中的推导结论；端点、取等与存在性单独检验。
运行：python3 Lessons/Lesson07/checks/verify_mms1.py
"""
import math
import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + detail if detail else ''))


def tri_angles(a, b, c):
    """三边求三个内角（余弦定理）。"""
    A = math.acos((b * b + c * c - a * a) / (2 * b * c))
    B = math.acos((a * a + c * c - b * b) / (2 * a * c))
    return A, B, math.pi - A - B


# ---------------------------------------------------------------- E01
# AC=2，2/tanA+1/tanB=1，面积为 2，求 AB。
# 以 A、c=AB 为未知量：面积条件给出 c=2/sinA；扫描 A，求条件的全部根。
def e01_residual(A):
    b = 2.0
    c = 2.0 / math.sin(A)
    a = math.sqrt(b * b + c * c - 2 * b * c * math.cos(A))
    _, B, _ = tri_angles(a, b, c)
    return 2 / math.tan(A) + 1 / math.tan(B) - 1, c


roots = []
grid = np.linspace(1e-3, math.pi - 1e-3, 200001)
vals = []
for A in grid:
    if abs(A - math.pi / 2) < 1e-6:
        vals.append(float('nan'))
        continue
    vals.append(e01_residual(A)[0])
for i in range(len(grid) - 1):
    f0, f1 = vals[i], vals[i + 1]
    if np.isfinite(f0) and np.isfinite(f1) and f0 * f1 < 0 and abs(f0 - f1) < 1:
        lo, hi = grid[i], grid[i + 1]
        for _ in range(80):
            mid = (lo + hi) / 2
            if e01_residual(lo)[0] * e01_residual(mid)[0] <= 0:
                hi = mid
            else:
                lo = mid
        roots.append(lo)
cs = [e01_residual(r)[1] for r in roots]
check('E01 唯一解 AB=2sqrt2', len(roots) == 1 and abs(cs[0] - 2 * math.sqrt(2)) < 1e-8
      and abs(roots[0] - 3 * math.pi / 4) < 1e-8, f'roots(A)={roots}, AB={cs}')

# ---------------------------------------------------------------- E02
# 中线 AE=2（E 为 BC 中点），BD=3（D 为 AC 中点），求面积范围。
# A=(0,0)，B=(c,0)，C=(x,y)：两条中线条件消去 x 后扫描 c。
areas = []
for c in np.linspace(1e-3, 10, 400001):
    x = c / 2 - 10 / (3 * c)          # 两个中线方程相减所得
    y2 = 16 - (c + x) ** 2
    if y2 <= 0:
        continue
    y = math.sqrt(y2)
    # 回代检验两条中线长
    AE = math.hypot((c + x) / 2, y / 2)
    BD = math.hypot(x / 2 - c, y / 2)
    assert abs(AE - 2) < 1e-9 and abs(BD - 3) < 1e-9
    areas.append(c * y / 2)
areas = np.array(areas)
# 参数区间的端点：|3c/2-10/(3c)|=4 的正根，端点处 y=0，面积趋于 0
ends = sorted(r for r in np.roots([9, -24, -20]).tolist() + np.roots([9, 24, -20]).tolist() if r > 0)
near = []
for e, sgn in [(ends[0], 1), (ends[1], -1)]:
    c = e + sgn * 1e-9
    x = c / 2 - 10 / (3 * c)
    near.append(c * math.sqrt(max(0.0, 16 - (c + x) ** 2)) / 2)
check('E02 面积范围 (0,4]', abs(areas.max() - 4) < 1e-6 and areas.min() > 0 and max(near) < 1e-3,
      f'max={areas.max():.8f}, 端点附近面积={near}')

# ---------------------------------------------------------------- E03
# AB=8，AC=2，P 在 CB 上；A 绕 C、B 绕 P 旋转后重合于 D，求 △CDP 面积的最大值。
# 三边 CD=2、CP=x、PD=6-x，用海伦公式独立计算面积（不经过余弦定理）。
def heron(p_, q_, r_):
    s_ = (p_ + q_ + r_) / 2
    v = s_ * (s_ - p_) * (s_ - q_) * (s_ - r_)
    return math.sqrt(v) if v > 0 else None
best, best_x, exist = 0, None, []
for x in np.linspace(0, 6, 600001):
    S = heron(2.0, x, 6 - x)
    if S is not None:
        exist.append(x)
        if S > best:
            best, best_x = S, x
check('E03 三角形存在当且仅当 CP∈(2,4)', abs(min(exist) - 2) < 1e-4 and abs(max(exist) - 4) < 1e-4,
      f'CP∈({min(exist):.5f},{max(exist):.5f})')
check('E03 面积最大值 2sqrt2，在 CP=3 取得', abs(best - 2 * math.sqrt(2)) < 1e-9 and abs(best_x - 3) < 1e-4,
      f'max={best:.10f} at CP={best_x:.5f}')
# 坐标回代：CP=3 时 D 与 A、B 的旋转距离一致
D = np.array([2 + 2 * (4 + 9 - 9) / (2 * 2 * 3), 0.0]); D[1] = math.sqrt(4 - (D[0] - 2) ** 2)
check('E03 取等时 |CD|=|CA|=2，|PD|=|PB|=3', abs(np.linalg.norm(D - [2, 0]) - 2) < 1e-12
      and abs(np.linalg.norm(D - [5, 0]) - 3) < 1e-12)

# ---------------------------------------------------------------- E04
# 锐角三角形，a=2b cosB，求 (a+c)/b 的范围。以 2R=1：扫描 B，对 A 求 sinA-2sinBcosB 的全部根，
# 保留三个内角都小于 π/2 的三角形，计算 (sinA+sinC)/sinB。
samples = []          # (值, 最大内角, B)
for B in np.linspace(1e-4, math.pi / 2 - 1e-4, 6001):
    g = lambda A: math.sin(A) - 2 * math.sin(B) * math.cos(B)
    As = np.linspace(1e-7, math.pi - B - 1e-7, 3001)
    gv = [g(t) for t in As]
    for i in range(len(As) - 1):
        if gv[i] == 0 or gv[i] * gv[i + 1] < 0:
            lo, hi = As[i], As[i + 1]
            for _ in range(70):
                mid = (lo + hi) / 2
                if g(lo) * g(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            Aroot = lo
            C = math.pi - Aroot - B
            if max(Aroot, B, C) < math.pi / 2 - 1e-12 and min(Aroot, B, C) > 0:
                # 回代原条件 a=2b cosB
                assert abs(math.sin(Aroot) - 2 * math.sin(B) * math.cos(B)) < 1e-12
                samples.append(((math.sin(Aroot) + math.sin(C)) / math.sin(B), max(Aroot, B, C), B))
vals = np.array([v for v, _, _ in samples])
hole = 1 + math.sqrt(2)
top = 2 + math.sqrt(3)
check('E04 取值落在 (1,2+sqrt3) 内且两端不可取、可任意接近',
      vals.min() > 1 and vals.max() < top and vals.min() < 1.001 and vals.max() > top - 1e-3,
      f'min={vals.min():.6f}, max={vals.max():.6f}')
near = [(v, m, B) for v, m, B in samples if abs(v - hole) < 2e-3]
check('E04 值 1+sqrt2 只在直角边界处被逼近（锐角三角形取不到）',
      len(near) > 0 and all(abs(m - math.pi / 2) < 2e-2 and abs(B - math.pi / 4) < 2e-2 for _, m, B in near),
      f'{len(near)} 个样本距 1+sqrt2 不足 2e-3，最大内角最小为 {min(m for _, m, _ in near):.5f}')
srt = np.sort(vals)
gaps = np.diff(srt)
check('E04 除 1+sqrt2 外取值连续覆盖', np.max(gaps) < 5e-3, f'最大间隙 {np.max(gaps):.2e}')
lower = vals[vals < hole]; upper = vals[vals > hole]
check('E04 两段 (1,1+sqrt2)、(1+sqrt2,2+sqrt3) 均有取值且分别逼近 1+sqrt2',
      lower.max() > hole - 2e-3 and upper.min() < hole + 2e-3)

# ---------------------------------------------------------------- E05
# 边长 1 的正三角形，沿 DE 折叠后 A 落在 BC 上，求 AD 的最小值。
Ax, Ay = 0.5, math.sqrt(3) / 2
best = 10
best_t = None
for t in np.linspace(0, 1, 1000001):     # A' = (t,0)
    # D=(u/2, u*sqrt3/2) 在 AB 上，满足 DA=DA'
    uu = (1 - t * t) / (2 - t)
    # E=(1-v/2, v*sqrt3/2) 在 AC 上，满足 EA=EA'
    vv = t * (2 - t) / (1 + t)
    if not (0 <= uu <= 1 and 0 <= vv <= 1):
        continue
    D = np.array([uu / 2, uu * math.sqrt(3) / 2])
    Ap = np.array([t, 0.0])
    assert abs(np.linalg.norm(D - np.array([Ax, Ay])) - np.linalg.norm(D - Ap)) < 1e-9
    AD = 1 - uu
    if AD < best:
        best, best_t = AD, t
check('E05 AD 最小值 2sqrt3-3', abs(best - (2 * math.sqrt(3) - 3)) < 1e-9,
      f'min={best:.10f} at A\'=({best_t:.6f},0)')
# 取等位置：DA' 垂直 BC，AE=(3-sqrt3)/2
t = best_t
vv = t * (2 - t) / (1 + t)
check('E05 取等时 BA\'=2-sqrt3，AE=(3-sqrt3)/2，E 在 AC 内',
      abs(t - (2 - math.sqrt(3))) < 1e-5 and abs((1 - vv) - (3 - math.sqrt(3)) / 2) < 1e-5 and 0 < vv < 1)

# ---------------------------------------------------------------- E06
# |b|=2，|a+b|=1，c=λa+μb，λ+2μ=1；对每个 a 求 |c| 的最小值 m，再求 m 的最大值。
bvec = np.array([2.0, 0.0])
lams = np.linspace(-30, 30, 120001)
mbest = 0
for phi in np.linspace(0, 2 * math.pi, 3601):
    p = np.array([math.cos(phi), math.sin(phi)])      # p=a+b，|p|=1
    a = p - bvec
    cvec = np.outer(lams, a) + np.outer((1 - lams) / 2, bvec)
    m = np.min(np.linalg.norm(cvec, axis=1))
    mbest = max(mbest, m)
check('E06 m 的最大值 1/3（选 B）', abs(mbest - 1 / 3) < 1e-4, f'max m={mbest:.6f}')

# ---------------------------------------------------------------- E07
# AB=5，AC=6，cosA=1/5，O 为外心，OP=xOB+yOC（x,y∈[0,1]），求覆盖面积。
A = np.array([0.0, 0.0]); B = np.array([5.0, 0.0])
C = 6 * np.array([1 / 5, math.sqrt(24) / 5])
M = np.array([[2 * (B - A)[0], 2 * (B - A)[1]], [2 * (C - A)[0], 2 * (C - A)[1]]])
rhs = np.array([B @ B - A @ A, C @ C - A @ A])
O = np.linalg.solve(M, rhs)
ob, oc = B - O, C - O
area = abs(ob[0] * oc[1] - ob[1] * oc[0])
# 蒙特卡罗：在平行四边形的外接矩形中取点，按 x、y 是否属于 [0,1] 计数
rng = np.random.default_rng(7)
V = np.array([O, B, B + C - O, C])
lo_, hi_ = V.min(axis=0), V.max(axis=0)
pts = rng.uniform(lo_, hi_, size=(2000000, 2))
Minv = np.linalg.inv(np.column_stack([ob, oc]))
xy = (Minv @ (pts - O).T).T
inside = np.all((xy >= 0) & (xy <= 1), axis=1)
mc = inside.mean() * np.prod(hi_ - lo_)
check('E07 面积 49sqrt6/24', abs(area - 49 * math.sqrt(6) / 24) < 1e-12 and abs(mc - area) < 0.02,
      f'area={area:.10f}, MC={mc:.4f}')

# ---------------------------------------------------------------- E08
# |a|=|b|=sqrt10，|c|=2，(c-a)·(c-b)=0，求 |a-b| 的最小值。
r = math.sqrt(10)
gam = np.linspace(0, 2 * math.pi, 20001)
cpts = 2 * np.column_stack([np.cos(gam), np.sin(gam)])
feasible = []
for delta in np.linspace(1e-4, math.pi, 20001):    # a、b 的夹角，由旋转对称取 a 在 x 轴上
    a = np.array([r, 0.0]); b = r * np.array([math.cos(delta), math.sin(delta)])
    f = np.einsum('ij,ij->i', cpts - a, cpts - b)
    if f.min() <= 0 <= f.max():
        feasible.append(2 * r * math.sin(delta / 2))
check('E08 |a-b| 的最小值 2', abs(min(feasible) - 2) < 1e-3, f'min={min(feasible):.6f}')
a = np.array([3.0, 1.0]); b = np.array([3.0, -1.0]); c = np.array([2.0, 0.0])
check('E08 取等实例', abs(a @ a - 10) < 1e-12 and abs(b @ b - 10) < 1e-12 and abs(c @ c - 4) < 1e-12
      and abs((c - a) @ (c - b)) < 1e-12 and abs(np.linalg.norm(a - b) - 2) < 1e-12)

# ---------------------------------------------------------------- E09
# 单位圆上互异三点，AB·AC/|AB| 的范围。
rng = np.random.default_rng(1)
th = rng.uniform(0, 2 * math.pi, size=(2000000, 3))
P = np.stack([np.cos(th), np.sin(th)], axis=2)
AB = P[:, 1] - P[:, 0]; AC = P[:, 2] - P[:, 0]
val = np.einsum('ij,ij->i', AB, AC) / np.linalg.norm(AB, axis=1)
check('E09 样本落在 (-1,2) 内且接近两端', val.min() > -1 and val.max() < 2 and val.min() < -0.99 and val.max() > 1.99,
      f'min={val.min():.5f}, max={val.max():.5f}')
ok = True
for v in np.linspace(-0.999, 1.999, 301):
    t = (max(0, v - 1) + min(1, v + 1)) / 2
    s = v - t
    A = np.array([-t, math.sqrt(1 - t * t)]); B = np.array([t, math.sqrt(1 - t * t)])
    C = np.array([s, -math.sqrt(1 - s * s)])
    val1 = (B - A) @ (C - A) / np.linalg.norm(B - A)
    ok &= abs(val1 - v) < 1e-12 and np.linalg.norm(C - A) > 1e-9 and np.linalg.norm(C - B) > 1e-9
check('E09 区间内每个值均可由构造取到', ok)

# ---------------------------------------------------------------- E10
# |OA|+|OB|=8，OA 逆时针转 90° 得 OC，OB+OC=(-3,3)，e=(1,0)，求 (OA+OB)·e 的最大值。
best = -1e9
for tt in np.linspace(0, 2 * math.pi, 200001):
    d = np.array([math.cos(tt), math.sin(tt)])
    # OA = rho*d；OB=(-3,3)-rot(OA)；g(rho)=|OA|+|OB|-8 单调不减，二分求根
    def g(rho):
        OA = rho * d
        OC = np.array([-OA[1], OA[0]])
        OB = np.array([-3.0, 3.0]) - OC
        return rho + np.linalg.norm(OB) - 8, OA, OB
    lo, hi = 0.0, 20.0
    if g(lo)[0] > 0:
        continue
    for _ in range(60):
        mid = (lo + hi) / 2
        if g(mid)[0] < 0:
            lo = mid
        else:
            hi = mid
    _, OA, OB = g(lo)
    best = max(best, OA[0] + OB[0])
check('E10 最大值 4sqrt2', abs(best - 4 * math.sqrt(2)) < 1e-6, f'max={best:.9f}')

# ---------------------------------------------------------------- E11
# |a|=1，|b|=m∈(1,2)，任意单位向量 c 有 |a·c|+|b·c|<=sqrt6，求 a·b 的最大值。
cs = np.linspace(0, math.pi, 4001)
cdir = np.column_stack([np.cos(cs), np.sin(cs)])
def e11_max(m):
    best = -1e9
    for phi in np.linspace(0, math.pi, 20001):
        a = np.array([1.0, 0.0]); b = m * np.array([math.cos(phi), math.sin(phi)])
        lhs = np.abs(cdir @ a) + np.abs(cdir @ b)
        if lhs.max() <= math.sqrt(6) + 1e-9:
            best = max(best, a @ b)
    return best
ok = True
for m in [1.05, 1.3, math.sqrt(6) - 1, 1.6, 1.8, 1.95]:
    formula = m if m <= math.sqrt(6) - 1 + 1e-12 else (5 - m * m) / 2
    got = e11_max(m)
    ok &= abs(got - formula) < 2e-3
    print(f'     m={m:.4f}: 数值最大值={got:.5f}，分段式={formula:.5f}')
check('E11 最大值分段式', ok)

# ---------------------------------------------------------------- E12
# |OP|=5，z1^2-z1z2 sinθ+z2^2=0，哪个量对任意 θ 为定值。
vals = {'OQ': [], 'PQ': [], 'perimeter': [], 'area': []}
for th in np.linspace(-3, 3, 61):
    for ang in [0.3, 1.7]:
        z1 = 5 * complex(math.cos(ang), math.sin(ang))
        for w in np.roots([1, -math.sin(th), 1]):    # w=z1/z2
            z2 = z1 / w
            OQ = abs(z2); PQ = abs(z1 - z2)
            area = abs((z1.conjugate() * z2).imag) / 2
            vals['OQ'].append(OQ); vals['PQ'].append(PQ)
            vals['perimeter'].append(5 + OQ + PQ); vals['area'].append(area)
spread = {k: max(v) - min(v) for k, v in vals.items()}
check('E12 仅 |OQ| 为定值（选 A）', spread['OQ'] < 1e-9 and all(spread[k] > 0.5 for k in ['PQ', 'perimeter', 'area']),
      str({k: round(v, 4) for k, v in spread.items()}))

# ---------------------------------------------------------------- E13
# |z-4i|<=2，向量 OZ 扫过的面积。点 P 被扫过 ⇔ 存在 u>=1 使 |uP-(0,4)|<=2（或 P=O）。
h = 0.004
xs = np.arange(-3, 3, h) + h / 2
ys = np.arange(-0.5, 6.5, h) + h / 2
X, Y = np.meshgrid(xs, ys)
r2 = X * X + Y * Y
u = np.maximum(1.0, 4 * Y / r2)                  # 二次函数 |uP-(0,4)|^2 的最小点截断到 u>=1
dist2 = (u * X) ** 2 + (u * Y - 4) ** 2
area = np.count_nonzero(dist2 <= 4) * h * h
exact = 4 * math.sqrt(3) + 8 * math.pi / 3
check('E13 面积 4sqrt3+8pi/3', abs(area - exact) < 0.02, f'grid={area:.4f}, exact={exact:.4f}')

# ---------------------------------------------------------------- E14
# A={w+1/w : |w|>1}，B 为 |z-1+i|=a 的圆，B⊆A 时 a 的范围。
rng = np.random.default_rng(3)
ok = True
zs = list(rng.normal(scale=3, size=3000) + 1j * rng.normal(scale=3, size=3000))
zs += list(rng.uniform(-2, 2, size=500) + 0j) + [complex(-2.5, 0), complex(2.3, 0), complex(0, 1e-3)]
for z in zs:
    roots_w = np.roots([1, -z, 1])           # w^2 - z w + 1 = 0
    inA = any(abs(w) > 1 + 1e-12 for w in roots_w)
    on_segment = abs(z.imag) < 1e-14 and -2 <= z.real <= 2
    ok &= (inA == (not on_segment))
check('E14 A 为复平面去掉实轴上的线段 [-2,2]', ok)
def circle_subset(a):
    # 圆上取点，逐点判断是否属于 A
    ts = np.linspace(0, 2 * math.pi, 20001)
    for t in ts:
        z = complex(1 + a * math.cos(t), -1 + a * math.sin(t))
        if abs(z.imag) < 1e-3 * a and -2 <= z.real <= 2:
            return False
    # 与实轴交点（若存在）单独判断
    if a >= 1:
        for x in [1 + math.sqrt(a * a - 1), 1 - math.sqrt(a * a - 1)]:
            if -2 <= x <= 2:
                return False
    return True
good = [a for a in np.linspace(0.01, 6, 1197) if circle_subset(a)]
good = np.array(good)
low = good[good < 2]; high = good[good > 2]
check('E14 a∈(0,1)∪(sqrt10,+∞)', low.max() < 1 and low.max() > 0.99 and high.min() > math.sqrt(10)
      and high.min() < math.sqrt(10) + 0.01, f'max(low)={low.max():.4f}, min(high)={high.min():.4f}')


# ---------------------------------------------------------------- 第二种解法中的关键结论
# E04 解法二：(c-b)(a^2-b^2-bc)=0；b=1，a^2=1+c 时锐角三角形当且仅当 1<c<2，值域 (1+sqrt2,2+sqrt3)。
ok = True
for c in np.linspace(0.2, 2.8, 2601):
    a = math.sqrt(1 + c)
    if not (abs(a - 1) < c < a + 1):
        continue
    A, B, C = tri_angles(a, 1.0, c)
    acute = max(A, B, C) < math.pi / 2 - 1e-12
    ok &= (acute == (1 + 1e-9 < c < 2 - 1e-9)) or abs(c - 1) < 2e-3 or abs(c - 2) < 2e-3
    ok &= abs(a - 2 * math.cos(B)) < 1e-9
check('E04 解法二 a^2=b^2+bc 时锐角条件为 1<c<2', ok)
# E05 解法二：x=(t^2-t+1)/(2-t) 在 [0,1] 上的最小值 2sqrt3-3，在 t=2-sqrt3 取得。
ts = np.linspace(0, 1, 200001)
xs = (ts ** 2 - ts + 1) / (2 - ts)
check('E05 解法二 最小值 2sqrt3-3 于 t=2-sqrt3', abs(xs.min() - (2 * math.sqrt(3) - 3)) < 1e-9
      and abs(ts[xs.argmin()] - (2 - math.sqrt(3))) < 1e-4)
# E06 解法二：m^2=(1-u^2)/(10-6u)，u∈[-1,1] 上最大值 1/9，于 u=1/3。
us = np.linspace(-1, 1, 200001)
m2 = (1 - us ** 2) / (10 - 6 * us)
check('E06 解法二 m 的最大值 1/3 于 cosφ=1/3', abs(m2.max() - 1 / 9) < 1e-10 and abs(us[m2.argmax()] - 1 / 3) < 1e-4)
# E07 解法二：外心到 BC 的距离为 R cosA，面积 BC·R cosA。
R = 35 / (4 * math.sqrt(6))
check('E07 解法二 面积 7R cosA=49sqrt6/24', abs(7 * R / 5 - 49 * math.sqrt(6) / 24) < 1e-12)
# E08 解法二：c·(a+b)=4+s，|c·(a+b)|≤2|a+b| 给出 s^2≤64；随机样本均满足 s≤8。
rng = np.random.default_rng(7)
ok = True
for _ in range(20000):
    al, be = rng.uniform(0, 2 * math.pi, 2)
    a = math.sqrt(10) * np.array([math.cos(al), math.sin(al)])
    b = math.sqrt(10) * np.array([math.cos(be), math.sin(be)])
    # 满足条件的 c 在以 AB 为直径的圆与 |c|=2 的交点上
    M = (a + b) / 2; r = np.linalg.norm(a - b) / 2; d = np.linalg.norm(M)
    if d < 1e-9 or not (abs(r - 2) <= d <= r + 2):
        continue
    ok &= a @ b <= 8 + 1e-9
check('E08 解法二 有解时 a·b≤8', ok)
# E12 解法二：|w|=1 时 |w-1|^2=2-sinθ。
ok = all(abs(abs((math.sin(t) + 1j * math.sqrt(4 - math.sin(t) ** 2)) / 2 - 1) ** 2 - (2 - math.sin(t))) < 1e-12
         for t in np.linspace(-3, 3, 61))
check('E12 解法二 |w-1|^2=2-sinθ', ok)
# E14 解法二：w^2-zw+1=0 两根的模均为 1 当且仅当 z∈[-2,2]。
ok = True
for z in [complex(x, y) for x in np.linspace(-3, 3, 61) for y in np.linspace(-1, 1, 21)]:
    d = np.sqrt(z * z - 4 + 0j)
    both = abs(abs((z + d) / 2) - 1) < 1e-9 and abs(abs((z - d) / 2) - 1) < 1e-9
    ok &= both == (abs(z.imag) < 1e-12 and -2 <= z.real <= 2)
check('E14 解法二 两根模均为 1 当且仅当 z∈[-2,2]', ok)

print()
n_fail = sum(1 for _, ok in RESULTS if not ok)
print(f'{len(RESULTS)} checks, {n_fail} failed')
raise SystemExit(1 if n_fail else 0)
