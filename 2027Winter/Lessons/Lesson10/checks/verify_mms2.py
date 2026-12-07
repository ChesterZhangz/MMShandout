#!/usr/bin/env python3
"""第十课 MMS2（选择题与填空题的解题策略）例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、穷举、精确符号计算、区间算术），
再与讲义答案比较；不复用讲义解答中的推导结论。运行（在 2027Winter/ 下）：
    python3 Lessons/Lesson10/checks/verify_mms2.py
"""
import itertools
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []
RNG = np.random.default_rng(20261106)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01
def e01():
    # x>y>1：稠密采样（含靠近边界 y=1、x=y 与远离 (1,1) 的点），找出恒成立的选项
    xs = np.concatenate([1 + np.logspace(-6, 2, 400)])
    pts = []
    for x in xs:
        for r in np.linspace(1e-6, 1 - 1e-6, 200):
            pts.append((x, 1 + r * (x - 1)))
    P = np.array(pts)
    x, y = P[:, 0], P[:, 1]
    opts = {'A': x > y**2, 'B': x * y > x + y, 'C': x**2 > y, 'D': x + y > x * y}
    always = [k for k, v in opts.items() if np.all(v)]
    check('E01 恒成立的只有 C', always == ['C'], str(always))
    # 讲义所用反例
    ok = (3 > 2 > 1 and not 3 > 2**2 and not 3 + 2 > 6
          and 2 > Fr(6, 5) > 1 and not 2 * Fr(6, 5) > 2 + Fr(6, 5))
    check('E01 反例 (3,2) 否定 A、D，(2,6/5) 否定 B', ok)


# ---------------------------------------------------------------- E02
def e02():
    # 正方体棱长 1，A 为原点；C(1,1,0) 绕过原点、方向 (1,1,1) 的轴旋转（罗德里格斯公式）
    d = np.array([1.0, 1.0, 1.0]) / math.sqrt(3)
    C = np.array([1.0, 1.0, 0.0])
    ts = np.linspace(0, 2 * math.pi, 720001)
    P = (np.outer(np.cos(ts), C) + np.outer(np.sin(ts), np.cross(d, C))
         + np.outer(1 - np.cos(ts), d * d.dot(C)))
    tol = 1e-12
    octants = {tuple(np.sign(p).astype(int)) for p in P if np.all(np.abs(p) > 1e-9)}
    check('E02 轨迹只经过一个卦限（第一卦限）', octants == {(1, 1, 1)}, str(octants))
    check('E02 轨迹上各坐标都 ≥0，最大值 4/3',
          P.min() > -tol and abs(P.max() - 4 / 3) < 1e-9, f'min={P.min():.2e}, max={P.max():.6f}')
    # 坐标为零的点只有 C、D1、B1（精确：方程组 x+y+z=2, x^2+y^2+z^2=2 与 x=0 等联立）
    X, Y, Z = sp.symbols('X Y Z', real=True)
    zeros = set()
    for var in (X, Y, Z):
        sol = sp.solve([X + Y + Z - 2, X**2 + Y**2 + Z**2 - 2, var], [X, Y, Z], dict=True)
        zeros |= {(s[X], s[Y], s[Z]) for s in sol}
    check('E02 与坐标平面的公共点为 C、D1、B1', zeros == {(1, 1, 0), (0, 1, 1), (1, 0, 1)}, str(zeros))
    # 轨迹满足讲义中的方程组：|AP|^2=2，x+y+z=2
    check('E02 轨迹在球面 x²+y²+z²=2 与平面 x+y+z=2 上',
          np.allclose((P**2).sum(1), 2) and np.allclose(P.sum(1), 2))
    # 讲义图形：参数式与旋转一致
    t = ts[::997]
    Q = np.stack([2 / 3 + np.cos(t) / 3 - np.sin(t) / math.sqrt(3),
                  2 / 3 + np.cos(t) / 3 + np.sin(t) / math.sqrt(3),
                  2 / 3 - 2 * np.cos(t) / 3], 1)
    check('E02 图中参数方程即轨迹', np.allclose(Q, P[::997]))


