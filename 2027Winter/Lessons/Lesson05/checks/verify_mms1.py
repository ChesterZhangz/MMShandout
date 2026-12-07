#!/usr/bin/env python3
"""第五课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（枚举、稠密采样、高精度数值、精确有理数与符号计算），
再与讲义答案比较；第二种解法与解答中的关键估计在 methods() 中单独验算。
运行（在 2027Winter/ 下）：python3 Lessons/Lesson05/checks/verify_mms1.py
"""
import itertools
import math
import sys
from fractions import Fraction as Fr

import mpmath as mp
import numpy as np
import sympy as sp

mp.mp.dps = 40
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


n_ = sp.symbols('n', positive=True, integer=True)


# ---------------------------------------------------------------- E01
def e01():
    # (1) 0 ≤ g_n(x) ≤ f_{n+1}(x)-f_n(x)，x∈[0,30] 稠密采样，n=1..15
    ok = True
    for n in range(1, 16):
        for x in [mp.mpf(k) / 20 for k in range(0, 601)]:
            fn = 1 + sum(x**k / mp.factorial(k) for k in range(1, n + 1))
            g = 1 - mp.e**(-x) * fn
            up = x**(n + 1) / mp.factorial(n + 1)
            if not (g >= -mp.mpf(10)**-30 and g <= up + mp.mpf(10)**-30):
                ok = False
    check('E01(1) 0≤g_n(x)≤x^{n+1}/(n+1)!（采样 n≤15，0≤x≤30）', ok)
    # (2) T_n = Σ 2^{k-1}/(k-1)! → e^2（符号求和），以及取 N=[4e²/ε]+1 满足定义
    k = sp.symbols('k', integer=True, nonnegative=True)
    T = sp.summation(2**k / sp.factorial(k), (k, 0, sp.oo))
    ok = sp.simplify(T - sp.exp(2)) == 0
    e2 = mp.e**2
    for eps in [1.0, 0.1, 1e-3]:
        N = math.floor(4 * float(e2) / eps) + 1
        for n in list(range(N + 1, N + 50)) + [N + 1000]:
            Tn = sum(mp.mpf(2)**(j - 1) / mp.factorial(j - 1) for j in range(1, n + 1))
            if not abs(Tn - e2) < eps:
                ok = False
    check('E01(2) lim T_n=e²，N=[4e²/ε]+1 满足定义', ok)


# ---------------------------------------------------------------- E02
def e02():
    # (1) 对任意 A（网格）与任意 N，存在 n>N 使 |a_n-A|≥1：在 N 之后一个周期内取最大偏差
    a = lambda n: math.cos(n * math.pi / 3)
    ok = True
    for A in np.linspace(-3, 3, 601):
        for N in range(1, 300, 7):
            if max(abs(a(n) - A) for n in range(N + 1, N + 7)) < 1 - 1e-12:
                ok = False
    check('E02(1) cos(nπ/3)：对每个 A 取 ε0=1，任意 N 之后有偏差≥1 的项', ok)
    # (2) 对任意 A 与 N，N 之后存在偏差 ≥1/2 的项（偶、奇两项至少一项）
    b = lambda n: (-1)**n * n / (n + 1)
    ok = True
    for A in np.linspace(-3, 3, 601):
        for N in range(1, 400, 11):
            if max(abs(b(n) - A) for n in (N + 1, N + 2)) < 0.5:
                ok = False
    lim_even = sp.limit(2 * n_ / (2 * n_ + 1), n_, sp.oo)
    lim_odd = sp.limit(-(2 * n_ - 1) / (2 * n_), n_, sp.oo)
    check('E02(2) b_n 发散；偶数项极限 1，奇数项极限 -1', ok and lim_even == 1 and lim_odd == -1)


