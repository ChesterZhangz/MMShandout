#!/usr/bin/env python3
"""第十六课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、枚举、精确计算），再与讲义答案比较，
不复用讲义解答中的推导结论。运行：python3 checks/verify_mms1.py
"""
import math
import sys
from fractions import Fraction as Fr
from itertools import product

import numpy as np

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01 2022闵行一模·T11
def e01():
    xs = np.linspace(0, math.sqrt(2), 4001)

    def holds(a):
        r = 1 + a * xs ** 2
        if (r < -1e-12).any():
            return False                      # 定义域：根号内须非负
        return (1 + a * xs - np.sqrt(np.maximum(r, 0)) <= 1e-12).all()

    lo, hi = 1 - math.sqrt(2), 0.0
    ok = True
    for a in np.arange(-1.5, 1.0, 0.0005):
        want = lo - 1e-9 <= a <= hi + 1e-9
        if abs(a - lo) < 2e-3 or abs(a - hi) < 2e-3:
            continue
        if holds(a) != want:
            ok = False
            print('  E01 mismatch at a =', a)
    ok = ok and holds(lo) and holds(hi) and not holds(lo - 1e-3) and not holds(1e-3)
    check('E01 a∈[1-√2,0]', ok)


# ---------------------------------------------------------------- E02 进才 T11
def e02():
    # u(x)=(x^2-λx+2λ)ln(x+1)，x>-1；四个象限都有图像上的点
    xs = np.concatenate([np.linspace(-1 + 1e-6, -1e-6, 20001), np.linspace(1e-6, 60, 60001)])

    def quadrants(lam):
        u = (xs ** 2 - lam * xs + 2 * lam) * np.log(xs + 1)
        q1 = ((xs > 0) & (u > 1e-12)).any()
        q4 = ((xs > 0) & (u < -1e-12)).any()
        q2 = ((xs < 0) & (u > 1e-12)).any()
        q3 = ((xs < 0) & (u < -1e-12)).any()
        return q1 and q2 and q3 and q4

    ok = True
    for lam in np.arange(-2, 10, 0.002):
        if abs(lam + 1 / 3) < 3e-3 or abs(lam) < 3e-3:
            continue
        want = -1 / 3 < lam < 0
        if quadrants(lam) != want:
            ok = False
            print('  E02 mismatch at λ =', lam)
    # 端点：λ=-1/3 与 λ=0 都不满足
    ok = ok and not quadrants(-1 / 3) and not quadrants(0.0)
    check('E02 λ∈(-1/3,0)', ok)


# ---------------------------------------------------------------- E03 2022虹口一模·T12
def e03():
    us = np.linspace(-1, 1, 801)
    grid = np.linspace(-1, 1, 41)
    mset, nset = [], []
    for m in np.arange(0, 4.001, 0.05):
        good = True
        for a, b in product(grid, grid):
            v = np.abs(us - a) + np.abs(us - b)
            if not (v.min() - 1e-9 <= m <= v.max() + 1e-9):
                good = False
                break
        if good:
            mset.append(round(m, 3))
    for n in np.arange(-2, 2.001, 0.05):
        good = True
        for a, b in product(grid, grid):
            v = np.abs(us - a) - np.abs(us - b)
            if not (v.min() - 1e-9 <= n <= v.max() + 1e-9):
                good = False
                break
        if good:
            nset.append(round(n, 3))
    check('E03 m=2，n=0，m+n∈{2}', mset == [2.0] and nset == [0.0], f'm:{mset} n:{nset}')


# ---------------------------------------------------------------- E04 2023徐汇二模·T11
def e04():
    # f(x)=x+a/x+b，x∈[b,+∞)，b>0；存在 b 使最小值为 2 的 a 的集合
    def minval(a, b):
        xs = np.concatenate([np.linspace(b, b + 50, 20001)])
        v = xs + a / xs + b
        return v.min()

    found = []
    for a in np.arange(-3, 1.6, 0.05):
        # 对 b 二分/扫描：最小值关于 b 连续，寻找最小值等于 2 的 b
        bs = np.linspace(0.005, 6, 1200)
        vals = np.array([minval(a, b) - 2 for b in bs])
        hit = (np.abs(vals) < 2e-3).any() or (np.sign(vals[:-1]) * np.sign(vals[1:]) <= 0).any()
        found.append((round(a, 3), bool(hit)))
    ok = all(hit == (a < 1 - 1e-9) for a, hit in found if abs(a - 1) > 0.03)
    # a=1：最小值恒大于 2（取不到）
    bs = np.linspace(0.001, 6, 3000)
    ok = ok and min(minval(1.0, b) for b in bs) > 2 - 1e-6
    check('E04 a∈(-∞,1)', ok)


