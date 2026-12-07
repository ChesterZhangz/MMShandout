#!/usr/bin/env python3
"""第一课 MMS2 例题答案的独立验算。

每个检查从题目条件出发（枚举、稠密采样、精确计算），再与讲义答案比较。
运行：python3 checks/verify_mms2.py
"""
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01
def e01():
    sols = []
    for k in range(-2000, 2001):
        a = Fr(k, 100)
        A = [Fr(2), abs(a + 1), a + 3]
        if len(set(A)) == 3 and 1 in A:
            sols.append(a)
    check('E01 a=0', sols == [0], str(sols))


# ---------------------------------------------------------------- E02
def e02():
    xs = np.concatenate([np.linspace(-10, 10, 20001), [math.pi / 2, -math.pi / 2]])
    M = 3 * np.sin(xs)
    M[-2:] = [3.0, -3.0]                       # sin(±π/2)=±1 精确取值
    ok = True
    for a in np.round(np.arange(-2, 6.0001, 0.01), 6):
        sub = bool(np.all(np.abs(M) < a))
        if sub != (a > 3):
            ok = False; print('  E02 mismatch a =', a)
    check('E02 a∈(3,+∞)', ok)


# ---------------------------------------------------------------- E03
def e03():
    def inA(v):
        return v != 2 and 2 / (v - 2) >= 1
    xs = np.linspace(-10, 10, 40001)
    Ax = np.array([v for v in xs if inA(v)])
    ok = True
    for a in np.round(np.arange(0, 9.0001, 0.01), 6):
        if min(abs(a - 4), abs(a - 5)) < 0.006:
            continue
        B = np.log(Ax) / np.log(0.5) + a
        sub = all(inA(b) for b in B)
        if sub != (4 < a <= 5):
            ok = False; print('  E03 mismatch a =', a)
    # 端点：a=4 时 x=4 给出 y=2∉A；a=5 时 B=[3,4)
    e4 = not inA(math.log(4, 0.5) + 4 + 0.0)
    xs5 = np.linspace(2 + 1e-9, 4, 20001)
    B5 = np.log(xs5) / np.log(0.5) + 5
    e5 = all(inA(b) for b in B5) and abs(B5.min() - 3) < 1e-12
    check('E03 a∈(4,5]', ok and e4 and e5)


# ---------------------------------------------------------------- E04
def e04():
    # B=[m+1,2m-1)（左闭右开）；A 由 sympy 解不等式得到，包含与交集由 sympy 精确判断
    X = sp.symbols('X', real=True)
    A = sp.solveset(X**2 - 3 * X - 10 <= 0, X, sp.S.Reals)
    ok1 = ok2 = True
    for k in range(-600, 901, 5):
        m = sp.Rational(k, 100)
        B = sp.Interval.Ropen(m + 1, 2 * m - 1)
        sub = bool(B.is_subset(A))
        disj = B.intersect(A) == sp.S.EmptySet
        if sub != (m <= 3):
            ok1 = False; print('  E04(1) mismatch m =', m)
        if disj != (m <= 2 or m > 4):
            ok2 = False; print('  E04(2) mismatch m =', m)
    # 端点：m=2 时 B=[3,3)=∅；m=3 时 B=[4,5)⊆A；m=4 时 5∈A∩B
    edges = (sp.Interval.Ropen(3, 3) == sp.S.EmptySet and sp.Interval.Ropen(4, 5).is_subset(A)
             and sp.Interval.Ropen(5, 7).intersect(A) == sp.FiniteSet(5))
    check('E04(1) A∪B=A ⇔ m≤3', ok1)
    check('E04(2) A∩B=∅ ⇔ m≤2 或 m>4（m=2 时 B 为空集，m=4 时 5∈A∩B）', ok2 and edges)


