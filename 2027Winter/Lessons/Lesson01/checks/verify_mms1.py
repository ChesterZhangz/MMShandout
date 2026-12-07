#!/usr/bin/env python3
"""第一课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（穷举、旋转群作用、精确符号展开），再与讲义答案比较；
不复用讲义解答中的推导结论。运行：python3 checks/verify_mms1.py
"""
import itertools as it
import sys
from fractions import Fraction as Fr
from math import comb, factorial

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x, y = sp.symbols('x y', positive=True)


# ---------------------------------------------------------------- E01 正方体两色涂面（旋转视为相同）
def e01():
    # 面编号：0 上(+z) 1 下(-z) 2 前(+x) 3 后(-x) 4 右(+y) 5 左(-y)，以法向量表示
    normals = [(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]
    rots = []
    for perm in it.permutations(range(3)):
        for signs in it.product([1, -1], repeat=3):
            M = np.zeros((3, 3), int)
            for i, j in enumerate(perm):
                M[i, j] = signs[i]
            if round(np.linalg.det(M)) == 1:
                rots.append(M)
    assert len(rots) == 24
    actions = []
    for M in rots:
        actions.append(tuple(normals.index(tuple(int(v) for v in M @ np.array(n))) for n in normals))
    seen, orbits = set(), 0
    for col in it.product([0, 1], repeat=6):
        if len(set(col)) < 2 or col in seen:
            continue
        orbits += 1
        for a in actions:
            img = [None] * 6
            for f in range(6):
                img[a[f]] = col[f]
            seen.add(tuple(img))
    check('E01 正方体两色涂面方案数 = 8', orbits == 8, str(orbits))


# ---------------------------------------------------------------- E02 三次变换使三角形回到原位
def e02():
    def rot(t):
        t = np.radians(t)
        return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])

    def refl(v):
        v = np.array(v, float)
        v /= np.linalg.norm(v)
        return 2 * np.outer(v, v) - np.eye(2)

    A, B, C = (0, 2), (-3 ** .5, -1), (3 ** .5, -1)
    T = [rot(120), rot(240), refl(A), refl(B), refl(C)]
    P = np.array([A, B, C], float).T
    n = sum(1 for a, b, c in it.product(T, repeat=3) if np.allclose(c @ b @ a @ P, P))
    check('E02 回到原位的变换方式 = 20（选 C）', n == 20, str(n))


# ---------------------------------------------------------------- E03 1..10 的排列，a_n < a_{n+1}+3
def e03():
    def brute(n):
        return sum(1 for p in it.permutations(range(1, n + 1)) if all(p[i] < p[i + 1] + 3 for i in range(n - 1)))

    # 状态压缩动态规划：dp[mask][last]
    def dp(n):
        f = {}
        for v in range(1, n + 1):
            f[(1 << (v - 1), v)] = 1
        for _ in range(n - 1):
            g = {}
            for (mask, last), c in f.items():
                for v in range(1, n + 1):
                    if not mask >> (v - 1) & 1 and last < v + 3:
                        key = (mask | 1 << (v - 1), v)
                        g[key] = g.get(key, 0) + c
            f = g
        return sum(f.values())

    small = all(brute(n) == dp(n) for n in range(1, 8))
    check('E03 小规模穷举与动态规划一致', small)
    v = dp(10)
    check('E03 满足条件的数列个数 = 13122', v == 13122, str(v))


# ---------------------------------------------------------------- E04 课后服务选择方案
def e04():
    days = {1: '音乐 阅读 体育 编程', 2: '口语 阅读 编程 美术', 3: '手工 阅读 科技 体育',
            4: '口语 阅读 体育 编程', 5: '音乐 口语 美术 科技'}
    n = sum(1 for d in it.permutations(days, 3)
            if '阅读' in days[d[0]].split() and '体育' in days[d[1]].split() and '编程' in days[d[2]].split())
    check('E04 选择方案数 = 14', n == 14, str(n))


# ---------------------------------------------------------------- E05 3 行 2 列数表
def e05():
    n = sum(1 for p in it.permutations(range(1, 8), 6)
            if p[2] + p[3] == 5 and p[0] + p[1] != 5 and p[4] + p[5] != 5)
    check('E05 数表个数 = 384（选 C）', n == 384, str(n))


# ---------------------------------------------------------------- E06 学号两两之差不小于 5
def e06():
    n = sum(1 for s in it.combinations(range(1, 31), 3) if s[1] - s[0] >= 5 and s[2] - s[1] >= 5)
    check('E06 选择方法数 = 1540', n == 1540, str(n))
    # 推广公式 C(n-(m-1)(d-1), m) 的抽样检验
    ok = True
    for N in range(5, 14):
        for m in range(1, 4):
            for d in range(1, 5):
                b = sum(1 for s in it.combinations(range(1, N + 1), m) if all(s[i + 1] - s[i] >= d for i in range(m - 1)))
                k = N - (m - 1) * (d - 1)
                if b != (comb(k, m) if k >= m else 0):
                    ok = False
    check('E06 点评中的推广公式（N≤13 抽样）', ok)