# ---------------------------------------------------------------- E05 2021徐汇二模·T12
def e05():
    # Ω={(a,b): |ax^2+bx+a|<=x 对一切 x∈[1,2]}；以原点为圆心、半径 r 的圆整个在 Ω 中，求 r 的最大值
    xs = np.linspace(1, 2, 2001)
    thetas = np.linspace(0, 2 * math.pi, 3601)

    def circle_in(r):
        a = r * np.cos(thetas)[:, None]
        b = r * np.sin(thetas)[:, None]
        v = np.abs(a * xs ** 2 + b * xs + a) - xs
        return (v <= 1e-12).all()

    lo, hi = 0.0, 1.0                     # 二分求最大的 r
    for _ in range(50):
        mid = (lo + hi) / 2
        if circle_in(mid):
            lo = mid
        else:
            hi = mid
    want = 2 / math.sqrt(29)
    ok = abs(lo - want) < 1e-5
    # Ω 中随机点与两个带形条件一致（端点必要条件也是充分条件）
    rng = np.random.default_rng(1)
    pts = rng.uniform(-3, 3, size=(4000, 2)) * np.array([1, 3])
    for a, b in pts:
        inside = (np.abs(a * xs ** 2 + b * xs + a) <= xs + 1e-12).all()
        strips = abs(2 * a + b) <= 1 and abs(5 * a + 2 * b) <= 2
        if abs(abs(2 * a + b) - 1) < 1e-3 or abs(abs(5 * a + 2 * b) - 2) < 1e-3:
            continue
        if inside != strips:
            ok = False
            print('  E05 mismatch', a, b)
    check('E05 r 的最大值 2√29/29', ok, f'r={lo:.6f}')


# ---------------------------------------------------------------- E06 上海中学 T18(2)
def e06():
    # a>0，{x | 2<=ax^2+bx+c<=3} = [2,3]；扫描 (a,b,c) 网格，判断解集
    # 以顶点式 a(x-h)^2+k 遍历：h 步长 1/8，k 步长 1/64（含 h=5/2，k=3-a/4）
    xs = np.linspace(-2, 7, 3601)
    inside = (xs >= 2 - 1e-12) & (xs <= 3 + 1e-12)
    good_a = set()
    A = np.arange(0.25, 6.01, 0.25)
    for a in A:
        for h in np.arange(0, 5.001, 0.125):
            for k in np.arange(0, 4.001, 1 / 64):
                f = a * (xs - h) ** 2 + k
                sol = (f >= 2 - 1e-12) & (f <= 3 + 1e-12)
                # 解集与 [2,3] 在网格上完全一致
                if (sol == inside).all():
                    good_a.add(round(a, 4))
    ok = good_a == {round(a, 4) for a in A if a <= 4 + 1e-9}
    check('E06 a∈(0,4]', ok, f'{sorted(good_a)[:3]}...{sorted(good_a)[-2:]}')


# ---------------------------------------------------------------- E07 2022金山二模·T12
def e07():
    # f(x)=a+sin x，x∈[π/3,5π/6]；存在 x1..xn 使前 n-1 个函数值之和等于 f(xn) 的最大正整数 n 为 9
    def maxn(a):
        m, M = a + 0.5, a + 1.0
        best = 0
        for n in range(2, 60):
            lo, hi = (n - 1) * m, (n - 1) * M           # 前 n-1 项和取遍 [lo,hi]（连续函数值之和）
            if max(lo, m) <= min(hi, M) + 1e-12:
                best = n
            else:
                pass
        return best

    def inset(a):
        return (-15 / 14 - 1e-12 <= a < -17 / 16) or (-7 / 16 < a <= -3 / 7 + 1e-12)

    ok = True
    for a in np.arange(-1.6, 0.3, 0.0005):
        if min(abs(a - v) for v in (-15 / 14, -17 / 16, -7 / 16, -3 / 7)) < 1e-3:
            continue
        if (maxn(a) == 9) != inset(a):
            ok = False
            print('  E07 mismatch a =', a, maxn(a))
    # 端点（精确有理数）
    def maxn_exact(a):
        m, M = a + Fr(1, 2), a + 1
        best = 0
        for n in range(2, 80):
            lo, hi = (n - 1) * m, (n - 1) * M
            if max(lo, m) <= min(hi, M):
                best = n
        return best
    ok = ok and maxn_exact(Fr(-15, 14)) == 9 and maxn_exact(Fr(-17, 16)) != 9
    ok = ok and maxn_exact(Fr(-3, 7)) == 9 and maxn_exact(Fr(-7, 16)) != 9
    check('E07 a∈[-15/14,-17/16)∪(-7/16,-3/7]', ok)


# ---------------------------------------------------------------- E08 2024虹口一模·T11
def e08():
    def nroots(a):
        f = lambda x: 2 * x * abs(x) - (a - 2) * x + abs(x) - a + 1
        xs = np.linspace(-60, 60, 600001)
        v = 2 * xs * np.abs(xs) - (a - 2) * xs + np.abs(xs) - a + 1
        s = np.sign(v)
        cnt = int((s[:-1] * s[1:] < 0).sum()) + int((s == 0).sum())
        return cnt

    ok = True
    for a in [-5, 0, 1, 3, 8.5, 8.99, 9.01, 10, 20, 40]:
        want = 3 if a > 9 else None
        n = nroots(a)
        if (n == 3) != (a > 9):
            ok = False
            print('  E08 a =', a, n)
    check('E08 a∈(9,+∞)', ok)