# ---------------------------------------------------------------- E05
def e05():
    rng = np.random.default_rng(3)
    pts = rng.uniform(-5, 5, (20000, 2))
    pts = np.vstack([pts, np.column_stack([np.linspace(-3, 3, 61)] * 2)])   # 含 a=b
    a, b = pts[:, 0], pts[:, 1]
    P = a > b
    with np.errstate(invalid='ignore', divide='ignore'):
        conds = {
            'A': np.where(a - b > 0, np.log(np.where(a - b > 0, a - b, 1)) > 0, False),
            'B': 2.0**a > 2.0**b,
            'C': 0.5 ** (a - b) <= 1,
            'D': a**3 > b**3,
        }
    res = []
    for k, Q in conds.items():
        nec = not np.any(P & ~Q)          # a>b ⇒ q
        suf = not np.any(Q & ~P)          # q ⇒ a>b
        if nec and not suf:
            res.append(k)
    check('E05 必要非充分条件为 C', res == ['C'], str(res))


# ---------------------------------------------------------------- E06
def e06():
    xs = np.linspace(1e-6, 10, 200001)
    alpha = 2**xs + np.log2(xs) <= 2 + 1e-12
    ok = True
    for m in np.round(np.arange(-2, 4.0001, 0.01), 6):
        if abs(m - 1) < 0.006:
            continue
        suff = bool(np.all(xs[alpha] < m))
        if suff != (m > 1):
            ok = False; print('  E06 mismatch m =', m)
    edge = (2**1 + math.log2(1) <= 2) and not (1 < 1)      # m=1 时 x=1 满足 α 不满足 β
    check('E06 m∈(1,+∞)', ok and edge)


# ---------------------------------------------------------------- E07
def e07():
    # 2023学年上海中学高三期中·T17：α：x<3m-1 或 x>-m；β：x<2 或 x≥4（集合比较用精确有理数格点）
    xs = [Fr(k, 40) for k in range(-40 * 40, 40 * 40 + 1)]
    inB = lambda x: x < 2 or x >= 4
    ok1 = ok2 = True
    for k in range(-1000, 1001):
        m = Fr(k, 100)
        inA = lambda x: x < 3 * m - 1 or x > -m
        eps = Fr(1, 10**6)
        pts = xs + [-m, -m + eps, 3 * m - 1, 3 * m - 1 - eps, Fr(2), Fr(4), 4 - eps]
        suff = all(inB(x) for x in pts if inA(x))         # α ⇒ β
        nec = all(inA(x) for x in pts if inB(x))          # β ⇒ α
        if suff != (m <= -4):
            ok1 = False; print('  E07(1) mismatch m =', m)
        if nec != (m > Fr(1, 4)):
            ok2 = False; print('  E07(2) mismatch m =', m)
    # 端点：m=-4 时 α 的右分支 (4,+∞)⊆[4,+∞)；m=1/4 时 -1/4∈β 而 -1/4∉α
    m = Fr(-4)
    e1 = all(inB(x) for x in xs if (x < 3 * m - 1 or x > -m)) and inB(Fr(4))
    m = Fr(1, 4)
    e2 = inB(Fr(-1, 4)) and not (Fr(-1, 4) < 3 * m - 1 or Fr(-1, 4) > -m)
    check('E07(1) α⇒β ⇔ m≤-4', ok1 and e1)
    check('E07(2) β⇒α ⇔ m>1/4', ok2 and e2)