# ---------------------------------------------------------------- E03
def e03():
    # 由题设推出的相容条件逐项检验：f(x+2)=-f(x)、f 偶 ⇒ f(4-x)=f(x)，且 f(3)=-f(1)=0
    opts = {'A': (-2, -3), 'B': (-2, 3), 'C': (-4, -3), 'D': (-4, 3)}
    xs = np.linspace(1.5, 2.5, 1001)
    good = []
    for k, (a, b) in opts.items():
        q = lambda t: t * t + a * t + b
        if np.allclose(q(xs), q(4 - xs)) and abs(q(3)) < 1e-12:
            good.append(k)
    check('E03 满足必要条件的只有 D', good == ['D'], str(good))

    # 充分性：构造周期为 4 的函数，[-1,1] 上 1-x^2，[1,3] 上 (x-2)^2-1，检验全部条件
    def F(t):
        r = (np.asarray(t) + 1) % 4 - 1          # 化到 [-1,3)
        return np.where(r <= 1, 1 - r * r, (r - 2)**2 - 1)
    T = np.linspace(-20, 20, 400001)
    ok = (np.allclose(F(-T), F(T)) and np.allclose(F(T) + F(T - 2), 0)
          and np.allclose(F(xs := np.linspace(1.5, 3, 1001)), xs**2 - 4 * xs + 3))
    check('E03 a=-4，b=3 时满足题设的函数存在', ok)


# ---------------------------------------------------------------- E04
def e04():
    opts = {'A': [2.8188, 1.0000, 0.3644, 0.2468], 'B': [0.7580, 1.0000, 1.3188, 1.7979],
            'C': [2.4132, 1.0000, 1.5885, 4.1116], 'D': [0.8664, 1.0000, 1.1188, 1.2240]}
    good = []
    for k, v in opts.items():
        dif = np.diff(v)
        if np.all(dif > 0) and np.all(np.diff(dif) > 0):
            good.append(k)
    check('E04 只有 B 递增且相邻差递增', good == ['B'], str(good))
    # B 可以实现：偶多项式 a+bx^2+cx^4+dx^6 插值，且 f''>0 对一切 x 成立（f' 严格增）
    x = sp.symbols('x', real=True)
    c = sp.symbols('c0:4')
    p = c[0] + c[1] * x**2 + c[2] * x**4 + c[3] * x**6
    vals = [sp.Rational(str(v)) for v in opts['B']]
    sol = sp.solve([p.subs(x, i + 1) - vals[i] for i in range(4)], c)
    q = p.subs(sol)
    u = sp.symbols('u', nonnegative=True)
    q2 = sp.expand(sp.diff(q, x, 2)).subs(x**2, u)          # f'' 是 u=x^2 的二次式
    poly = sp.Poly(q2, u)
    A2, B2, C2 = poly.all_coeffs()
    ok = A2 > 0 and C2 > 0 and B2**2 - 4 * A2 * C2 < 0
    check('E04 存在满足题设且取 B 中各值的六次偶多项式（f\'\'>0）', ok)


# ---------------------------------------------------------------- E05
def e05():
    fs = {'A': lambda t: t + np.sin(np.pi * t), 'B': lambda t: t - np.sin(np.pi * t),
          'C': lambda t: -t + np.sin(np.pi * t), 'D': lambda t: t * np.sin(np.pi * t)}
    xs = np.linspace(-1.15, 1.15, 2301)
    ok_list = []
    for k, f in fs.items():
        odd = np.allclose(f(-xs), -f(xs))
        up_at_0 = (f(1e-4) - f(-1e-4)) > 0
        neg_at_1 = f(1.0) < 0
        if odd and up_at_0 and neg_at_1:
            ok_list.append(k)
    check('E05 与图像特征相符的只有 C', ok_list == ['C'], str(ok_list))
    # 图中曲线的数据：零点 ±0.7365，极大值约 0.551
    f = fs['C']
    lo, hi = 0.6, 0.9
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    xm = math.acos(1 / math.pi) / math.pi
    check('E05 图中零点 0.7365、极大值 0.551', abs(lo - 0.7365) < 1e-4 and abs(f(xm) - 0.5511) < 1e-4)


