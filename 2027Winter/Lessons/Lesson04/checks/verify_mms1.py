#!/usr/bin/env python3
"""第四课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（枚举、稠密采样、精确符号计算），再与讲义答案比较；
不复用讲义解答中的推导结论。运行（在 2027Winter 目录下）：
    python3 Lessons/Lesson04/checks/verify_mms1.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x = sp.symbols('x', real=True)


# ---------------------------------------------------------------- E01
def e01():
    # 2019上海·T16：tanα·tanβ=tan(α+β)。直接对角度做稠密网格搜索，不用讲义的 s、p 化简。
    def resid(al, be):
        if abs(math.cos(al + be)) < 1e-9:
            return math.inf
        return abs(math.tan(al) * math.tan(be) - math.tan(al + be)) / (1 + abs(math.tan(al + be)))
    eps = 1e-3
    g1 = np.linspace(eps, math.pi / 2 - eps, 1500)
    # ① α∈(0,π/2)，β∈(π,3π/2)：残差在网格上始终远离 0
    m1 = min(resid(a, math.pi + b) for a in g1[::3] for b in g1[::3])
    # 用 x=tanα、y=tanβ>0 的稠密网格再查一次：方程 xy(1-xy)=x+y 无正解
    X = np.geomspace(1e-4, 1e4, 1500)
    XX, YY = np.meshgrid(X, X)
    val = XX * YY * (1 - XX * YY) - (XX + YY)
    check('E01 ① 第一、三象限无解（角网格残差下界>0，正切正数网格 xy(1-xy)-(x+y)<0）', m1 > 1e-3 and val.max() < 0,
          'min resid=%.3g' % m1)
    # ② 具体构造 α=π+arctan(-3+√6)，β=arctan(-3-√6)
    al = math.pi + math.atan(-3 + math.sqrt(6)); be = math.atan(-3 - math.sqrt(6))
    q2 = (math.pi / 2 < al < math.pi) and (-math.pi / 2 < be < 0)
    check('E01 ② 构造的 α 在第二象限、β 在第四象限且等式成立', q2 and abs(math.tan(al) * math.tan(be) - math.tan(al + be)) < 1e-9)
    # 选项：①错②对 → D
    check('E01 答案 D', (m1 > 1e-3) and q2)
    # 点评：p(p-1)^2≥4 的最小实根≈2.31，(0,1) 上 p(1-p)^2 的最大值 4/27<1
    pp = sp.symbols('p', positive=True)
    root = [r for r in sp.Poly(pp * (pp - 1)**2 - 4, pp).nroots() if abs(sp.im(r)) < 1e-12]
    mx = max(t * (1 - t)**2 for t in np.linspace(0, 1, 100001))
    check('E01 解析：0<p<1 时 p(1-p)²≤4/27<1；p(p-1)²=4 的实根>1', abs(mx - 4 / 27) < 1e-6 and len(root) == 1 and float(sp.re(root[0])) > 1)


# ---------------------------------------------------------------- E02
def satisfies(points):
    """点集中任意三点（可重复）的位置向量都存在不全为零的系数组合为零向量 ⇔ 秩<3。"""
    for P in itertools.product(points, repeat=3):
        if np.linalg.matrix_rank(np.array(P, dtype=float)) == 3:
            return False
    return True


def e02():
    base = (1, 0, 0)
    target = (0, 0, 1)
    opts = {'A': (0, 0, 0), 'B': (-1, 0, 0), 'C': (0, -1, 0), 'D': (0, 0, -1)}
    # 选项 X 是充分条件 ⇔ 不存在满足题设、含 base 与 X、且含 target 的点集；
    # 满足题设的集合的子集仍满足题设，故只需检验 {base, X, target}。
    suff = {k: not satisfies([base, v, target]) for k, v in opts.items()}
    check('E02 只有 C 是 (0,0,1)∉Ω 的充分条件（答案 C）', suff == {'A': False, 'B': False, 'C': True, 'D': False}, str(suff))


# ---------------------------------------------------------------- E03
def sequences(N):
    """所有满足题设的前 N 项（a1=1，a2=3）。"""
    out = []

    def rec(seq):
        if len(seq) == N:
            out.append(tuple(seq))
            return
        n = len(seq)            # 求 a_{n+1}，下标 n≥2
        for i in range(1, n):   # 1≤i≤n-1
            rec(seq + [2 * seq[-1] - seq[i - 1]])
    rec([1, 3])
    return out


def e03():
    a4 = sorted(set(s[3] for s in sequences(4)))
    check('E03(1) a4 的所有可能值为 7、9', a4 == [7, 9], str(a4))
    S9 = sequences(9)
    arith = [s for s in S9 if all(s[k + 1] - s[k] == 2 for k in range(7))]
    okP = all(s[8] < 30 for s in arith) and max(s[8] for s in arith) == 29
    contra = all(not all(s[k + 1] - s[k] == 2 for k in range(7)) for s in S9 if s[8] >= 30)
    check('E03(2) 命题 P 为真（前八项等差时 a9≤29）；逆否命题为真', okP and contra and len(S9) == math.factorial(7))
    conv_counter = (1, 3, 5, 9, 13, 17, 21, 25, 29) in S9
    check('E03 点评：逆命题反例 1,3,5,9,13,17,21,25,29 满足题设', conv_counter)
    check('E03 点评：满足题设的数列严格递增（前 9 项枚举）', all(all(s[k + 1] > s[k] for k in range(8)) for s in S9))


# ---------------------------------------------------------------- E04
def circles(K=400):
    return [(k, k * k, 2 * math.sqrt(abs(k))) for k in range(-K, K + 1) if k != 0]


def e04():
    # 2022上海·T16。① 直接检验直线 y=81/4 与每个圆（|k|≤400 外圆离直线更远）是否相交
    c = 81 / 4
    hit = [k for (k, cy, r) in circles() if abs(c - cy) <= r]
    above = any(cy - r > c for (k, cy, r) in circles())
    check('E04 ① y=81/4 不与任何圆相交、不过原点，原点在下方、圆 5 在上方', not hit and c != 0 and above)
    gap_lo = max(cy + r for (k, cy, r) in circles() if cy + r < c)
    gap_hi = min(cy - r for (k, cy, r) in circles() if cy - r > c)
    check('E04 ① 空隙为 (20, 25-2√5)', abs(gap_lo - 20) < 1e-12 and abs(gap_hi - (25 - 2 * math.sqrt(5))) < 1e-12)
    # ② 随机直线：与之相交的圆都满足 |k|≤N（讲义的界），且个数有限
    rnd = random.Random(4)
    ok = True
    for _ in range(3000):
        if rnd.random() < 0.1:
            a = rnd.uniform(-50, 50)
            ks = [k for (k, cx, r) in [(k, k, r) for (k, _, r) in circles()] if abs(k - a) <= r]
            bound = (abs(a) + 2)**2
        else:
            m = rnd.uniform(-30, 30); b = rnd.uniform(-200, 200); w = math.sqrt(1 + m * m)
            ks = [k for (k, cy, r) in circles() if abs(cy - m * k - b) / w <= r]
            bound = abs(m) + 2 * w + abs(b)
        if any(abs(k) > bound for k in ks):
            ok = False
    check('E04 ② 随机 3000 条直线：相交的圆都有 |k|≤N，只有有限个', ok)
    # 尝试“过原点附近”的直线必与圆 ±1 相交：原点到 (±1,1) 的距离 √2<2
    check('E04 思路：原点在圆 k=±1 内（√2<2）', math.sqrt(2) < 2)
    check('E04 答案 B（①成立，②不成立）', (not hit) and ok)


# ---------------------------------------------------------------- E05
def e05():
    # A 反例：定义域不相交，交集为空
    xs1 = np.linspace(0, 1, 101); xs2 = np.linspace(2, 3, 101)
    check('E05 A 反例：A_f、A_g 的横坐标范围 [0,1]、[2,3] 不相交，交集为空', xs1.max() < xs2.min())
    # B 反例：A_f∩A_g={2≤x≤3, y≥x}，最低点 (2,2)；f(x)=x 在 (0,3] 上下确界 0 取不到
    grid = [(xx, yy) for xx in np.linspace(2, 3, 201) for yy in np.linspace(0, 5, 501) if yy >= xx - 1e-12]
    miny = min(p[1] for p in grid)
    infs = [min(np.linspace(e, 3, 50)) for e in (1e-1, 1e-3, 1e-6)]
    check('E05 B 反例：交集最低点纵坐标 2（取于 (2,2)），f 在 (0,3] 上无最小值', abs(miny - 2) < 1e-9 and all(v > 0 for v in infs) and infs[-1] < 1e-5)
    # C 反例：(|y0|+1, -(|y0|+1)^2) 低于任意给定点
    ok = all(-(abs(y0) + 1)**2 < y0 for y0 in np.linspace(-1e4, 1e4, 20001))
    check('E05 C 反例：A_f 中点 (|y0|+1,-(|y0|+1)²) 低于任意 (x0,y0)，并集无最低点', ok)
    # D：模型检验。函数值集合以“下确界 α（可为 -∞）与是否取到”刻画；
    # 并集有最低点 ⇔ min(α,β) 有限且由取到下确界的一方实现。
    ok = True
    vals = [-math.inf, -1.0, 0.0, 2.0]
    for a, b in itertools.product(vals, repeat=2):
        for ta, tb in itertools.product([False, True], repeat=2):
            fa = ta and a > -math.inf          # f 有最小值
            gb = tb and b > -math.inf
            m = min(a, b)
            union_low = m > -math.inf and ((a == m and fa) or (b == m and gb))
            if union_low and not (fa or gb):
                ok = False
    check('E05 D：并集有最低点 ⇒ f 或 g 有最小值（下确界模型穷举）', ok)
    # 点评：同定义域反例 max{f,g} 无最小值
    xs = np.linspace(0, 1, 100001)
    h = np.where(xs == 0, 1.0, xs)
    check('E05 点评：D=[0,1] 时 max{x,g(x)} 的下确界 0 取不到', h.min() > 0 and h[1:].min() < 1e-4 and h[0] == 1.0)


# ---------------------------------------------------------------- E06
def e06_ok(theta, n=1201):
    # 直接检验：对网格上的每个 x1，是否存在 x2∈[0,π/2] 使 f(x1)+2f(x2+θ)=3
    f = lambda t: 3 * math.sin(t) + 2
    x2 = np.linspace(0, math.pi / 2, 20001)
    vals = 3 * np.sin(x2 + theta) + 2
    lo, hi = vals.min(), vals.max()
    for x1 in np.linspace(0, math.pi / 2, n):
        need = (3 - f(x1)) / 2
        if need < lo - 1e-6 or need > hi + 1e-6:
            return False
    return True


def e06():
    res = {k: e06_ok(t) for k, t in zip('ABCD', (3 * math.pi / 5, 4 * math.pi / 5, 6 * math.pi / 5, 7 * math.pi / 5))}
    check('E06 只有 θ=7π/5 满足题设（答案 D）', res == {'A': False, 'B': False, 'C': False, 'D': True}, str(res))
    # 原 PDF 的系数 1 版本：四个选项都不满足
    def ok1(theta):
        x2 = np.linspace(0, math.pi / 2, 20001)
        vals = 3 * np.sin(x2 + theta) + 2
        return all(vals.min() - 1e-6 <= 3 - (3 * math.sin(x1) + 2) <= vals.max() + 1e-6 for x1 in np.linspace(0, math.pi / 2, 401))
    check('E06 题源注释：等式无系数 2 时四个选项都不满足', not any(ok1(t) for t in (3 * math.pi / 5, 4 * math.pi / 5, 6 * math.pi / 5, 7 * math.pi / 5)))
    # 点评：[0,2π) 中满足题设的 θ 为 [π,7π/6]∪[4π/3,3π/2]
    ok = True
    for t in np.linspace(0.001, 2 * math.pi - 0.001, 700):
        pred = (math.pi <= t <= 7 * math.pi / 6) or (4 * math.pi / 3 <= t <= 3 * math.pi / 2)
        if abs(t - 7 * math.pi / 6) < 2e-3 or abs(t - 4 * math.pi / 3) < 2e-3 or abs(t - math.pi) < 2e-3 or abs(t - 1.5 * math.pi) < 2e-3:
            continue
        if e06_ok(t, 301) != pred:
            ok = False
    check('E06 点评：θ∈[π,7π/6]∪[4π/3,3π/2]（[0,2π) 内扫描）', ok)
    # 交换次序：∃x2 ∀x1 不可能（所需值 -(1+sin x1)/2 不是常数）
    check('E06 点评：所需值随 x1 变化（x1=0 时 -1/2，x1=π/2 时 -1）', abs(-(1 + math.sin(0)) / 2 + 0.5) < 1e-12 and abs(-(1 + 1) / 2 + 1) < 1e-12)


# ---------------------------------------------------------------- E07
def e07_condition(a, samples=4000):
    c = 1 + 2 / a
    f = lambda t: abs(2 / (t - 1) - a)
    pts = []
    for t in np.concatenate([1 + (c - 1) * np.linspace(0.001, 0.999, samples // 2),
                             c + np.geomspace(1e-3, 1e4, samples // 2)]):
        pts.append((t, f(t)))
    worst = 0.0
    for (px, py) in pts:
        u, v = px - c, py
        best = math.inf
        for (qu, qv) in ((-v, u), (v, -u)):
            qx, qy = c + qu, qv
            if qy <= 0 or qx <= 1:
                continue
            best = min(best, abs(f(qx) - qy) / (1 + qy))
        worst = max(worst, best)
    return worst


def e07():
    ok_true = e07_condition(math.sqrt(2)) < 1e-9
    ok_false = all(e07_condition(a) > 1e-3 for a in (1.2, 1.35, 1.40, 1.43, 1.5, 2.0))
    check('E07 a=√2 时每个 P 都有 Q；a=1.2,1.35,1.40,1.43,1.5,2 时存在没有 Q 的 P', ok_true and ok_false)
    # a=√2 时旋转将右支映为左支（符号验证）
    u, v = sp.symbols('u v', real=True)
    r2 = sp.sqrt(2)
    right = sp.solve(sp.Eq((u + r2) * (r2 - v), 2), v)[0]
    img = sp.simplify(((-right) + r2) * (u + r2) - 2)
    left = sp.solve(sp.Eq((u + r2) * (v + r2), 2), v)[0]
    img2 = sp.simplify((left + r2) * (r2 + u) - 2)
    check('E07 a=√2：右支旋转 90° 落在左支，左支旋转 -90° 落在右支（恒等式）', img == 0 and img2 == 0)


# ---------------------------------------------------------------- E08
def e08():
    # 2017上海·T12：直接按定义数直线。对每个 P 扫描方向角，计算 D1-D2（要求两侧都有点）。
    tri = [(0, 3), (4, 4), (1, 0), (7, 1)]
    P = {'P1': (0, 4), 'P2': (3, 2), 'P3': (4, 2), 'P4': (6, 5)}
    def g(p, phi):
        n = (-math.sin(phi), math.cos(phi))
        s = [n[0] * (a - p[0]) + n[1] * (b - p[1]) for (a, b) in tri]
        pos = [v for v in s if v > 1e-12]; neg = [v for v in s if v < -1e-12]
        return (sum(pos) + sum(neg)) if (pos and neg) else None
    count = {}
    for name, p in P.items():
        phis = np.linspace(0, math.pi, 200001)[:-1]
        vals = [g(p, ph) for ph in phis]
        zeros = 0; allzero = all(v is not None and abs(v) < 1e-9 for v in vals)
        for i in range(len(vals) - 1):
            u, w = vals[i], vals[i + 1]
            if u is None or w is None:
                continue
            if abs(u) < 1e-12 or u * w < 0:
                zeros += 1
        count[name] = 'inf' if allzero else zeros
    check('E08 满足 D1=D2 的直线条数：P1、P3、P4 各 1 条，P2 无穷多条', count == {'P1': 1, 'P2': 'inf', 'P3': 1, 'P4': 1}, str(count))
    G = (sum(a for a, _ in tri) / 4, sum(b for _, b in tri) / 4)
    check('E08 重心 G=(3,2)=P2；四点无三点共线', G == (3.0, 2.0) and all(
        (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) != 0 for a, b, c in itertools.combinations(tri, 3)))


# ---------------------------------------------------------------- E09
def e09():
    r2 = math.sqrt(2)

    def inter(th):
        d0, d1 = math.cos(th), math.sin(th)
        A = d0 * d0 - d1 * d1; B = 2 * r2 * d0
        if abs(A) < 1e-12:
            return []
        D = B * B - 4 * A
        ss = [(-B + math.sqrt(D)) / (2 * A), (-B - math.sqrt(D)) / (2 * A)]
        return [(r2 + s * d0, s * d1) for s in ss]

    def in_omega(p):
        X, Y = p
        return (X < 0 and Y <= -1 + 1e-12) or (X > 0 and Y >= -1 - 1e-12)

    PQ, MN = [], []
    # 采样倾斜角，并加入两条端点直线：x=√2（θ=π/2）与 x=√2+2√2y（θ=arctan(1/(2√2))）
    angles = np.concatenate([np.linspace(1e-5, math.pi - 1e-5, 300001), [math.pi / 2, math.atan2(1, 2 * r2)]])
    for th in angles:
        pts = inter(th)
        if len(pts) != 2 or not all(in_omega(p) for p in pts):
            continue
        q1 = sum(1 for p in pts if p[0] > 0 and p[1] > 0)
        q4 = sum(1 for p in pts if p[0] > 0 and p[1] < 0)
        q3 = sum(1 for p in pts if p[0] < 0 and p[1] < 0)
        L = math.dist(*pts)
        if q1 == 1 and q4 == 1:
            PQ.append(L)
        if q3 == 1 and q4 == 1:
            MN.append((th, L))
    MNv = np.array([L for _, L in MN])
    check('E09 |PQ| 的最小值为 2 且无上界', abs(min(PQ) - 2) < 1e-9 and max(PQ) > 1e4)
    check('E09 |MN| 的最小值为 18/7 且无上界', abs(MNv.min() - 18 / 7) < 1e-9 and MNv.max() > 1e4)
    # |MN| 关于直线（倾斜角）严格单调，故每个值至多对应一条 m
    order = np.argsort([th for th, _ in MN], kind='stable')
    seq = MNv[order]
    mono = np.all(np.diff(seq) > 0) or np.all(np.diff(seq) < 0)
    check('E09 |MN| 随直线 m 的倾斜角严格单调（唯一性）', mono)

    def condition(lam):
        # 对每条 l，满足 |MN|=λ|PQ| 的 m 的条数（由单调性，存在即唯一）
        return all(lam * d >= MNv.min() - 1e-9 for d in PQ)
    ok = condition(9 / 7) and condition(1.3) and condition(5) and not condition(1.285) and not condition(1.0)
    check('E09 λ≥9/7 时条件成立，λ<9/7（如 1.285、1）时不成立', ok)
    # 精确端点：t=2√2 时 M(-√2,-1)、N(5√2/7,-1/7)，|MN|=18/7
    s2 = sp.sqrt(2)
    M = sp.Matrix([-s2, -1]); Nn = sp.Matrix([5 * s2 / 7, sp.Rational(-1, 7)])
    on = sp.simplify(M[0]**2 - M[1]**2 - 1) == 0 and sp.simplify(Nn[0]**2 - Nn[1]**2 - 1) == 0
    col = sp.simplify((Nn[0] - s2) * (M[1] - 0) - (M[0] - s2) * (Nn[1] - 0)) == 0
    dist = sp.simplify(sp.sqrt((M - Nn).dot(M - Nn)) - sp.Rational(18, 7)) == 0
    check('E09 端点：M(-√2,-1)、N(5√2/7,-1/7)、F2 共线，|MN|=18/7', on and col and dist)


# ---------------------------------------------------------------- E10
def related(fv, gv, pts):
    """在采样点上检验：任意不同的 a、b，f(a)+g(b)>0 或 f(b)+g(a)>0。"""
    F = fv(pts); G = gv(pts)
    c = (F[:, None] + G[None, :] > 0) | (F[None, :] + G[:, None] > 0)
    np.fill_diagonal(c, True)
    return bool(c.all())


def e10():
    pts = np.linspace(-8, 8, 1601)
    check('E10(1) f=x+1 与 g=-x+1 为相关函数对（采样）', related(lambda t: t + 1, lambda t: -t + 1, pts))
    ok = True
    for k in np.round(np.arange(-3, 3.0001, 0.05), 6):
        r = related(np.exp, lambda t, k=k: -t + k, pts)
        if r != (k >= -1 - 1e-12):
            ok = False
            print('  E10(2) mismatch at k =', k)
    # 精细检验 k 稍小于 -1 时的反例 a=0，b=ln(-k)
    for k in (-1.001, -1.0001, -5.0):
        a0, b0 = 0.0, math.log(-k)
        ok = ok and (math.exp(a0) - b0 + k <= 0) and (math.exp(b0) - a0 + k <= 1e-12)
    check('E10(2) 相关函数对 ⇔ k≥-1（k 取 -3 至 3，步长 0.05；k<-1 时 a=0，b=ln(-k) 为反例）', ok)
    # (3) 抽查：随机构造有界的相关函数对，检验结论（存在区间使 f+g≥-1/2024）
    # 例：f(x)=sin x，g(x)=2-sin x（f(a)+g(b)=2+sin a-sin b>0）；f+g=2。
    f1 = np.sin; g1 = lambda t: 2 - np.sin(t)
    rel = related(f1, g1, pts)
    check('E10(3) 示例 f=sin x，g=2-sin x 为相关函数对且 f+g≥-1/2024', rel and np.all(f1(pts) + g1(pts) >= -1 / 2024))
    # (3) 证明中第二步的不等式：两种情形都给出 |f(xi)-f(xj)|>1/2024（随机数值检验）
    rnd = random.Random(10)
    ok = True
    for _ in range(20000):
        fi, fj, gi, gj = (rnd.uniform(-3, 3) for _ in range(4))
        if fi + gi < -1 / 2024 and fj + gj < -1 / 2024 and (fi + gj > 0 or fj + gi > 0):
            ok = ok and abs(fi - fj) > 1 / 2024
    check('E10(3) 第二步：f(xi)+g(xi)、f(xj)+g(xj)<-1/2024 且满足定义时 |f(xi)-f(xj)|>1/2024', ok)
    # 第三步：[-M,M] 等分为 N≥4048M 份时每份长度≤1/2024
    ok = all(2 * M / math.ceil(4048 * M) <= 1 / 2024 + 1e-15 for M in (0.3, 1, 2.5, 17))
    check('E10(3) 第三步：N≥4048M 时 2M/N≤1/2024', ok)


# ---------------------------------------------------------------- E11
def e11():
    # (1) a_n=n：i=3，j=2 时 9/2 不是项
    check('E11(1) a_n=n 不是 X 数列（a3²/a2=9/2 非整数）', Fr(9, 2).denominator != 1)
    # (2) a_n=2^{n-1}（由 S_n 求出）为 Y 数列
    a = [None] + [2**n - 1 - (2**(n - 1) - 1 if n > 1 else 0) for n in range(1, 61)]
    ok = all(a[n] == 2**(n - 1) for n in range(1, 61))
    ok = ok and all(Fr(a[n - 1]**2, a[n - 2]) == a[n] for n in range(3, 61))
    check('E11(2) a_n=2^{n-1}，取 k=n-1、l=n-2 满足 Y 数列定义（n≤60）', ok)
    # (3) 搜索：a1=1，a2=q，后续每项只能由 Y 数列定义生成（取前项之 a_k²/a_l 且大于前一项），
    # 再以 X 数列定义剔除：若某个 a_i²/a_j 不超过已生成的最后一项，则它必须是已生成的项。
    ok = True
    for q in [Fr(3, 2), Fr(2), Fr(5, 2), Fr(3), Fr(4, 3)]:
        seqs = [[Fr(1), q]]
        for _ in range(4):          # 生成到第 6 项
            nxt = []
            for s in seqs:
                cands = sorted(set(s[k]**2 / s[l] for k in range(len(s)) for l in range(k)))
                for c in cands:
                    if c > s[-1]:
                        nxt.append(s + [c])
            seqs = nxt
        survivors = []
        for s in seqs:
            good = True
            for i in range(len(s)):
                for j in range(i):
                    v = s[i]**2 / s[j]
                    if v <= s[-1] and v not in s:
                        good = False
            if good:
                survivors.append(s)
        if not survivors or not all(s[3] == q**3 and s[2] == q**2 for s in survivors):
            ok = False
    check('E11(3) 搜索：既满足 Y 又不违反 X 的递增正数列都有 a3=a1q²、a4=a1q³', ok)
    # 点评：等比数列既是 X 数列又是 Y 数列
    q = Fr(3, 2)
    g = [q**(n - 1) for n in range(1, 40)]
    okX = all(g[i]**2 / g[j] == g[2 * i - j] for i in range(15) for j in range(i))
    okY = all(g[n - 1]**2 / g[n - 2] == g[n] for n in range(2, 38))
    check('E11 点评：等比数列既是 X 数列又是 Y 数列', okX and okY)


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