# ---------------------------------------------------------------- E08
def e08():
    xs = np.linspace(-50, 50, 100001)
    # (1) ∀a ∃x x^2+ax+1≤0：a=0 时无 x，原命题假；且 |a|≥2 时确有 x（取 x=-a/2）
    t1 = (not np.any(xs**2 + 1 <= 0)) and all((-a / 2)**2 + a * (-a / 2) + 1 <= 0 for a in (2, -2, 3, -7))
    # (2) ∃a ∀x∈[0,1] |x^2-a|≤1/2：a=1/2 满足；网格上搜索满足条件的 a 恰为 1/2
    x01 = np.linspace(0, 1, 10001)
    t2 = np.all(np.abs(x01**2 - 0.5) <= 0.5 + 1e-12)
    good = [a for a in np.round(np.arange(-1, 2.0001, 0.001), 6) if np.all(np.abs(x01**2 - a) <= 0.5 + 1e-12)]
    t2b = len(good) == 1 and abs(good[0] - 0.5) < 1e-9
    # (3) ∀x ∃y x+y>0 且 xy<0：x=0 时不存在 y；x≠0 时存在（与讲义点评中的构造一致）
    ys = np.linspace(-100, 100, 200001)
    t3 = not np.any((0 + ys > 0) & (0 * ys < 0))
    t3b = all((x + y > 0 and x * y < 0) for x in (0.3, 5, -0.2, -4) for y in ([-x / 2] if x > 0 else [1 - x]))
    check('E08 (1)假 (2)真 (3)假，否定中“且”改为“或”', t1 and t2 and t2b and t3 and t3b)


# ---------------------------------------------------------------- E09
def e09():
    # 2022青浦二模·T10：“存在整数 x，(kx-k²-1)(x-2)<0”为假
    ints = range(-400, 401)
    lo, hi = (3 - math.sqrt(5)) / 2, (3 + math.sqrt(5)) / 2
    ok = True
    for k in np.round(np.arange(-5, 5.0001, 0.005), 6):
        if min(abs(k - lo), abs(k - hi)) < 0.003:
            continue
        false_ = not any((k * x - k * k - 1) * (x - 2) < 0 for x in ints)
        if false_ != (lo <= k <= hi):
            ok = False; print('  E09 mismatch k =', k)
    # 端点精确：k+1/k=3 时 x=3 处取等号，不等式 <0 无整数解
    k = sp.Rational(3, 2) + sp.sqrt(5) / 2
    e1 = sp.simplify(k + 1 / k - 3) == 0
    xx = sp.symbols('x')
    e2 = sp.expand((k * xx - k**2 - 1) * (xx - 2) - (k * xx**2 - (k + 1)**2 * xx + 2 * (k**2 + 1))) == 0
    kk = sp.symbols('k')
    e3 = sp.expand((kk + 1)**4 - 8 * kk * (kk**2 + 1) - (kk - 1)**4) == 0   # 点评：Δ=(k-1)^4
    check('E09 k∈[(3-√5)/2,(3+√5)/2]', ok and e1 and e2 and e3)


# ---------------------------------------------------------------- E10
def e10():
    xs = np.linspace(-20, 20, 400001)
    u = np.abs(xs - 2) + np.abs(xs - 3)
    ok = True
    for a in np.round(np.arange(-3, 3.0001, 0.01), 6):
        if min(abs(a + 1), abs(a - 0.5)) < 0.006:
            continue
        cond = bool(np.all(u >= 2 * a * a + a))
        if cond != (-1 <= a <= 0.5):
            ok = False; print('  E10 mismatch a =', a)
    edge = all(2 * Fr(v) ** 2 + Fr(v) == 1 for v in (Fr(-1), Fr(1, 2))) and abs(u.min() - 1) < 1e-12
    check('E10 a∈[-1,1/2]', ok and edge)


# ---------------------------------------------------------------- E11
def e11():
    # 2023学年上海中学高三期中·T8：∃x1∈[1,3] ∀x2∈[-1,1]，(x1²+4)/x1 ≥ 2x2+3+a
    x1 = np.linspace(1, 3, 2001)
    x2 = np.linspace(-1, 1, 2001)
    g = (x1**2 + 4) / x1
    ok = True
    for a in np.round(np.arange(-4, 3.0001, 0.01), 6):
        if abs(a) < 0.006:
            continue
        rhs_max = (2 * x2 + 3 + a).max()
        cond = bool(np.any(g >= rhs_max - 1e-12))
        if cond != (a <= 0):
            ok = False; print('  E11 mismatch a =', a)
    edge = abs(g.max() - 5) < 1e-12 and abs(g[0] - 5) < 1e-12 and abs(g[-1] - Fr(13, 3)) < 1e-9 and abs(g.min() - 4) < 1e-6
    # 点评：外层改为“任意 x1”时 a≤-1
    alt = all(bool(np.all(g >= (2 * x2 + 3 + a).max() - 1e-12)) == (a <= -1)
              for a in np.round(np.arange(-3, 1.0001, 0.01), 6) if abs(a + 1) > 0.006)
    check('E11 a∈(-∞,0]', ok and edge and alt)