# ---------------------------------------------------------------- E06
def e06():
    t = math.log(0.1) / math.log(0.88)
    near = min([14, 18, 20, 24], key=lambda c: abs(c - t))
    check('E06 t≈18.01，最接近 18', near == 18 and 18 < t < 19, f't={t:.4f}')
    q = Fr(88, 100)
    p2, p4, p8, p16 = q**2, q**4, q**8, q**16
    ok = (p2 == Fr(7744, 10000) and Fr(5996, 10000) < p4 < Fr(5997, 10000)
          and Fr(3595, 10000) < p8 < Fr(3597, 10000) and Fr(1292, 10000) < p16 < Fr(1294, 10000)
          and Fr(1292, 10000) * p2 > Fr(1, 10) and Fr(1294, 10000) * p2 * q < Fr(882, 10000)
          and q**18 > Fr(1, 10) > q**19)
    check('E06 逐次平方的各个界成立', ok)
    l2, l11 = math.log10(2), math.log10(11)
    den = 2 - 3 * l2 - l11
    ok = (0.30102 < l2 < 0.30103 and 1.04139 < l11 < 1.04140 and 0.05551 < den < 0.05555
          and 18.00 < 1 / 0.05555 and 1 / 0.05551 < 18.02)
    check('E06 常用对数的误差界', ok)
    naive = math.log(10) / 0.12
    check('E06 一阶近似给出约 19.2，最接近 20', abs(naive - 19.19) < 0.01
          and min([14, 18, 20, 24], key=lambda c: abs(c - naive)) == 20)


# ---------------------------------------------------------------- E07
def e07():
    ints = [k for k in range(0, 7) if abs(math.sin(2 * k)) > math.cos(k)]
    check('E07 [0,2π] 内的整数解为 1～5，k=5', ints == [1, 2, 3, 4, 5], str(ints))
    xs = np.linspace(0, 2 * math.pi, 2000001)
    S = np.abs(np.sin(2 * xs)) > np.cos(xs)
    pred = (xs > math.pi / 6) & (xs < 11 * math.pi / 6)
    mask = (np.abs(xs - math.pi / 2) > 1e-4) & (np.abs(xs - 3 * math.pi / 2) > 1e-4) \
        & (np.abs(xs - math.pi / 6) > 1e-5) & (np.abs(xs - 11 * math.pi / 6) > 1e-5)
    ok = np.all(S[mask] == pred[mask]) and not (abs(math.sin(math.pi)) > math.cos(math.pi / 2) + 1e-15)
    check('E07 解集为 (π/6,11π/6) 去掉 π/2、3π/2', ok)
    check('E07 π 的界确定端点位置', 0.52 < 3.14 / 6 and 3.15 / 6 < 0.53 and 5.75 < 11 * 3.14 / 6
          and 11 * 3.15 / 6 < 5.78 and math.pi < 36 / 11)


# ---------------------------------------------------------------- E08 K 数列
def is_K(a, N=400):
    S = 0
    for n in range(1, N):
        S += a(n)
        if not S < a(n + 1):
            return False
    return True


def e08():
    # ① 等差数列：对网格上的首项与公差，均不是 K 数列（并按讲义的 n 检验）
    ok1 = True
    for a1 in [Fr(k, 4) for k in range(-40, 41)]:
        for d in [Fr(k, 4) for k in range(-20, 21)]:
            a = lambda n, a1=a1, d=d: a1 + (n - 1) * d
            ok1 &= not is_K(a)
            if d <= 0:
                n = 1
            elif a1 >= 0:
                n = 3
            else:
                n = math.ceil(3 + 2 * abs(a1) / d)
            Sn = sum(a(k) for k in range(1, n + 1))
            ok1 &= Sn >= a(n + 1)
    # ② 等比数列（a1>0）：K ⇔ q≥2
    ok2 = True
    for a1 in (Fr(1, 3), Fr(1), Fr(5)):
        for q in [Fr(k, 20) for k in range(-60, 81)]:
            a = lambda n, a1=a1, q=q: a1 * q ** (n - 1)
            ok2 &= is_K(a, 200) == (q >= 2)
    # 点评：q=3/2，a1=1 时 S_2=5/2>9/4=a_3
    ok3 = 1 + Fr(3, 2) == Fr(5, 2) and Fr(9, 4) < Fr(5, 2)
    check('E08 ①假（无等差 K 数列），②真（K ⇔ q≥2），选 C', ok1 and ok2 and ok3)


