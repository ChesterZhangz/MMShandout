#!/usr/bin/env python3
"""第一课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发（穷举、精确符号展开），再与讲义答案比较；
不复用讲义解答中的推导结论。运行：python3 checks/verify_mms2.py
"""
import itertools as it
import sys
from math import comb, factorial

import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x, y = sp.symbols('x y')


def P(n, m):
    return factorial(n) // factorial(n - m) if 0 <= m <= n else 0


def C(n, m):
    return comb(n, m) if 0 <= m <= n else 0


# ---------------------------------------------------------------- E01 选课方案
def e01():
    days = {1: '演讲 绘画 舞蹈 足球', 2: '编程 绘画 舞蹈 足球', 3: '编程 书法 舞蹈 足球',
            4: '书法 演讲 舞蹈 足球', 5: '书法 演讲 舞蹈 足球'}
    n = sum(1 for d in it.permutations(days, 3)
            if '编程' in days[d[0]].split() and '书法' in days[d[1]].split() and '足球' in days[d[2]].split())
    check('E01 选课方案数 = 15', n == 15, str(n))


# ---------------------------------------------------------------- E02 有放回摸三次成等差数列
def e02():
    n = sum(1 for a, b, c in it.product(range(1, 10), repeat=3) if b - a == c - b)
    check('E02 摸取方法数 = 41', n == 41, str(n))


# ---------------------------------------------------------------- E03 四棱锥顶点四色染色
def e03():
    edges = [('S', 'A'), ('S', 'B'), ('S', 'C'), ('S', 'D'), ('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A')]
    V = 'SABCD'
    n = 0
    for col in it.product(range(4), repeat=5):
        c = dict(zip(V, col))
        if all(c[u] != c[v] for u, v in edges):
            n += 1
    check('E03 染色方法数 = 72', n == 72, str(n))


# ---------------------------------------------------------------- E04 排列组合数公式
def e04():
    okA = okB = okC = okD = True
    for n in range(1, 12):
        for m in range(1, n + 1):
            okA &= (P(n, m) + P(n, m - 1) == P(n + 1, m))
            okB &= (P(n, m) == C(n, m) * P(m, m))
            okC &= (P(n, m) == n * P(n - 1, m - 1))
            okD &= (C(n, m) + C(n, m - 1) == C(n + 1, m))
    check('E04 B、C、D 恒成立，A 不恒成立（选 A）', (not okA) and okB and okC and okD)
    check('E04 反例 m=n=2：P_2^2+P_2^1=4≠P_3^2=6', P(2, 2) + P(2, 1) == 4 and P(3, 2) == 6)


# ---------------------------------------------------------------- E05 至少一名主任医师
def e05():
    men, women = range(6), range(4)   # 0 号为主任医师
    n = sum(1 for m in it.combinations(men, 3) for w in it.combinations(women, 2) if 0 in m or 0 in w)
    check('E05 选派方案数 = 90', n == 90, str(n))


# ---------------------------------------------------------------- E06 课表
def e06():
    n = sum(1 for p in it.permutations(['语', '数', '英', '艺', '体'])
            if p[0] in ('语', '数') and abs(p.index('艺') - p.index('体')) != 1)
    check('E06 排法种数 = 24', n == 24, str(n))


# ---------------------------------------------------------------- E07 停车
def e07():
    n = 0
    for p in it.permutations(['甲1', '甲2', '乙', '丙', '丁']):
        i = p.index('甲1')
        if p.index('甲2') != i + 1:
            continue
        k = p.index('乙')
        if k == i - 1 or k == i + 2:
            n += 1
    check('E07 停放方法数 = 12', n == 12, str(n))


# ---------------------------------------------------------------- E08 连续值班
def e08():
    n = 0
    for f in it.product(range(3), repeat=8):
        cnt = sorted(f.count(i) for i in range(3))
        if cnt != [2, 3, 3]:
            continue
        if all(max(d for d in range(8) if f[d] == q) - min(d for d in range(8) if f[d] == q) + 1 == f.count(q)
               for q in range(3)):
            n += 1
    check('E08 安排方法数 = 18', n == 18, str(n))


# ---------------------------------------------------------------- E09 小球放盒，同盒编号不相邻
def e09():
    n = 0
    for f in it.product(range(3), repeat=4):
        if len(set(f)) < 3:
            continue
        ok = True
        for b in range(3):
            balls = [k + 1 for k in range(4) if f[k] == b]
            if any(abs(u - v) == 1 for u, v in it.combinations(balls, 2)):
                ok = False
        n += ok
    check('E09 放法数 = 18', n == 18, str(n))


# ---------------------------------------------------------------- E10 名额分配
def e10():
    n = sum(1 for v in it.product(range(1, 11), repeat=4) if sum(v) == 10 and v[0] >= 3)
    check('E10 分配方法数 = 35', n == 35, str(n))


# ---------------------------------------------------------------- E11 前三项系数成等差数列
def e11():
    t = sp.symbols('t', positive=True)
    sols = []
    for n in range(2, 30):
        e = sp.expand((sp.sqrt(t) + 1 / (2 * t ** sp.Rational(1, 4))) ** n)
        # 按 t 的指数从大到小排列各项（即按 r = 0,1,2,… 的顺序）
        terms = sorted(sp.Add.make_args(e), key=lambda u: -u.as_coeff_exponent(t)[1])
        c = [u.as_coeff_exponent(t)[0] for u in terms[:3]]
        if 2 * c[1] == c[0] + c[2]:
            sols.append(n)
    check('E11 前三项系数成等差数列时 n = 8（选 B）', sols == [8], str(sols))


# ---------------------------------------------------------------- E12 (x+y)(x-y)^6 中 x^4y^3
def e12():
    c = sp.Poly(sp.expand((x + y) * (x - y) ** 6), x, y).coeff_monomial(x ** 4 * y ** 3)
    check('E12 x^4y^3 的系数 = -5', c == -5, str(c))


# ---------------------------------------------------------------- E13 (1+2x)^6 系数最大的项
def e13():
    p = sp.Poly(sp.expand((1 + 2 * x) ** 6), x)
    coeffs = [p.coeff_monomial(x ** k) for k in range(7)]
    k = coeffs.index(max(coeffs))
    check('E13 系数最大的项 = 240x^4（唯一）', k == 4 and coeffs[4] == 240 and coeffs.count(240) == 1, str(coeffs))


# ---------------------------------------------------------------- E14 奇次项系数和
def e14():
    p = sp.Poly(sp.expand((1 - x) ** 10), x)
    s = sum(p.coeff_monomial(x ** k) for k in (1, 3, 5, 7, 9))
    check('E14 a1+a3+a5+a7+a9 = -512', s == -512, str(s))


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14):
    fn()
bad = [n for n, ok in RESULTS if not ok]
print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
sys.exit(1 if bad else 0)