# ---------------------------------------------------------------- E12
def e12():
    xs = np.linspace(0, 1, 200001)[1:-1]          # 开区间 (0,1)
    ok1 = ok2 = True
    for a in np.round(np.arange(-3, 3.0001, 0.005), 6):
        if min(abs(a), abs(a - 1.5)) < 0.003:
            continue
        v = 4.0**xs - a * 2.0**xs - 1
        if bool(np.all(v >= 0)) != (a <= 0):
            ok1 = False; print('  E12(1) mismatch a =', a)
        if bool(np.any(v >= 0)) != (a < 1.5):
            ok2 = False; print('  E12(2) mismatch a =', a)
    # 端点精确：a=0 时 4^x-1>0 对 x>0 成立；a=3/2 时 t^2-1.5t-1=(t-2)(t+1/2)<0 对 t∈(1,2)
    t = sp.symbols('t', positive=True)
    e1 = sp.solve_univariate_inequality(t**2 - 1 >= 0, t, relational=False).contains(sp.Rational(3, 2))
    e2 = sp.factor(t**2 - sp.Rational(3, 2) * t - 1) == sp.factor((t - 2) * (t + sp.Rational(1, 2)))
    # 解法二：φ(1)=-a≥0 ⇔ a≤0，φ(2)=3-2a>0 ⇔ a<3/2；h(t)=t-1/t 值域 (0,3/2)
    h = lambda u: u - 1 / u
    e3 = h(1) == 0 and h(2) == 1.5
    check('E12(1) 恒成立 ⇔ a≤0', ok1 and e1)
    check('E12(2) 有解 ⇔ a<3/2', ok2 and e2 and e3)


# ---------------------------------------------------------------- E13
def e13():
    # 2024松江一模·T10：∀x0∈[0,π/4] ∃x1,x2∈[-1,3]，f(x1)≤g(x0)≤f(x2)
    x0 = np.linspace(0, math.pi / 4, 4001)
    G = 2 * np.sin(2 * x0 + math.pi / 3)
    xs = np.linspace(-1, 3, 4001)
    ok = True
    for m in np.round(np.arange(-12, 12.0001, 0.01), 6):
        if min(abs(m + 7), abs(m - 8)) < 0.006:
            continue
        F = -xs**2 + 6 * xs + m
        cond = bool(np.all((F.min() <= G + 1e-12) & (G <= F.max() + 1e-12)))
        if cond != (-7 <= m <= 8):
            ok = False; print('  E13 mismatch m =', m)
    edge = abs(G.min() - 1) < 1e-9 and abs(G.max() - 2) < 1e-6
    Fm = -xs**2 + 6 * xs
    edge = edge and abs(Fm.min() + 7) < 1e-12 and abs(Fm.max() - 9) < 1e-12
    # 点评：“存在 x1，对任意 x0，f(x1)≤g(x0)”⇔ min f ≤ min g ⇔ m≤8
    alt = all(bool(np.any(np.all((Fm + m)[:, None] <= G[None, ::40] + 1e-12, axis=1))) == (m <= 8)
              for m in np.round(np.arange(-2, 14.0001, 0.05), 6) if abs(m - 8) > 0.02)
    check('E13 m∈[-7,8]', ok and edge and alt)