# ---------------------------------------------------------------- E03
def e03():
    # 2011上海·T14：按题设逐次二分（|OX|-2 用精确比较 x^2+1 与 4），每一步恰有一半满足条件
    ok = True
    u, v = Fr(0), Fr(3)
    xs = []
    def sgn(x):                                   # |O(x,1)|-2 的符号
        return (x * x + 1 > 4) - (x * x + 1 < 4)
    for k in range(60):
        p = (u + v) / 2
        xs.append(p)
        c1 = sgn(u) * sgn(p) < 0                  # 取 Q_kP_{k+1}
        c2 = sgn(p) * sgn(v) < 0                  # 取 P_{k+1}R_k
        if c1 == c2:
            ok = False
        u, v = (u, p) if c1 else (p, v)
        if abs(v - u) != Fr(3, 2**(k + 1)):
            ok = False
    r3 = mp.sqrt(3)
    for n, x in enumerate(xs, start=1):
        if not abs(mp.mpf(x.numerator) / x.denominator - r3) < mp.mpf(3) / 2**n:
            ok = False
    ok = ok and abs(mp.mpf(xs[-1].numerator) / xs[-1].denominator - r3) < mp.mpf(10)**-15
    # 点评：2^n>n，|x_n-√3|<3/n，N=[3/ε]+1
    ok = ok and all(2**n > n for n in range(1, 500))
    check('E03 二分过程唯一确定，|x_n-√3|<3/2^n，lim|Q0P_n|=√3', ok, f'x_60≈{float(xs[-1]):.12f}')


# ---------------------------------------------------------------- E04
def e04():
    # 2015上海·T18：P_n 为直线 2x-y=n/(n+1) 与圆 x^2+y^2=2 在第一象限的交点
    t = sp.symbols('t', positive=True)
    xs = (2 * t + sp.sqrt(10 - t**2)) / 5
    ys = 2 * xs - t
    ok = sp.simplify(xs**2 + ys**2 - 2) == 0
    ok = ok and sp.limit((ys - 1) / (xs - 1), t, 1, '-') == -1
    ok = ok and sp.simplify((ys - 1) / (xs - 1) + (xs + 1) / (ys + 1)) == 0
    vals = []
    for n in list(range(1, 200)) + [10**k for k in range(3, 9)]:
        tn = mp.mpf(n) / (n + 1)
        roots = [(2 * tn + s * mp.sqrt(10 - tn**2)) / 5 for s in (1, -1)]
        first = [(x, 2 * x - tn) for x in roots if x > 0 and 2 * x - tn > 0]
        if len(first) != 1 or first[0][0] == 1:
            ok = False
        x, y = first[0]
        vals.append((y - 1) / (x - 1))
    ok = ok and abs(vals[-1] + 1) < mp.mpf(10)**-6
    check('E04 lim (y_n-1)/(x_n-1)=-1，选 A', ok, f'n=1e8:{float(vals[-1]):.9f}')


# ---------------------------------------------------------------- E05
def e05():
    # 枚举 n=3..14 的符号选择，保留满足 a_n<a_{n+1} 的选择：n≥4 时必为正
    vals = {n: math.sqrt(n * n / 3 - 2) for n in range(3, 15)}
    ok = True
    count = 0
    for signs in itertools.product((1, -1), repeat=12):
        seq = [s * vals[n] for s, n in zip(signs, range(3, 15))]
        if all(seq[i] < seq[i + 1] for i in range(11)):
            count += 1
            if any(v < 0 for v in seq[1:]):
                ok = False
    # 极限
    an = sp.sqrt(n_**2 / 3 - 2)
    an1 = sp.sqrt((n_ + 1)**2 / 3 - 2)
    L = sp.limit(sp.sqrt(1 + (an1 - an)**2), n_, sp.oo)
    ok = ok and count == 2 and sp.simplify(L - 2 * sp.sqrt(3) / 3) == 0
    num = math.hypot(1, vals[14] - vals[13])
    check('E05 n≥4 时 a_n>0（a_3=±1 两种）；lim|P_nP_{n+1}|=2√3/3', ok, f'n=13:{num:.6f}')


# ---------------------------------------------------------------- E06
def e06():
    # 曲线 x=cosh t，y=sinh t（t≥0）；面积用叉积 |AB×AC|/2
    def area(t):
        cx, cy = mp.cosh(t), mp.sinh(t)
        return abs((1 - 0) * (cy - 1) - (2 - 1) * (cx - 0)) / 2
    ts = [mp.mpf(k) / 50 for k in range(0, 2001)]                  # 0≤t≤40
    S = [area(t) for t in ts]
    ok = abs(S[0] - 1) < mp.mpf(10)**-30                            # 最大值 1 在 t=0 即 C(1,0) 取到
    ok = ok and all(S[i + 1] < S[i] for i in range(len(S) - 1))     # 严格减
    ok = ok and all(v > mp.mpf(1) / 2 for v in S)                   # 始终大于 1/2
    ok = ok and S[-1] - mp.mpf(1) / 2 < mp.mpf(10)**-15             # 可任意接近 1/2
    check('E06 面积∈(1/2,1]，有最大值 1，无最小值，选 A', ok)