# ---------------------------------------------------------------- E07 五人四岗位，甲乙不同岗
def e07():
    n = sum(1 for f in it.product(range(4), repeat=5) if len(set(f)) == 4 and f[0] != f[1])
    check('E07 参加方法数 = 216', n == 216, str(n))


# ---------------------------------------------------------------- E08 12 个名额分给 4 个班，1..5
def e08():
    n = sum(1 for v in it.product(range(1, 6), repeat=4) if sum(v) == 12)
    check('E08 分配方法数 = 85', n == 85, str(n))


# ---------------------------------------------------------------- E09 (3x+x^(-2/3))^n 的四个命题
def e09():
    def coeffs(n):
        return [comb(n, r) * 3 ** (n - r) for r in range(n + 1)]

    def expo(n, r):
        return Fr(n) - Fr(5 * r, 3)

    c8 = coeffs(8)
    rA = c8.index(max(c8))
    A_ok = (rA == 2 and c8.count(max(c8)) == 1 and expo(8, 2) == Fr(14, 3))
    # B：x>0 时 T2<=T3 的解集，采样比较
    T2 = lambda t: comb(9, 1) * 3 ** 8 * t ** float(expo(9, 1))
    T3 = lambda t: comb(9, 2) * 3 ** 7 * t ** float(expo(9, 2))
    bound = (4 / 3) ** 0.6
    B_ok = all((T2(t) <= T3(t) * (1 + 1e-12)) == (t <= bound * (1 + 1e-12))
               for t in np.concatenate([np.linspace(1e-3, 3, 3001), [bound]]))
    rC = [r for r in range(11) if expo(10, r) == 0]
    C_ok = (rC == [6] and comb(10, 6) * 3 ** 4 == comb(10, 4) * 3 ** 4)
    neg = sum(1 for r in range(28) if expo(27, r) < 0)
    D_false = (neg != 12)
    check('E09 A、B、C 正确，D 不正确（负指数项 11 项）', A_ok and B_ok and C_ok and D_false, f'neg={neg}')
    # 选项 A 的原印刷指数 14/8 与通项不符（订正依据）
    check('E09 n=8 时系数最大项的指数为 14/3', expo(8, rA) == Fr(14, 3))


# ---------------------------------------------------------------- E10 (x^2-x+2)^5 中 x^3 的系数
def e10():
    c = sp.Poly(sp.expand((x ** 2 - x + 2) ** 5), x).coeff_monomial(x ** 3)
    check('E10 x^3 的系数 = -200', c == -200, str(c))


# ---------------------------------------------------------------- E11 (x-1/x)^n，x^3 系数 -84
def e11():
    ns = []
    for n in range(1, 60):
        e = sp.expand((x - 1 / x) ** n)
        if sp.expand(e * x ** n).as_poly(x).coeff_monomial(x ** (n + 3)) == -84:
            ns.append(n)
    check('E11 x^3 系数为 -84 时 n 唯一，n = 9', ns == [9], str(ns))
    e = sp.expand((x - 1 / x) ** 9)
    terms = sp.Add.make_args(e)
    m = min(terms, key=lambda t: t.as_coeff_Mul()[0])
    check('E11 系数最小的项 = -126/x', sp.simplify(m + 126 / x) == 0, str(m))


# ---------------------------------------------------------------- E12 偶子集个数
def e12():
    M = range(1, 8)
    n = sum(1 for r in range(1, 8) for s in it.combinations(M, r) if sum(s) % 2 == 0)
    check('E12 偶子集个数 = 63', n == 63, str(n))


# ---------------------------------------------------------------- E13 有理项互不相邻的概率
def e13():
    t = sp.symbols('t', positive=True)
    e = sp.expand((t + 1 / sp.sqrt(t)) ** 7)
    terms = list(sp.Add.make_args(e))
    rational = [sp.Integer(1) * term.as_coeff_exponent(t)[1] == int(term.as_coeff_exponent(t)[1]) for term in terms]
    assert len(terms) == 8 and sum(rational) == 4
    good = total = 0
    for perm in it.permutations(range(8)):
        total += 1
        flags = [rational[i] for i in perm]
        if not any(flags[i] and flags[i + 1] for i in range(7)):
            good += 1
    p = Fr(good, total)
    check('E13 有理项互不相邻的概率 = 1/14', p == Fr(1, 14), str(p))


# ---------------------------------------------------------------- E14 满足条件的函数个数
def e14():
    n = 0
    for steps in it.product([1, -1], repeat=11):
        f = [1]
        for s in steps:
            f.append(f[-1] + s)
        a, b, c = f[0], f[5], f[11]
        if a != 0 and b != 0 and c != 0 and b * b == a * c:
            n += 1
    check('E14 函数个数 = 155', n == 155, str(n))


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14):
    fn()
bad = [n for n, ok in RESULTS if not ok]
print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
sys.exit(1 if bad else 0)