# ---------------------------------------------------------------- 第二种解法的验算
def methods():
    # E02 解法二：|y| 在 [-3,3] 上的最大值 3 能取到，∀y |y|<a ⇔ a>3
    ys = np.linspace(-3, 3, 6001)
    ok = all(bool(np.all(np.abs(ys) < a)) == (a > 3) for a in np.round(np.arange(0, 6.0001, 0.01), 6))
    check('E02 解法二：∀y∈[-3,3]，|y|<a ⇔ a>3', ok)
    # E03 解法二：2+log2 x 在 (2,4] 上的值域 (3,4]（最大值 4 取到），4+log2 x 的值域 (5,6]（5 取不到）
    xs = np.linspace(2, 4, 200001)[1:]
    h1, h2 = 2 + np.log2(xs), 4 + np.log2(xs)
    rng_ok = abs(h1.max() - 4) < 1e-12 and h1.min() > 3 and abs(h2.max() - 6) < 1e-12 and h2.min() > 5
    ok = True
    for a in np.round(np.arange(3, 7.0001, 0.01), 6):
        if min(abs(a - 4), abs(a - 5)) < 0.006:
            continue
        cond = bool(np.all(a > h1) and np.all(a <= h2))
        if cond != (4 < a <= 5):
            ok = False
    edge = (not (4 > 4)) and (5 <= 5)          # a=4：x=4 时 a>2+log2 4=4 不成立；a=5：5≤4+log2 x 对 x>2 成立
    check('E03 解法二：a>2+log2x 且 a≤4+log2x 恒成立 ⇔ a∈(4,5]', rng_ok and ok and edge)
    # E04(2) 解法二：m>2 时 [m+1,2m-1) 与 [-2,5] 有公共点 ⇔ m+1≤5 且 2m-1>-2 ⇔ 2<m≤4
    X = sp.symbols('X', real=True)
    A = sp.Interval(-2, 5)
    ok = True
    for k in range(201, 901, 3):
        m = sp.Rational(k, 100)
        meet = sp.Interval.Ropen(m + 1, 2 * m - 1).intersect(A) != sp.S.EmptySet
        if meet != (m + 1 <= 5 and 2 * m - 1 > -2) or meet != (m <= 4):
            ok = False
    check('E04(2) 解法二：m>2 时 A∩B≠∅ ⇔ 2<m≤4', ok)
    # E06 解法二：2^x≤2-log2 x ⇔ 0<x≤1；x≤1 时 2^x≤2≤2-log2x，x>1 时 2^x>2>2-log2x
    xs = np.linspace(1e-4, 8, 160001)
    lhs, rhs = 2**xs, 2 - np.log2(xs)
    ok = bool(np.all((lhs <= rhs + 1e-12) == (xs <= 1 + 1e-12)))
    ok = ok and bool(np.all(lhs[xs <= 1] <= 2 + 1e-12)) and bool(np.all(rhs[xs <= 1] >= 2 - 1e-12))
    ok = ok and bool(np.all(lhs[xs > 1] > 2)) and bool(np.all(rhs[xs > 1] < 2))
    check('E06 解法二：两图像交于 (1,2)，α ⇔ 0<x≤1', ok)
    # E08(2) 解法二：max(x^2-1/2)=1/2=min(x^2+1/2)，a 唯一为 1/2（由 e08 的网格搜索另行验证）
    x01 = np.linspace(0, 1, 10001)
    check('E08(2) 解法二：x²-1/2 的最大值与 x²+1/2 的最小值都为 1/2', abs((x01**2 - .5).max() - .5) < 1e-12 and abs((x01**2 + .5).min() - .5) < 1e-12)
    # E10 解法二：|x-2|+|x-3|=1 ⇔ 2≤x≤3
    xs = np.linspace(-10, 10, 200001)
    u = np.abs(xs - 2) + np.abs(xs - 3)
    check('E10 解法二：三角不等式取等 ⇔ 2≤x≤3', bool(np.all((np.abs(u - 1) < 1e-9) == ((xs >= 2 - 1e-12) & (xs <= 3 + 1e-12)))))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