# ---------------------------------------------------------------- E07
def e07():
    # (1) 2/(x-1) 在 (2,6) 上的上界的最小值为 2
    x = np.linspace(2, 6, 400001)[1:-1]
    h = 2 / (x - 1)
    ok1 = h.max() < 2 and 2 - h.max() < 1e-4
    # 小于 2 的数不是上界：对 k<2 构造 x0=1+4/(max(k,1)+2)
    for k in np.linspace(-5, 1.9999, 2001):
        m = max(k, 1); x0 = 1 + 4 / (m + 2)
        if not (2 < x0 < 6 and 2 / (x0 - 1) > k):
            ok1 = False
    # (2) f=-1/x：f/x^2 严格增，f<0，上确界 0
    xs = np.linspace(1e-3, 1e4, 2000001)
    phi = -1 / xs**3
    ok2 = np.all(np.diff(phi) > 0) and np.all(-1 / xs < 0)
    for k in -np.logspace(-8, 3, 200):
        if not (-1 / (-2 / k) > k):
            ok2 = False
    # 反证部分的检查：φ 严格增且某处 f≥0 时 f 无上界（例：f=x²(x-1)/(x+1)）
    f = lambda t: t * t * (t - 1) / (t + 1)
    ok2 = ok2 and f(1e3) > 1e5 and f(1e6) > 1e11
    check('E07(1) 上确界 2；(2) f=-1/x∈M_2 有上界，上确界 0', ok1 and ok2)


# ---------------------------------------------------------------- E08
def e08():
    sgn = lambda v: 0 if abs(v) < 1e-12 else (1 if v > 0 else -1)
    # 无零数量积时三个 ±1 之和为奇数，不为 0；故只需枚举恰有一对互相垂直的构型：
    # a 取角 α，b 取 α±π/2，c 取全圆周稠密网格（含边界角），并对 (a,b,c) 的排列检验条件
    vals = []
    bad_endpoint = False
    grid = np.linspace(0, 2 * np.pi, 72001)[:-1]
    for alpha in [0.0, 0.7, 2.1]:
        for sgnb in (1, -1):
            a = np.array([math.cos(alpha), math.sin(alpha)])
            beta = alpha + sgnb * math.pi / 2
            b = np.array([math.cos(beta), math.sin(beta)])
            for th in grid:
                c = np.array([math.cos(th), math.sin(th)])
                if np.linalg.norm(c - a) < 1e-9 or np.linalg.norm(c - b) < 1e-9:
                    continue
                for (u, v, w) in itertools.permutations((a, b, c)):
                    if sgn(u @ v) + sgn(v @ w) + sgn(w @ u) == 0:
                        vals.append(np.linalg.norm(u + v + w))
                        break
    vals = np.array(vals)
    ok = vals.min() > 1 and vals.max() < math.sqrt(5) and vals.min() < 1 + 1e-3 and vals.max() > math.sqrt(5) - 1e-3
    # 边界构型 c=-a、c=-b 不满足条件
    a = np.array([1.0, 0.0]); b = np.array([0.0, 1.0])
    for c in (-a, -b):
        if sgn(a @ b) + sgn(b @ c) + sgn(c @ a) == 0:
            bad_endpoint = True
    check('E08 |a+b+c|∈(1,√5)，端点取不到', ok and not bad_endpoint,
          f'min={vals.min():.6f} max={vals.max():.6f}')