# ---------------------------------------------------------------- E09 2021黄浦一模·T12
def e09():
    xs = np.linspace(-8, 8, 16001)
    bs_ok = []
    for b in np.arange(-1, 2.001, 0.05):
        exists = False
        for a in np.arange(-6, 6.001, 0.01):
            f = xs ** 2 + a * xs + b + np.abs(xs ** 2 - a * xs - b)
            if abs(f.min() - 2 * b * b) < 2e-3:
                exists = True
                break
        bs_ok.append((round(b, 3), exists))
    ok = all(ex == (-1e-9 <= b <= 1 + 1e-9) for b, ex in bs_ok)
    check('E09 b∈[0,1]', ok, str([b for b, e in bs_ok if e][:3]) + '...' + str([b for b, e in bs_ok if e][-2:]))


# ---------------------------------------------------------------- E10 原创：二项分布
def e10():
    n = 10
    # (1) f(p)=C(10,3)p^3(1-p)^7 的最大值点
    ps = np.linspace(0, 1, 100001)
    f = math.comb(10, 3) * ps ** 3 * (1 - ps) ** 7
    p0 = ps[f.argmax()]
    ok1 = abs(p0 - 0.3) < 1e-4
    # (2) P(X=3) 不小于其余各项的 p 的集合
    def mode_ok(p):
        P = [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
        return all(P[3] >= P[k] - 1e-15 for k in range(n + 1))
    ok2 = True
    for p in np.linspace(0.001, 0.999, 9981):
        if min(abs(p - 3 / 11), abs(p - 4 / 11)) < 1e-4:
            continue
        if mode_ok(p) != (3 / 11 <= p <= 4 / 11):
            ok2 = False
    # 端点用有理数精确检验
    def mode_ok_exact(p):
        P = [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
        return all(P[3] >= P[k] for k in range(n + 1))
    ok2 = ok2 and mode_ok_exact(Fr(3, 11)) and mode_ok_exact(Fr(4, 11))
    ok2 = ok2 and not mode_ok_exact(Fr(3, 11) - Fr(1, 10 ** 6)) and not mode_ok_exact(Fr(4, 11) + Fr(1, 10 ** 6))
    check('E10(1) p0=0.3', ok1, f'p0={p0}')
    check('E10(2) p∈[3/11,4/11]', ok2)


# ---------------------------------------------------------------- E11 原创：五局三胜的局数
def e11():
    # 枚举五局的全部胜负序列，按“先胜三局者获胜”截断，得到局数 X 的分布与期望
    def dist(p):
        P = {3: 0.0, 4: 0.0, 5: 0.0}
        for seq in product([0, 1], repeat=5):
            pr = 1.0
            for s in seq:
                pr *= p if s else (1 - p)
            w = l = 0
            for i, s in enumerate(seq, 1):
                w += s
                l += 1 - s
                if w == 3 or l == 3:
                    P[i] += pr
                    break
        return P

    ok1 = True
    for p in np.linspace(0.01, 0.99, 99):
        P = dist(p)
        q = 1 - p
        want = {3: p ** 3 + q ** 3, 4: 3 * p * q * (p * p + q * q), 5: 6 * p * p * q * q}
        if any(abs(P[k] - want[k]) > 1e-12 for k in P):
            ok1 = False
    check('E11(1) X 的分布', ok1)
    ps = np.linspace(1e-6, 1 - 1e-6, 200001)
    E = np.array([sum(k * v for k, v in dist(p).items()) for p in ps[::200]])
    Efull = 3 + 3 * ps * (1 - ps) + 6 * (ps * (1 - ps)) ** 2
    ok2 = np.allclose(E, Efull[::200], atol=1e-12)
    ok2 = ok2 and abs(Efull.max() - 33 / 8) < 1e-9 and abs(ps[Efull.argmax()] - 0.5) < 1e-5
    ok2 = ok2 and Efull.min() > 3 and Efull.min() - 3 < 1e-5      # 下确界 3 取不到
    check('E11(2) E[X]∈(3,33/8]，p=1/2 时最大', ok2)


# ---------------------------------------------------------------- E12 2021嘉定一模·T12
def e12():
    def three_roots(a, t):
        xs = np.linspace(-30, 30, 120001)
        v = xs * np.abs(xs - a) + 3 * xs - t * (a * abs(a - a) + 3 * a)
        s = np.sign(v)
        return int((s[:-1] * s[1:] < 0).sum()) + int((s == 0).sum()) >= 3

    def exists(t):
        return any(three_roots(a, t) for a in np.linspace(-3, 4, 141))

    ok = True
    for t in [0.5, 0.99, 1.0, 1.005, 1.015, 1.019, 1.0205, 1.0215, 1.05, 1.2]:
        want = 1 < t < 49 / 48
        if exists(t) != want:
            ok = False
            print('  E12 t =', t, exists(t))
    check('E12 t∈(1,49/48)', ok)


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12):
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    sys.exit(1 if bad else 0)