def e09():
    # p：f=1（D=R）条件不出现；f=x（D=[-1,2]）满足条件，二者都不是奇函数
    R = np.linspace(-5, 5, 1001)
    vacuous = not any(abs(1 + 1) < 1e-12 for _ in R)          # f=1：f(x1)+f(x2)=2，条件不出现
    check('E09 p 的反例：f=1 使条件不出现，且 f(-1)≠-f(1)', vacuous and 1 != -1)
    D = np.linspace(-1, 2, 301)
    f = lambda t: t
    cond_ok = all(abs(u + v) < 1e-12 for u in D for v in D if abs(f(u) + f(v)) < 1e-12)
    sym = all(np.any(np.abs(D + u) < 1e-12) for u in D)
    check('E09 p 的反例：f=x，D=[-1,2] 满足条件但定义域不对称', cond_ok and not sym)
    # q：在小的有限定义域上穷举所有函数，条件成立时 f 不减（增函数）
    dom = [-1, 0, 1, 2]
    ok = True
    strict_needed = False
    for vals in itertools.product(range(3), repeat=len(dom)):
        f = dict(zip(dom, vals))
        hyp = all((f[u] < f[v]) <= (u < v) for u in dom for v in dom)
        if hyp:
            ok &= all(f[u] <= f[v] for u in dom for v in dom if u < v)
            if any(f[u] == f[v] for u in dom for v in dom if u < v):
                strict_needed = True
    check('E09 q 为真：条件推出增函数；不能推出严格增（选 C）', ok and strict_needed)


# ---------------------------------------------------------------- E10
def e10():
    # ①：随机等差数列 a、b，c_n=a_n-b_n 不可能连续三项交错变号
    bad = 0
    for _ in range(200000):
        c1, d = RNG.normal(size=2) * RNG.choice([1, 10, 100])
        c = c1 + d * np.arange(3)
        if c[0] * c[1] < 0 and c[1] * c[2] < 0:
            bad += 1
    check('E10 ① 等差数列之差不能交错变号', bad == 0)
    # ②：随机等比数列，按公比符号构造 b_n，检验 n=1..40
    ok = True
    for _ in range(2000):
        a1 = RNG.choice([-1, 1]) * RNG.uniform(0.1, 3)
        q = RNG.choice([-1, 1]) * RNG.uniform(0.2, 1.8)
        n = np.arange(1, 42)
        a = a1 * q**(n - 1)
        b = -a if q < 0 else 2 * a1 * (-q)**(n - 1)
        cn = a - b
        ok &= bool(np.all(cn[:-1] * cn[1:] < 0))
    check('E10 ② 构造的等比数列 b_n 满足要求（选 C）', ok)
    # q>0 时 b_n=-a_n 不满足
    a = 2.0 * 1.5**np.arange(10)
    check('E10 q>0 时 b_n=-a_n 不交错', not np.all((2 * a)[:-1] * (2 * a)[1:] < 0))


# ---------------------------------------------------------------- E11 B=2A 求 c
def e11():
    # 由三边构造三角形，检验 B=2A；在 c∈(b-a, a+b) 上扫描
    a, b = 3.0, 2 * math.sqrt(6)
    def ang(x, y, z):  # 边 x 所对的角
        return math.acos((y * y + z * z - x * x) / (2 * y * z))
    cs = np.linspace(b - a + 1e-6, a + b - 1e-6, 2000001)
    A = np.arccos((b * b + cs * cs - a * a) / (2 * b * cs))
    B = np.arccos((a * a + cs * cs - b * b) / (2 * a * cs))
    g = B - 2 * A
    roots = cs[np.where(np.diff(np.sign(g)) != 0)[0]]
    ok = len(roots) == 1 and abs(roots[0] - 5) < 1e-4
    # c=3 为增解：cosA 相同但 B=π-2A
    A3, B3 = ang(a, b, 3), ang(b, a, 3)
    ok &= abs(math.cos(A3) - math.sqrt(6) / 3) < 1e-12 and abs(B3 - (math.pi - 2 * A3)) < 1e-12
    # 解法二：c=3(3-4sin^2A)，sin^2A=1/3
    ok &= abs(3 * (3 - 4 * Fr(1, 3)) - 5) == 0
    check('E11 c=5（c=3 满足 cosA=√6/3 而 B=π-2A，为增解）', ok, str(roots[:3]))