# ---------------------------------------------------------------- E09
def e09():
    # 2021浦东二模·T21
    # (1) a_n=1/n^2：|a_n|≤1，变差和 = 1-1/n^2 <1
    ok1 = all(sum(abs(Fr(1, (i + 1)**2) - Fr(1, i * i)) for i in range(1, n)) == 1 - Fr(1, n * n) for n in range(2, 120))
    check('E09(1) 1/n^2 有界，变差和=1-1/n^2<1', ok1)
    # (2) 几何数列 q^{n-1}：变差和有界 ⇔ q∈(-1,0)∪(0,1]
    def var_sum(q, n):
        return sum(abs(q**i - q**(i - 1)) for i in range(1, n))
    ok2 = True
    for q in [Fr(j, 20) for j in range(-40, 41) if j != 0]:
        want = (-1 < q < 1) or q == 1
        big = var_sum(q, 400)
        if want:
            bound = 0 if q == 1 else abs(q - 1) / (1 - abs(q))
            if not all(var_sum(q, n) <= bound for n in (2, 10, 50, 400)):
                ok2 = False
        else:
            if not big > 300:                     # q=-1 时为 2·399，|q|>1 时更大
                ok2 = False
    check('E09(2) q∈(-1,0)∪(0,1]', ok2)
    # (3) 随机单调递增有界数列 d,e，f=de 的变差和 ≤ 4 M1 M2；并检验反例 f 不单调
    rng = np.random.default_rng(5)
    ok3 = True
    for _ in range(300):
        n = 60
        d = np.sort(rng.uniform(-3, 2, n)); e = np.sort(rng.uniform(-1, 4, n))
        M1, M2 = np.abs(d).max(), np.abs(e).max()
        f = d * e
        if np.abs(np.diff(f)).sum() > 4 * M1 * M2 + 1e-9:
            ok3 = False
    d = [Fr(-1, n) for n in (1, 2, 3)]; e = [1 - Fr(1, n) for n in (1, 2, 3)]
    f = [x * y for x, y in zip(d, e)]
    ok3 = ok3 and f == [0, Fr(-1, 4), Fr(-2, 9)]
    check('E09(3) 变差和≤4M1M2；f_1=0,f_2=-1/4,f_3=-2/9 不单调', ok3)


# ---------------------------------------------------------------- E10
def e10():
    mp.mp.dps = 90
    a = mp.mpf(1); seq = [a]
    for _ in range(60):
        a = mp.sqrt(2 + a); seq.append(a)
    ok = all(seq[i] < seq[i + 1] < 2 for i in range(len(seq) - 1)) and abs(seq[-1] - 2) < mp.mpf(10)**-30
    mp.mp.dps = 40
    # (2) b_n=2^{2^{n-1}}：b_n>n，且 b_n 无界（极限不存在，0、1 都不是极限）
    b = 2; ok2 = True
    for n in range(1, 25):
        if not b > n:
            ok2 = False
        if not b >= 2**n:
            ok2 = False
        b = b * b
    check('E10(1) lim a_n=2（数列严格增，上界 2）', ok)
    check('E10(2) b_n 无界、发散，所给解答错误', ok2)


# ---------------------------------------------------------------- E11
def e11():
    def closed_interval(q, n, a1=Fr(1)):
        a = [a1 * q**k for k in range(n + 1)]          # a[0]=a_1,...（精确有理数）
        J = (a[0], a[1]); K = (a[n - 1], a[n])          # [a_1,a_2] 与 [a_n,a_{n+1}]
        pieces = []
        for (X, Y) in ((J, J), (K, K), (K, J), (J, K)):
            pieces.append((X[0] - Y[1], X[1] - Y[0]))   # {x-y | x∈X, y∈Y}
        pieces.sort()
        lo, hi = pieces[0]
        for (l, h) in pieces[1:]:
            if l > hi:
                return False
            hi = max(hi, h)
        return True

    ok = True
    for j in range(1001, 3001):
        q = Fr(j, 1000)
        allclosed = all(closed_interval(q, n) for n in range(1, 41))
        if allclosed != (q >= 2):
            ok = False
            print('  E11 mismatch q =', q)
    # q=1.9 时首个失败的 n
    # 接近 2 的 q 在较大的 n 处失败；q=2、5/2 时 n≤300 都成立
    ok = ok and not all(closed_interval(Fr(19999, 10000), n) for n in range(1, 300))
    ok = ok and all(closed_interval(Fr(2), n) and closed_interval(Fr(5, 2), n) for n in range(1, 300))
    first = next(n for n in range(1, 100) if not closed_interval(Fr(19, 10), n))
    first15 = next(n for n in range(1, 100) if not closed_interval(Fr(3, 2), n))
    check('E11 I_n 对一切 n 为闭区间 ⇔ q≥2', ok and first == 6 and first15 == 4,
          f'q=1.9 首次失败 n={first}，q=1.5 首次失败 n={first15}')


