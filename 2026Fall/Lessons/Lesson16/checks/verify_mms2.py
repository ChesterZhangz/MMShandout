#!/usr/bin/env python3
"""第十六课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发（稠密采样、枚举、精确计算），再与讲义答案比较，
不复用讲义解答中的推导结论。运行：python3 checks/verify_mms2.py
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


def scan(pred, want, lo, hi, step, crit, tol=2e-3):
    """在 [lo,hi] 上按步长扫描参数，比较 pred 与 want；临界点附近跳过。"""
    bad = []
    for v in np.arange(lo, hi + step / 2, step):
        if any(abs(v - c) < tol for c in crit):
            continue
        if bool(pred(v)) != bool(want(v)):
            bad.append(round(float(v), 4))
    return bad


# ---------------------------------------------------------------- E01 2024黄浦二模·T15
def e01():
    xs = np.concatenate([np.linspace(-4, 0, 8001), np.linspace(1e-6, 4, 8001), [3.0]])

    def pos(a):
        f = np.where(xs <= 0, -xs ** 2 + a * xs + 20, a * xs ** 2 - 2 * xs + 3)
        return (f > 1e-12).all()

    bad = scan(pos, lambda a: 1 / 3 < a < 1, -2, 3, 0.001, [1 / 3, 1])
    ok = not bad and not pos(1 / 3) and not pos(1.0)
    check('E01 a∈(1/3,1)，选 D', ok, str(bad[:5]))


# ---------------------------------------------------------------- E02 2025宝山一模·T11
def e02():
    xs = np.linspace(4, 6, 4001)
    jia = 400 * 6 * xs + 2 * 300 * 6 * (24 / xs) + 28800          # 甲队报价
    def win(k):
        yi = (1 + 2 / xs) * 6 * k * 1e4                          # 乙队报价
        return (yi < jia).all()                                  # 对一切 x 乙队报价更低
    bad = scan(win, lambda k: 0 < k < 2 / 3, 0.001, 2, 0.0005, [2 / 3])
    check('E02 k∈(0,2/3)', not bad and not win(2 / 3), str(bad[:5]))


# ---------------------------------------------------------------- E03 2021虹口二模·T18(2)
def e03():
    a = 3.0
    xs = np.linspace(-1 + 1e-7, 2, 300001)

    def has_zero(t):
        F = a ** (np.log(xs + 1) / np.log(a)) + t * xs ** 2 - 2 * t + 1
        s = np.sign(F)
        return (s == 0).any() or (s[:-1] * s[1:] < 0).any()

    c = (2 + math.sqrt(2)) / 4
    bad = scan(has_zero, lambda t: t <= -2 or t >= c, -6, 4, 0.002, [-2, c])
    # 端点精确：t=-2 时 x=2 为零点；t=c 时有重根 x=-1/(2c)
    ok = not bad and abs((2 + 1) + (-2) * 4 - 2 * (-2) + 1) < 1e-12
    x0 = -1 / (2 * c)
    ok = ok and abs((x0 + 1) + c * x0 ** 2 - 2 * c + 1) < 1e-12 and -1 < x0 <= 2
    check('E03 t∈(-∞,-2]∪[(2+√2)/4,+∞)', ok, str(bad[:5]))


# ---------------------------------------------------------------- E04 原创：变更主元
def e04():
    As = np.linspace(-1, 1, 2001)

    def all_a(x):
        return (x * x + As * x - 2 * As ** 2 >= 1 - 1e-12).all()

    def some_a(x):
        return (x * x + As * x - 2 * As ** 2 >= 1 - 1e-12).any()

    r1, r2 = (-1 - math.sqrt(13)) / 2, (1 + math.sqrt(13)) / 2
    bad1 = scan(all_a, lambda x: x <= r1 or x >= r2, -6, 6, 0.002, [r1, r2])
    s = 2 * math.sqrt(2) / 3
    bad2 = scan(some_a, lambda x: x <= -s or x >= s, -6, 6, 0.002, [-s, s])
    check('E04(1) x≤(-1-√13)/2 或 x≥(1+√13)/2', not bad1, str(bad1[:5]))
    check('E04(2) |x|≥2√2/3', not bad2, str(bad2[:5]))


# ---------------------------------------------------------------- E05 2021普陀一模·T21(2)
def e05():
    def f(x):
        return np.where(x <= 0, 2.0 ** np.minimum(x, 0), np.log2(np.maximum(x, 1e-300)))

    # 先由定义求出满足“f 在 (-∞,m] 上最大值为 1”的 m
    ms = []
    for m in np.arange(-3, 5.0001, 0.01):
        xs = np.union1d(np.linspace(-40, m, 20001), [x for x in (0.0, m) if x <= m])
        if abs(f(xs).max() - 1) < 1e-9:
            ms.append(m)
    okm = abs(min(ms) - 0) < 1e-9 and abs(max(ms) - 2) < 1e-9

    def good(k):
        for m in ms:
            if not (1 <= m * m - (k - 2) * m + 3 * k - 10 + 1e-12):
                return False
        return True

    bad = scan(good, lambda k: k >= 4, -5, 12, 0.005, [4])
    check('E05 m∈[0,2]，k∈[4,+∞)', okm and not bad and good(4.0), str(bad[:5]))


# ---------------------------------------------------------------- E06 原创 |x^2-2x-a| 在 [0,3] 上的最大值 M(a)
def e06():
    xs = np.linspace(0, 3, 30001)
    g = xs ** 2 - 2 * xs
    As = np.linspace(-6, 8, 2801)
    Mnum = np.array([np.abs(g - a).max() for a in As])
    Mform = np.where(As <= 1, 3 - As, As + 1)
    check('E06 M(a)=3-a (a<=1), a+1 (a>1)', np.max(np.abs(Mnum - Mform)) < 1e-9)
    i = Mnum.argmin()
    check('E06 min M(a)=2 at a=1', abs(Mnum[i] - 2) < 1e-9 and abs(As[i] - 1) < 1e-9)
    check('E06 method 2: |a+1|+|3-a|>=4, equality iff |a+1|=|3-a|=2 only at a=1',
          np.all(np.abs(As + 1) + np.abs(3 - As) >= 4 - 1e-12) and np.all((np.abs(Mnum - 2) < 1e-9) == (np.abs(As - 1) < 1e-9)))


# ---------------------------------------------------------------- E07 2021松江一模·T18(2)
def e07():
    xs = np.linspace(0, 2 * math.pi, 20001)
    fx = math.sqrt(3) * np.sin(xs) * np.cos(xs) + np.cos(xs) ** 2 + 1

    def good(k):
        return (fx ** 2 - k * fx - 2 <= 1e-12).all()
    bad = scan(good, lambda k: k >= 1.7, -5, 5, 0.001, [1.7])
    check('E07 k∈[17/10,+∞)', not bad and good(1.7), str(bad[:5]))


# ---------------------------------------------------------------- E08 2025长宁一模·T21(2)
def e08():
    xs = np.linspace(0, 6, 60001)
    sols = []
    for a in np.arange(-5, 6, 0.0005):
        y = np.cosh(2 * xs) - a * np.sinh(xs)
        if abs(y.min() - 0.25) < 2e-4:
            sols.append(a)
    ok = len(sols) > 0 and all(abs(a - math.sqrt(6)) < 3e-3 for a in sols)
    check('E08 a=√6', ok, f'{min(sols):.4f}..{max(sols):.4f}' if sols else 'none')


# ---------------------------------------------------------------- E09 2023松江一模·T16
def e09():
    xs = np.concatenate([np.linspace(-80, -1e-6, 80001), np.linspace(1e-6, 80, 80001)])

    def four(k):
        f = np.where(xs < 0, np.abs(xs + 2), xs ** 2 - 4 * xs + 2)
        y = f - (k * xs + 1)
        return all([((xs > 0) & (y > 0)).any(), ((xs > 0) & (y < 0)).any(),
                    ((xs < 0) & (y > 0)).any(), ((xs < 0) & (y < 0)).any()])
    bad = scan(four, lambda k: -2 < k < 0.5, -10, 5, 0.002, [-2, 0.5])
    check('E09 k∈(-2,1/2)，选 A', not bad and not four(-2.0) and not four(0.5), str(bad[:5]))


# ---------------------------------------------------------------- E10 延安中学 T11
def e10():
    def nsol(a):
        xs = np.linspace(-30, 30, 600001)
        v = xs ** 2 - a * np.abs(xs + 1) - 1
        s = np.sign(v)
        cnt = int((s[:-1] * s[1:] < 0).sum())
        # 网格点恰为根的情形（x=-1 恒为根）
        zero_idx = np.where(np.abs(v) < 1e-12)[0]
        cnt += len(zero_idx)
        return cnt

    def exact(a):
        # 精确计数：x=-1 恒为解；x>-1 时 a=x-1；x<-1 时 a=1-x
        c = 1
        if a + 1 > -1:
            c += 1
        if 1 - a < -1:
            c += 1
        return c
    ok = all((exact(a) == 2) == (-2 < a <= 2) for a in np.arange(-5, 5, 0.01))
    ok = ok and all(nsol(a) == exact(a) for a in [-3, -1, 0, 1.5, 2, 2.5, 4])
    ok = ok and exact(2) == 2 and exact(-2) == 1
    check('E10 a∈(-2,2]', ok)


# ---------------------------------------------------------------- E11 2022黄浦一模·T11
def e11():
    ys = np.linspace(-1, 1, 200001)
    # 曲线 y^2=-|x|+1：x=±(1-y^2)
    s = np.concatenate([(1 - ys ** 2) + ys, -(1 - ys ** 2) + ys])     # x+y 在曲线上的取值
    lo, hi = s.min(), s.max()
    check('E11 b∈[-5/4,5/4]', abs(lo + 1.25) < 1e-8 and abs(hi - 1.25) < 1e-8, f'[{lo:.6f},{hi:.6f}]')


# ---------------------------------------------------------------- E12 2025徐汇一模·T19
def e12():
    ok = True
    rng = np.random.default_rng(1)
    for _ in range(3000):
        p = rng.uniform(0.001, 0.999, 3)
        # 方案一：枚举三门及格情况
        T1 = 0.0
        for s in product([0, 1], repeat=3):
            pr = np.prod([p[i] if s[i] else 1 - p[i] for i in range(3)])
            if sum(s) >= 2:
                T1 += pr
        # 方案二：等可能选两门
        T2 = sum(p[i] * p[j] for i, j in [(0, 1), (0, 2), (1, 2)]) / 3
        e1 = p[0] * p[1] + p[0] * p[2] + p[1] * p[2] - 2 * p[0] * p[1] * p[2]
        if abs(T1 - e1) > 1e-12 or not T1 > T2:
            ok = False
    check('E12 T1=Σpipj-2p1p2p3，T2=Σpipj/3，T1>T2', ok)


# ---------------------------------------------------------------- E13 进才 T19 改编
def e13():
    def EY(p):
        tot = 0.0
        for t, n1, n2 in product([0, 1], repeat=3):
            pr = (0.5) * (p if n1 else 1 - p) * (p if n2 else 1 - p)
            score = 30 * t + {0: 0, 1: 40, 2: 90}[n1 + n2]
            tot += pr * score
        return tot
    ok = all(abs(EY(p) - (15 + 80 * p + 10 * p * p)) < 1e-12 for p in np.linspace(0, 1, 101))
    EX = 3 * 30 * 0.5
    thr = math.sqrt(19) - 4
    ok = ok and abs(EY(thr) - EX) < 1e-9 and EY(1 / 3) < EX
    bad = scan(lambda p: EY(p) > EX, lambda p: p > thr, 0.001, 0.999, 0.001, [thr])
    check('E13 E(Y)=15+80p+10p²，p>√19-4 时选方案二', ok and not bad, str(bad[:5]))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13):
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    sys.exit(1 if bad else 0)