# ---------------------------------------------------------------- E12 夹角为钝角
def e12():
    # 精确判定：θ 为钝角 ⇔ a·b<0 且 a、b 不共线（共线且 a·b<0 时 θ=π）
    good = []
    for lam in [Fr(k, 100) for k in range(-600, 601)]:
        dot = lam + 4 * lam
        cross = 1 * 4 - lam * lam
        if dot < 0 and cross != 0:
            good.append(lam)
    ok = min(good) == -6 and max(good) == Fr(-1, 100) and Fr(-2) not in good
    ok &= Fr(-199, 100) in good and Fr(-201, 100) in good and all(x < 0 for x in good)
    # 数值复核 λ=-2 时 b=-2a（反向），λ=-1 时夹角在 (π/2,π)
    a = np.array([1.0, -1.0]); b = np.array([-1.0, 4.0])
    th = math.acos(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
    ok &= math.pi / 2 < th < math.pi
    check('E12 λ∈(-∞,-2)∪(-2,0)（λ=-2 时反向）', ok)


# ---------------------------------------------------------------- E13
def e13():
    x, y, k = sp.symbols('x y k', real=True)
    hyp = x**2 - y**2 / 4 - 1
    lines = []
    # 斜率不存在：x=1
    sols = sp.solve(hyp.subs(x, 1), y)
    if len(set(sols)) == 1:
        lines.append('x=1')
    # 斜率存在：y=k(x-1)+1，二次项系数为零或判别式为零
    eq = sp.expand(hyp.subs(y, k * (x - 1) + 1) * 4)
    P = sp.Poly(eq, x)
    lead, mid, const = P.all_coeffs()
    for kv in sp.solve(lead, k):
        r = sp.solve(eq.subs(k, kv), x)
        if len(r) == 1:
            lines.append(f'k={kv}')
    disc = sp.factor(mid**2 - 4 * lead * const)
    for kv in sp.solve(disc, k):
        if lead.subs(k, kv) != 0:
            lines.append(f'k={kv}')
    check('E13 共 4 条直线', len(lines) == 4, str(lines))
    T = (sp.Rational(5, 3), sp.Rational(8, 3))
    check('E13 切点 T(5/3,8/3) 在双曲线上', hyp.subs({x: T[0], y: T[1]}) == 0)
    # 数值复核：对稠密的 k 统计公共点个数为 1 的 k
    cnt = 0
    for kv in np.linspace(-6, 6, 120001):
        c2, c1, c0 = 4 - kv**2, -2 * kv * (1 - kv), -(1 - kv)**2 - 4
        if abs(c2) < 1e-12:
            cnt += 1
        elif abs(c1**2 - 4 * c2 * c0) < 1e-6:
            cnt += 1
    check('E13 稠密 k 中只有 k=±2、5/2 给出一个公共点', cnt == 3, f'cnt={cnt}')


# ---------------------------------------------------------------- E14
def e14():
    good = []
    for i in range(-300, 301):
        a = Fr(i, 100)
        S = [Fr(1, 2)**n + a for n in range(1, 8)]
        terms = [S[0]] + [S[n] - S[n - 1] for n in range(1, 7)]
        if all(t != 0 for t in terms) and len({terms[n + 1] / terms[n] for n in range(6)}) == 1:
            good.append(a)
    check('E14 只有 a=-1 使 {a_n} 为等比数列', good == [-1], str(good))


# ---------------------------------------------------------------- E15
def e15():
    X = sp.symbols('X', real=True)
    A = sp.solveset(X**2 - 3 * X - 4 <= 0, X, sp.S.Reals)
    good = []
    grid = [sp.Rational(i, 140) for i in range(-420, 701)] + [sp.Rational(18, 7), -1, 2]
    for a in grid:
        B = sp.solveset(X**2 - 2 * a * X + a + 2 <= 0, X, sp.S.Reals)
        if B.is_subset(A):
            good.append(a)
    lo, hi = min(good), max(good)
    contiguous = all((lo <= a <= hi) == (a in good) for a in grid)
    check('E15 A∩B=B ⇔ a∈[-1,18/7]', lo == -1 and hi == sp.Rational(18, 7) and contiguous, f'[{lo},{hi}]')
    # 错误解答只得到 a=-1 或 2≤a≤18/7：空集情形为 (-1,2)
    empty = [a for a in grid if sp.solveset(X**2 - 2 * a * X + a + 2 <= 0, X, sp.S.Reals) == sp.S.EmptySet]
    check('E15 B=∅ ⇔ -1<a<2', all(-1 < a < 2 for a in empty) and sp.Rational(1, 2) in empty
          and -1 not in empty and 2 not in empty)


def main():
    for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, e15):
        f()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} PASS')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