# ---------------------------------------------------------------- E12
def e12():
    # 2016上海·T17：2S_n<S 对一切 n 成立 ⇔ a_1(1-2q^n)<0 对一切 n
    def holds(a1, q, nmax=300):
        S = a1 / (1 - q)
        Sn = 0
        for n in range(1, nmax):
            Sn += a1 * q**(n - 1)
            if not 2 * Sn < S:
                return False
        return True
    opts = {'A': (1, (0.6, 0.7)), 'B': (-1, (-0.7, -0.6)), 'C': (1, (0.7, 0.8)), 'D': (-1, (-0.8, -0.7))}
    res = {}
    for k, (a1, (lo, hi)) in opts.items():
        qs = np.linspace(lo, hi, 202)[1:-1]
        res[k] = all(holds(Fr(a1), Fr(float(q)).limit_denominator(10**6)) for q in qs)
    ok = res == {'A': False, 'B': True, 'C': False, 'D': False}
    ok = ok and not holds(Fr(-1), Fr(-3, 4)) and holds(Fr(-1), Fr(-7, 10))
    # 点评：a_1<0 时范围 (-√2/2,0)∪(0,1/2)
    for q in np.linspace(-0.99, 0.99, 397):
        if abs(q) < 1e-9 or abs(abs(q) - math.sqrt(0.5)) < 1e-3 or abs(q - 0.5) < 1e-3:
            continue
        want = (-math.sqrt(0.5) < q < 0) or (0 < q < 0.5)
        if holds(-1.0, float(q)) != want:
            ok = False
    check('E12 只有 B 恒成立；a_1<0 时 q∈(-√2/2,0)∪(0,1/2)', ok, str(res))


# ---------------------------------------------------------------- 解答中的估计与第二种解法
def methods():
    # E01：n≥2 时 2^n/n! ≤ 4/n
    ok = all(Fr(2**n, math.factorial(n)) <= Fr(4, n) for n in range(2, 400))
    check('M E01 估计 2^n/n!≤4/n（n≥2）', ok)
    # E11 推导：条件等价于 q^{n-2}(2-q)≤1，q=1.9 时 n=2..5 成立、n=6 不成立
    ok = all(1.9**(n - 2) * 0.1 <= 1 for n in range(2, 6)) and 1.9**4 * 0.1 > 1
    ok = ok and all(1.5**(n - 2) * 0.5 <= 1 for n in (2, 3)) and 1.5**2 * 0.5 > 1
    check('M E11 q^{n-2}(2-q)≤1 的检验', ok)
    # E06 换元：s=x+y≥1 时 S=(1+1/s)/2，与叉积公式一致
    ok = True
    for s in np.linspace(1, 50, 500):
        x, y = (s + 1 / s) / 2, (s - 1 / s) / 2
        S1 = abs(1 * (y - 1) - 1 * (x - 0)) / 2
        if abs(S1 - (1 + 1 / s) / 2) > 1e-12 or x < 1 - 1e-12 or y < -1e-12:
            ok = False
    check('M E06 S=(1+1/s)/2，s∈[1,+∞)', ok)
    # E08 坐标化：|a+b+c|^2=3+2√2 sin(θ+π/4)
    ok = all(abs((1 + math.cos(t))**2 + (1 + math.sin(t))**2 - (3 + 2 * math.sqrt(2) * math.sin(t + math.pi / 4))) < 1e-12
             for t in np.linspace(0, 2 * math.pi, 1000))
    check('M E08 辅助角公式化简', ok)
    # 板块一图：a_n=2+(-1)^n 2/n，ε=0.4，|a_n-2|<ε ⇔ n>5
    ok = all((abs(2 / n) < 0.4) == (n > 5) for n in range(1, 200))
    check('M 图1 带形区域：n>5', ok)


if __name__ == '__main__':
    for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, methods):
        f()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} PASS')
    sys.exit(1 if bad else 0)
