#!/usr/bin/env python3
"""第九课 新定义与创新题（MMS2）例题答案的独立验算。

每个检查从题目条件出发（枚举、稠密采样、精确计算），再与讲义答案比较。
运行（在 2027Winter 目录下）：python3 Lessons/Lesson09/checks/verify_mms2.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []
random.seed(20261106)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E02 群
def e02():
    # ① N 关于加法：枚举 a,b∈{0..20}，寻找方程 x+a=b 在 N 中无解的情形
    fail_N = any(all(x + a != b for x in range(0, 50)) for a in range(21) for b in range(21))
    # ② Q 关于乘法：0·y=1 在 Q 中无解（对任意有理数 y，0·y=0）
    fail_Q = all(Fr(0) * Fr(p, q) != 1 for p in range(-30, 31) for q in range(1, 31))
    # ③ 平面向量的数量积是实数，不是平面向量：封闭性不成立
    dot = lambda u, v: u[0] * v[0] + u[1] * v[1]
    fail_V = not isinstance(dot((1, 2), (3, 4)), tuple)
    # ④ C 关于加法：随机检验封闭、结合，及 x=b-a 是两个方程的解
    ok_C = True
    for _ in range(2000):
        a, b, c = (complex(random.randint(-9, 9), random.randint(-9, 9)) for _ in range(3))
        ok_C &= isinstance(a + b, complex) and (a + b) + c == a + (b + c)
        x = b - a
        ok_C &= (x + a == b) and (a + x == b)
    true_count = [not fail_N, not fail_Q, not fail_V, ok_C].count(True)
    check('E02 只有④为真，真命题 1 个，选 B', fail_N and fail_Q and fail_V and ok_C and true_count == 1)


# ---------------------------------------------------------------- E01 伴随
def e01():
    def comp(z, w):  # z-w∈R 或 z-conj(w)∈R
        return (z[1] - w[1]) == 0 or (z[1] + w[1]) == 0
    vals = [Fr(k, 2) for k in range(-6, 7)]
    pts = [(x, y) for x in (Fr(-1), Fr(0), Fr(3, 2)) for y in vals]
    opts = {
        'A': lambda z, w: z[0] + w[0] == 0,
        'B': lambda z, w: z[0] - w[0] == 0,
        'C': lambda z, w: z[1] + w[1] == 0,
        'D': lambda z, w: z[1] - w[1] == 0,
    }
    good = []
    for key, opt in opts.items():
        ok = True
        for z in pts:
            for w in pts:
                if not comp(z, w):
                    continue
                lhs = comp((w[0], w[1] - 1), (z[0], z[1] + 1))   # ω-i 与 z+i 伴随
                if lhs != opt(z, w):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            good.append(key)
    check('E01 充要条件为 Im z+Im ω=0，选 C', good == ['C'], str(good))


# ---------------------------------------------------------------- E03 ⊗ 运算
def e03():
    cx, cy, r = -2.0, 1.0, math.sqrt(5)
    otimes = lambda u, v: u[0] * v[0] - u[1] * v[1]
    vals = []
    for th in np.linspace(0, 2 * math.pi, 3001):
        A2 = (cx + r * math.cos(th), cy + r * math.sin(th))
        for ph in (th + 0.9, th + 2.1, th + 1.4):          # 直径方向不过 A2
            A1 = (cx + r * math.cos(ph), cy + r * math.sin(ph))
            A3 = (2 * cx - A1[0], 2 * cy - A1[1])
            v1 = (A1[0] - A2[0], A1[1] - A2[1]); v3 = (A3[0] - A2[0], A3[1] - A2[1])
            assert abs(v1[0] * v3[0] + v1[1] * v3[1]) < 1e-9   # A1A2 ⊥ A2A3
            vals.append(abs(otimes(A1, A2) + otimes(A2, A3)))
    vals = np.array(vals)
    # 端点：A2=O 时为 0，A2=(-4,0) 时为 16
    e0 = abs(-4 * 0 - 2 * 0)
    e16 = abs(-4 * (-4) - 2 * 0)
    # 圆上的点满足 x^2+y^2+4x-2y=0
    on = abs((-4) ** 2 + 0 + 4 * (-4) - 0) < 1e-12 and abs(0) < 1e-12
    check('E03 取值范围 [0,16]', vals.min() < 1e-2 and abs(vals.max() - 16) < 1e-3
          and vals.max() <= 16 + 1e-9 and e0 == 0 and e16 == 16 and on,
          'min=%.4g max=%.6g' % (vals.min(), vals.max()))


# ---------------------------------------------------------------- E04 R 函数
def injective_branches(F, branches, n=40001):
    """F 在各区间上连续：各分支严格单调且值域两两不交，则取每个值至多一次。"""
    ranges = []
    for lo, hi in branches:
        xs = np.linspace(lo, hi, n)
        v = F(xs)
        d = np.diff(v)
        if not (np.all(d < 0) or np.all(d > 0)):
            return False
        ranges.append((v.min(), v.max()))
    for (a1, b1), (a2, b2) in itertools.combinations(ranges, 2):
        if max(a1, a2) < min(b1, b2):
            return False
    return True


def e04():
    # ①：F(x)=(m-2)x+1/x，x≠0
    good_m = []
    for m in np.round(np.arange(-3, 5.0001, 0.05), 6):
        F = lambda x, m=m: (m - 2) * x + 1 / x
        if injective_branches(F, [(-60, -1e-3), (1e-3, 60)]):
            good_m.append(m)
    ok1 = good_m == [2.0]
    # ②：F(x)=k(x+1)e^{-x}-x 在 R 上取每个值至多一次 ⇔ F 严格单调
    xs = np.linspace(-12, 40, 200001)
    good_k = []
    ks = sorted(set(np.round(np.arange(-4, 1.0001, 0.01), 6)) | {-math.e})
    for k in ks:
        F = k * (xs + 1) * np.exp(-xs) - xs
        d = np.diff(F)
        if np.all(d < 0) or np.all(d > 0):
            good_k.append(k)
    lo, hi = min(good_k), max(good_k)
    contiguous = all(k in good_k for k in ks if lo <= k <= hi)
    ints = [k for k in range(-5, 3) if lo - 1e-9 <= k <= hi + 1e-9]
    ok2 = abs(lo + math.e) < 1e-9 and abs(hi) < 1e-9 and contiguous and ints == [-2, -1, 0]
    check('E04 ①仅 m=2（真）；② k∈[-e,0]，整数 3 个（假），选 B', ok1 and ok2,
          'm=%s, k∈[%.4f,%.4f], ints=%s' % (good_m, lo, hi, ints))


# ---------------------------------------------------------------- E05 I 排列
def n_I(fs, xs):
    cnt = 0
    for (i, j, k) in itertools.permutations((0, 1, 2)):
        ok = np.all(fs[0] <= fs[i] + 1e-12) and np.all(fs[0] + fs[1] <= fs[i] + fs[j] + 1e-12)
        cnt += bool(ok)
    return cnt


def e05():
    xs = np.linspace(3, 200, 200001)
    f1, f2, f3 = xs, 0 * xs, xs**2 + 1
    perm = (2, 0, 1)        # (3,1,2)
    ok1 = np.all(f1 <= [f1, f2, f3][perm[0]]) and np.all(f1 + f2 <= [f1, f2, f3][perm[0]] + [f1, f2, f3][perm[1]])
    xs = np.concatenate([np.linspace(1e-6, 3, 300001), np.linspace(3, 100, 20001), [0.5]])
    good = []
    for m in np.round(np.arange(-2, 1.0001, 0.01), 6):
        fs = (xs - 1, xs + m, xs**2)
        if n_I(fs, xs) == 6:
            good.append(m)
    ok2 = abs(min(good) + 1) < 1e-9 and abs(max(good) + 0.25) < 1e-9 and len(good) == 76
    # 精确端点：m=-1/4 时 x^2-x-m=(x-1/2)^2≥0，在 x=1/2 取等
    x = sp.symbols('x', positive=True)
    ok3 = sp.simplify(x**2 - x + sp.Rational(1, 4) - (x - sp.Rational(1, 2))**2) == 0
    check('E05 (1) 是 I 排列；(2) m∈[-1,-1/4]', ok1 and ok2 and ok3,
          'm∈[%.2f,%.2f]' % (min(good), max(good)))


# ---------------------------------------------------------------- E06 性质 P
def has_P(f, T=6.0, n=6001):
    """性质 P ⇔ 对 0≤s<t：max(f(s),f(-s)) < min(f(t),f(-t))。"""
    ts = np.linspace(0, T, n)
    M = np.maximum(f(ts), f(-ts))
    m = np.minimum(f(ts), f(-ts))
    run = np.maximum.accumulate(M)
    return bool(np.all(run[:-1] < m[1:]))


def e06():
    ok1 = (2 < 3) and math.exp(-2) > math.exp(-3)      # |x1|<|x2| 而 f(x1)>f(x2)
    good = []
    for a in np.round(np.arange(-3, 1.0001, 0.05), 6):
        for b in np.round(np.arange(-1, 2.0001, 0.05), 6):
            f = lambda x, a=a, b=b: np.where(x <= 0, a * x, x + b)
            if has_P(f):
                good.append((a, b))
    check('E06 (1) 不具有；(2) a=-1，b=0', ok1 and good == [(-1.0, 0.0)], str(good))


# ---------------------------------------------------------------- E07 轮换均值数列
def e07():
    i, j, k, a1, d, b1, q = sp.symbols('i j k a1 d b1 q')
    t = lambda n: a1 + (n - 1) * d / 2                           # 等差数列的 S_n/n
    expr = (i - j) * t(k) + (j - k) * t(i) + (k - i) * t(j)
    ok1 = sp.simplify(expr) == 0
    # c 只能为 0：交换 i、j 得相反数
    T = sp.Function('T')
    E = (i - j) * T(k) + (j - k) * T(i) + (k - i) * T(j)
    ok0 = sp.simplify(E + E.subs({i: j, j: i}, simultaneous=True)) == 0
    # 等比数列（q≠1）：取 (1,2,3) 的条件化为 (q-1)^2=0
    S = lambda n: b1 * (1 - q**n) / (1 - q)
    tg = lambda n: S(n) / n
    cond = sp.factor(sp.simplify(-tg(3) - tg(1) + 2 * tg(2)))
    ok2 = sp.simplify(cond + b1 * (q - 1)**2 / 3) == 0 and sp.solve(cond / b1, q) == [1]
    # 数值：随机等比数列（q≠1）存在不为常数的组合
    ok3 = True
    for _ in range(200):
        bb, qq = random.uniform(0.5, 3), random.choice([-2, -0.5, 0.3, 2, 3])
        tt = [bb * sum(qq**m for m in range(n)) / n for n in range(1, 8)]
        vals = {round((ii - jj) * tt[kk - 1] + (jj - kk) * tt[ii - 1] + (kk - ii) * tt[jj - 1], 9)
                for ii, jj, kk in itertools.permutations(range(1, 8), 3)}
        ok3 &= len(vals) > 1
    check('E07 ①真②假，选 A', ok0 and ok1 and ok2 and ok3, 'cond=%s' % cond)


# ---------------------------------------------------------------- E08 完全平方数列
def is_sq(v):
    return v >= 0 and math.isqrt(v) ** 2 == v


def e08():
    good_t = []
    for t in range(1, 60):
        T = lambda n: (n - t) ** 2
        b = [T(1)] + [T(n) - T(n - 1) for n in range(2, 301)]
        U, ok = 0, True
        for v in b:
            U += abs(v)
            if not is_sq(U):
                ok = False
                break
        if ok:
            good_t.append(t)
    ok2 = all(is_sq(sum(p * p * (2 * n - 1) for n in range(1, N + 1)))
              for p in range(1, 21) for N in range(1, 101))
    check('E08 ① t 只有 1（真）；② a_n=p^2(2n-1)（真），选 A', good_t == [1] and ok2, str(good_t))


# ---------------------------------------------------------------- E09 X 数列与 Y 数列
def e09():
    # (1) a_n=n：取 i=3, j=2，a_i^2/a_j=9/2 不是项；并穷举确认 a_n=n 不是 X 数列
    terms = set(range(1, 10**4))
    bad = [(i, j) for i in range(2, 30) for j in range(1, i) if Fr(i * i, j) not in terms]
    ok1 = (3, 2) in bad and Fr(9, 2).denominator != 1
    # (2) S_n=2^n-1 ⇒ a_n=2^{n-1}（含 n=1）
    S = lambda n: 2**n - 1
    a = [None] + [S(1)] + [S(n) - S(n - 1) for n in range(2, 80)]
    ok2 = all(a[n] == 2**(n - 1) for n in range(1, 80))
    # 每个 n≥3 有 k>l 使 a_n=a_k^2/a_l，且 k=n-1,l=n-2 可取
    ok3 = all(Fr(a[n - 1]**2, a[n - 2]) == a[n] for n in range(3, 80))
    # n=1,2 时无 k>l 满足（2k-l≥3）
    ok4 = all(Fr(a[k]**2, a[l]) not in (a[1], a[2]) for k in range(2, 40) for l in range(1, k))
    # 点评：a_n=2^{n-1} 也是 X 数列
    pw = set(a[1:])
    ok5 = all(Fr(a[i]**2, a[j]) in pw for i in range(2, 30) for j in range(1, i))
    check('E09 (1) 不是 X 数列（i=3,j=2）；(2) a_n=2^{n-1}，取 k=n-1,l=n-2；点评结论', ok1 and ok2 and ok3 and ok4 and ok5)


# ---------------------------------------------------------------- E10 K 列
def e10():
    A = range(1, 9)
    moves = [(dx, dy) for dx in (3, -3, 4, -4) for dy in (3, -3, 4, -4) if {abs(dx), abs(dy)} == {3, 4}]
    second = sorted((3 + dx, 3 + dy) for dx, dy in moves if 3 + dx in A and 3 + dy in A)
    ok1 = second == [(6, 7), (7, 6)]
    # (2)：在“点 + 下标奇偶”的状态图中搜索（不要求各项互异，条件更宽），
    # 偶数项横坐标属于 {3,4,5,6}，奇数项属于 {1,2,7,8}
    def allowed(p, par):
        return p[0] in ({3, 4, 5, 6} if par == 0 else {1, 2, 7, 8})
    def reach(src, dst):
        start = (src, 0)
        if not allowed(src, 0):
            return False
        seen, stack = {start}, [start]
        while stack:
            p, par = stack.pop()
            if p == dst and par == 0:
                return True
            for dx, dy in moves:
                q = (p[0] + dx, p[1] + dy)
                if q[0] in A and q[1] in A and allowed(q, 1 - par) and (q, 1 - par) not in seen:
                    seen.add((q, 1 - par)); stack.append((q, 1 - par))
        return False
    ok2 = not reach((3, 2), (4, 4)) and not reach((4, 4), (3, 2))
    # 对照：(3,2) 与同奇偶的 (3,4) 可以同在一个满足条件的序列中
    ok3 = reach((3, 2), (3, 4)) or reach((3, 2), (5, 2)) or reach((3, 2), (4, 3))
    check('E10 (1) (6,7) 或 (7,6)；(2) 不能', ok1 and ok2 and ok3, str(second))


# ---------------------------------------------------------------- E11 平移对称法
def e11():
    xs = np.linspace(0, 1, 1001)
    f, g = -xs**2 + xs + 1, -xs**2 - xs
    half = (f - g) / 2
    opts = {'A': (xs + .5, -(xs + .5)), 'B': (.5 + 2 * xs - xs**2, -(.5 + 2 * xs - xs**2)),
            'C': (.5 + xs**2, -(.5 + xs**2)), 'D': (.5 + 2 * xs - xs**2, -(.5 + xs**2))}
    match = [k for k, (u, l) in opts.items() if np.allclose(u, half) and np.allclose(l, -half)]
    area = float(np.trapezoid(f - g, xs)) if hasattr(np, 'trapezoid') else float(np.trapz(f - g, xs))
    check('E11 边界 y=±(x+1/2)，选 A；面积 2', match == ['A'] and np.all(f > g) and abs(area - 2) < 1e-6, str(match))


# ---------------------------------------------------------------- E12 对视
def seg_intersect(P1, P2, Q1, Q2):
    """三维线段 P1P2 与 Q1Q2 是否有公共点（精确有理运算）。"""
    u = [b - a for a, b in zip(P1, P2)]
    v = [b - a for a, b in zip(Q1, Q2)]
    w = [b - a for a, b in zip(P1, Q1)]
    # 解 P1 + s u = Q1 + t v
    M = sp.Matrix([[u[0], -v[0]], [u[1], -v[1]], [u[2], -v[2]]])
    rhs = sp.Matrix(w)
    sol = None
    for rows in itertools.combinations(range(3), 2):
        Ms = M.extract(list(rows), [0, 1])
        if Ms.det() != 0:
            sol = Ms.LUsolve(rhs.extract(list(rows), [0]))
            break
    if sol is None:
        return False          # 本题不出现平行情形
    s, t = sol
    if M * sp.Matrix([s, t]) != rhs:
        return False
    return 0 <= s <= 1 and 0 <= t <= 1


def e12():
    R = sp.Rational
    D, A, B, C = (0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0)
    A1, B1, D1 = (2, 0, 2), (2, 2, 2), (0, 0, 2)
    S = (0, 1, 0)
    pts = {'A': (2, 1, 0), 'B': B, 'C': (1, 2, 0), 'D': (2, 2, 1)}   # 选项：P、B、Q、R
    duishi = [k for k, X in pts.items()
              if not seg_intersect(D1, X, A1, S) and not seg_intersect(D1, X, B1, D)]
    check('E12 与 D1 对视的是点 Q，选 C', duishi == ['C'], str(duishi))


# ---------------------------------------------------------------- E13 自稳定曲线
def e13():
    ok1 = True
    for _ in range(300):
        a, b, th = random.uniform(.3, 4), random.uniform(.3, 4), random.uniform(0, 2 * math.pi)
        P = [(a * math.cos(th + 2 * math.pi * k / 3), b * math.sin(th + 2 * math.pi * k / 3)) for k in range(3)]
        cx = sum(p[0] for p in P) / 3; cy = sum(p[1] for p in P) / 3
        area = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[2][0] - P[0][0]) * (P[1][1] - P[0][1])
        on = all(abs(p[0]**2 / a**2 + p[1]**2 / b**2 - 1) < 1e-9 for p in P)
        ok1 &= abs(cx) < 1e-9 and abs(cy) < 1e-9 and abs(area) > 1e-6 and on
    # ②：双曲线上任取 A，令 B 取遍双曲线，C=-A-B，检验 C 不在双曲线上
    ok2 = True
    us = np.linspace(-6, 6, 120001)
    for _ in range(40):
        a, b = random.uniform(.5, 3), random.uniform(.5, 3)
        u0 = random.uniform(-2, 2); s0 = random.choice([1, -1])
        A = (s0 * a * math.cosh(u0), b * math.sinh(u0))
        for sB in (1, -1):
            Bx, By = sB * a * np.cosh(us), b * np.sinh(us)
            Cx, Cy = -A[0] - Bx, -A[1] - By
            gap = np.abs(Cx**2 / a**2 - Cy**2 / b**2 - 1)
            ok2 &= gap.min() > 1e-3
    # 符号推导：u^2/a^2-v^2/b^2 在 x0u/a^2=y0v/b^2、x0^2/a^2-y0^2/b^2=1 下等于 -b^2u^2/(a^2y0^2)
    a, b, x0, y0, u = sp.symbols('a b x0 y0 u', positive=True)
    v = b**2 * x0 * u / (a**2 * y0)
    expr = sp.simplify((u**2 / a**2 - v**2 / b**2).subs(x0, a * sp.sqrt(1 + y0**2 / b**2)))
    ok3 = sp.simplify(expr + b**2 * u**2 / (a**2 * y0**2)) == 0
    check('E13 ①真②假，选 B', ok1 and ok2 and ok3)


# ---------------------------------------------------------------- 解析与点评中的其他结论
def methods():
    # E04 解法中取的两点：p>0 时 F(1/(2√p))=F(2/√p)=5√p/2
    p = sp.symbols('p', positive=True)
    F = lambda x: p * x + 1 / x
    check('E04 ① p>0 时两点函数值同为 5√p/2',
          sp.simplify(F(1 / (2 * sp.sqrt(p))) - 5 * sp.sqrt(p) / 2) == 0 and sp.simplify(F(2 / sp.sqrt(p)) - 5 * sp.sqrt(p) / 2) == 0)
    # E04 ② (iv)：F'(-1/k)=e^{1/k}-1
    k, x = sp.symbols('k x')
    Fp = sp.diff(k * (x + 1) * sp.exp(-x) - x, x)
    check("E04 ② F'(-1/k)=e^{1/k}-1，F'(0)=-1，F'(1)=-k/e-1",
          sp.simplify(Fp.subs(x, -1 / k) - (sp.exp(1 / k) - 1)) == 0 and sp.simplify(Fp.subs(x, 0) + 1) == 0
          and sp.simplify(Fp.subs(x, 1) - (-k / sp.E - 1)) == 0)
    # E05 点评：n_I 只可能取 1,2,4,6（A∧C⇒B）
    vals = set()
    for A_, B_, C_ in itertools.product([False, True], repeat=3):
        if A_ and C_ and not B_:
            continue
        vals.add(1 + C_ + A_ + (A_ and B_) + (B_ and C_) + B_)
    check('E05 点评：n_I∈{1,2,4,6}', vals == {1, 2, 4, 6}, str(sorted(vals)))
    # E05 点评：I=(1,+∞) 时 m≤x^2-x 恒成立 ⇔ m≤0
    xs = np.linspace(1 + 1e-7, 50, 400001)
    good = [m for m in np.round(np.arange(-1, 1.0001, 0.01), 6) if np.all(m <= xs**2 - xs)]
    check('E05 点评：I=(1,+∞) 时条件化为 m≤0', abs(max(good)) < 1e-9)
    # E06 解法二中的三个反例
    ok = True
    for a in (-0.9, -0.5, -0.1):
        x1 = (1 - a) / 2
        ok &= (-a < x1 < 1) and x1 > -a
    for a in (-3, -2, -1.2):
        x2 = (1 - a) / 2
        ok &= (1 < x2 < -a)
    for a, b in ((-1, 0.5), (-2, 1), (-0.5, 2)):
        x2 = b / (2 * a); x1 = -x2 / 2
        ok &= abs(x1) < abs(x2) and (x1 + b) > a * x2
    check('E06 解法二的反例满足 |x1|<|x2| 且 f(x1)≥f(x2)', ok)
    # E03 解法：2x+y 在圆上的最值 2、-8 的切点 (0,2)、(-4,0)
    ok = all(abs(px**2 + py**2 + 4 * px - 2 * py) < 1e-12 for px, py in ((0, 2), (-4, 0)))
    th = np.linspace(0, 2 * math.pi, 100001)
    u = 2 * (-2 + math.sqrt(5) * np.cos(th)) + (1 + math.sqrt(5) * np.sin(th))
    check('E03 u=2x+y 在圆 C 上取遍 [-8,2]', ok and abs(u.min() + 8) < 1e-6 and abs(u.max() - 2) < 1e-6)
    # E12 坐标计算：E 点坐标
    D1 = sp.Matrix([0, 0, 2])
    want = {'P': (sp.Rational(1, 2), sp.Matrix([1, sp.Rational(1, 2), 1])),
            'B': (sp.Rational(1, 2), sp.Matrix([1, 1, 1])),
            'Q': (sp.Rational(2, 3), sp.Matrix([sp.Rational(2, 3), sp.Rational(4, 3), sp.Rational(2, 3)])),
            'R': (sp.Rational(2, 3), sp.Matrix([sp.Rational(4, 3)] * 3))}
    X = {'P': sp.Matrix([2, 1, 0]), 'B': sp.Matrix([2, 2, 0]), 'Q': sp.Matrix([1, 2, 0]), 'R': sp.Matrix([2, 2, 1])}
    lam = sp.symbols('lam')
    ok = True
    for key, (l0, E0) in want.items():
        E = D1 + lam * (X[key] - D1)
        sol = sp.solve(E[0] - E[2], lam)
        ok &= sol == [l0] and E.subs(lam, l0) == E0
    check('E12 线段 D1X 与平面 x=z 的交点 E 的坐标', ok)


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
