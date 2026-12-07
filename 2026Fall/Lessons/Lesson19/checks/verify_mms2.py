#!/usr/bin/env python3
"""第十九课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发（枚举、搜索、精确有理数计算、稠密采样），再与讲义答案比较。
运行：python3 checks/verify_mms2.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01 2024普陀一模 T9
def e01():
    a = [None, Fr(12)]
    for n in range(1, 3000):
        a.append(a[n] + 2 * n)
    vals = {n: a[n] / n for n in range(1, 3000)}
    m = min(vals.values())
    arg = [n for n, v in vals.items() if v == m]
    check('E01 a_n/n 的最小值为 6（n=3,4）', m == 6 and arg == [3, 4], f'{m} {arg}')

# ---------------------------------------------------------------- E02 2023青浦二模 T10
def e02():
    def good(a):
        t = [a * n * n + n for n in range(1, 400)]
        inc = all(t[i] < t[i + 1] for i in range(5))      # a1<…<a6
        dec = all(t[n - 1] > t[n] for n in range(9, 398))  # n≥9 时 a_n>a_{n+1}
        return inc and dec

    ok = True
    for k in range(-3000, 1001):
        a = Fr(k, 20000)
        if good(a) != (Fr(-1, 11) < a < Fr(-1, 19)):
            ok = False
            print('  E02 mismatch', a)
    check('E02 a∈(-1/11,-1/19)', ok and not good(Fr(-1, 11)) and not good(Fr(-1, 19)))

# ---------------------------------------------------------------- E03 2022金山一模 T11
def e03():
    # 由 b_n+b_{n+1}+b_{n+2}=0 对一切 n 成立确定 ω：在 (0,2π) 上稠密采样
    good = []
    for k in range(1, 200000):
        w = 2 * math.pi * k / 200000
        if all(abs(math.cos(w * n) + math.cos(w * (n + 1)) + math.cos(w * (n + 2))) < 1e-4 for n in range(1, 8)):
            good.append(w)
    ws = sorted(set(round(w, 3) for w in good))
    ok_w = all(abs(w - 2 * math.pi / 3) < 1e-3 or abs(w - 4 * math.pi / 3) < 1e-3 for w in ws) and ws
    check('E03 ω∈(0,2π) 时 ω=2π/3 或 4π/3', bool(ok_w), f'{ws}')
    b = [None] + [[-1, -1, 2][(n - 1) % 3] for n in range(1, 2022)]
    # 精确计算 T_n（整数），在 1≤n≤2021 中找最小值
    T, vals = 1, {}
    for n in range(1, 2022):
        T *= b[n]
        vals[n] = T
    m = min(vals.values())
    best = ([n for n, v in vals.items() if v == m][0], (-1 if m < 0 else 1, abs(m).bit_length() - 1))
    check('E03 T_n 在 n=2020 时取最小值 -2^673', best == (2020, (-1, 673)), f'{best}')
    ok = all(vals[3 * k] == 2 ** k and vals[3 * k + 1] == -2 ** k and vals[3 * k + 2] == 2 ** k
             for k in range(1, 673)) and vals[2020] == -2 ** 673 and 3 * 673 + 1 == 2020
    check('E03 解法二：T_3k=2^k，T_3k+1=-2^k，T_3k+2=2^k', ok)

# ---------------------------------------------------------------- E04 2023闵行一模 T17
def e04():
    sols = []
    for k in range(-400, 401):
        d = Fr(k, 20)
        a = lambda n: 25 + (n - 1) * d
        if a(2) != a(1) and a(11) ** 2 == a(1) * a(13):
            sols.append(d)
    S = [sum(27 - 2 * k for k in range(1, n + 1)) for n in range(1, 60)]
    check('E04 d=-2，a_n=27-2n，S_n 的最大值为 169（n=13）',
          sols == [-2] and max(S) == 169 and S.index(169) + 1 == 13 and S.count(169) == 1)

# ---------------------------------------------------------------- E05 2024黄浦二模 T10
def e05():
    rnd = random.Random(3)
    res = set()
    cnt = 0
    while cnt < 3000:
        a1 = Fr(rnd.randint(-500, 500), rnd.randint(1, 9))
        d = Fr(rnd.randint(-60, 60), rnd.randint(1, 9))
        if d == 0:
            continue
        a = lambda n: a1 + (n - 1) * d
        if not a(9) * a(10) < 0:
            continue
        cnt += 1
        S = [None] + list(itertools.accumulate(a(n) for n in range(1, 31)))
        best = max(abs(S[m] - S[n]) for m in range(1, 31) for n in range(1, 31))
        pairs = {abs(m - n) for m in range(1, 31) for n in range(1, 31) if abs(S[m] - S[n]) == best}
        res |= pairs
    check('E05 |m0-n0|=21', res == {21}, f'{res}')
    ok2 = True
    for _ in range(3000):
        a1 = rnd.uniform(-500, 500)
        d = rnd.uniform(-60, 60)
        if abs(d) < 1e-6 or not (a1 + 8 * d) * (a1 + 9 * d) < 0:
            continue
        axis = 0.5 - a1 / d
        ok2 = ok2 and 8.5 < axis < 9.5 and abs(30 - axis) > 20 and abs(1 - axis) < 9
    check('E05 解法二：对称轴在 (17/2,19/2) 内', ok2)

# ---------------------------------------------------------------- E06 2022崇明二模 T15
def e06():
    okA = okB = okD = False
    okC = True
    for k in list(range(-99, 0)) + list(range(1, 100)):
        q = Fr(k, 100)
        S = list(itertools.accumulate(2 * q ** n for n in range(0, 300)))
        lim = Fr(2) / (1 - q)
        if not all(S[i] < S[i + 1] for i in range(len(S) - 1)):
            okA = True   # 找到“S_n 严格增”的反例
        if not all(S[i] > S[i + 1] for i in range(len(S) - 1)):
            okB = True
        # 最小项：q>0 时为 S_1，q<0 时为 S_2；检查其不大于全部项（含极限）
        m = S[0] if q > 0 else S[1]
        okC = okC and all(m <= s for s in S) and m <= lim
        # 最大项：q>0 时 S_n 严格增，上确界 2/(1-q) 不可取
        if q > 0 and all(S[i] < S[i + 1] for i in range(len(S) - 1)) and all(s < lim for s in S):
            okD = True
    check('E06 A、B 有反例，C 恒成立，D 有反例，选 C', okA and okB and okC and okD)
    Sp = list(itertools.accumulate(2 * Fr(1, 2) ** n for n in range(0, 200)))
    Sm = list(itertools.accumulate(2 * Fr(-1, 2) ** n for n in range(0, 200)))
    check('E06 解法二：q=1/2 时严格增且 S_n<4，q=-1/2 时 S_1>S_2',
          all(Sp[i] < Sp[i + 1] < 4 for i in range(199)) and 4 - Sp[-1] < Fr(1, 10 ** 50) and Sm[0] > Sm[1])


# ---------------------------------------------------------------- E07 2024青浦一模 T11
def e07():
    a = lambda k: abs(k - 18)
    S = [0]
    for i in range(1, 400):
        S.append(S[-1] + a(i))
    sol = [n for n in range(1, 300) if S[n + 30] - S[n] == 225]
    W = {n: S[n + 30] - S[n] for n in range(1, 300)}
    ok_diff = all(W[n + 1] - W[n] == (2 * n - 4 if n <= 17 else 30) for n in range(1, 250))
    check('E07 S_{n+30}-S_n=225 当且仅当 n=2 或 3；W_n 的最小值为 225', sol == [2, 3] and min(W.values()) == 225 and ok_diff, f'{sol}')
    ok2 = all((sum(abs(n + i - 18) + abs(n + 31 - i - 18) for i in range(1, 16)) == W[n]) and W[n] >= 225 for n in range(1, 200))
    check('E07 解法二：配对和不小于 31-2i，求和得下界 225', ok2 and sum(31 - 2 * i for i in range(1, 16)) == 225)

# ---------------------------------------------------------------- E08 2022闵行二模 T18
def e08():
    # 由平均值条件解出 a1、d
    sols = [(a1, d) for a1 in [Fr(k, 4) for k in range(-40, 41)] for d in [Fr(k, 4) for k in range(-40, 41)]
            if 4 * a1 + 6 * d == 16 and 4 * a1 + 22 * d == 48]
    ok1 = sols == [(1, 2)] and all(sum(1 + 2 * (k - 1) for k in range(1, n + 1)) == n * n for n in range(1, 100))
    r = [Fr(2 * n + 1, 2 * n - 1) for n in range(1, 5000)]
    exist = False
    for k in range(-400, 801):
        t = Fr(k, 100)
        if all(abs(x - t) < 1 for x in r):
            exist = True
    check('E08 S_n=n^2；不存在 t 使 |a_{n+1}/a_n - t|<1 恒成立', ok1 and not exist)


# ---------------------------------------------------------------- E09 2021崇明一模 T21(1)(2)
def e09():
    def isP(seq):
        return all(seq[k] > sum(seq[:k]) for k in range(1, len(seq)))
    ok1 = all(isP([1, 2, Fr(k, 100), 8]) == (3 < Fr(k, 100) < 5) for k in range(-200, 1000))
    check('E09 (1) x∈(3,5)', ok1)
    def good(d):
        return isP([-1 + k * d for k in range(10)])
    ok2 = True
    for k in range(-3000, 3001):
        d = Fr(k, 5000)
        if good(d) != (0 < d < Fr(8, 27)):
            ok2 = False
            print('  E09 mismatch', d)
    check('E09 (2) d∈(0,8/27)，端点均不可取', ok2 and not good(Fr(8, 27)) and not good(Fr(0)))
    g = lambda k: Fr(2 * (k - 1), k * (k - 3))
    ok3 = all(g(k) > g(k + 1) for k in range(4, 9)) and g(9) == Fr(8, 27)
    h = lambda k, d: -d / 2 * k * k + (Fr(3, 2) * d + 1) * k - 1
    ok3 = ok3 and all(h(k, Fr(1, 7)) == (-1 + k * Fr(1, 7)) - sum(-1 + j * Fr(1, 7) for j in range(k)) for k in range(1, 10))
    ok3 = ok3 and all(g(k) - g(k + 1) == Fr(2 * (k * k - k + 2), k * (k + 1) * (k - 3) * (k - 2)) for k in range(4, 9))
    check('E09 解法一 g(k) 严格减、g(9)=8/27；解法二 h(9)=8-27d', ok3 and all(h(9, Fr(j, 13)) == 8 - 27 * Fr(j, 13) for j in range(-5, 6)))

# ---------------------------------------------------------------- E10 2022浦东二模 T21(2)
def e10():
    u = [None] + [(-1) ** n * (2022 - n) for n in range(1, 2023)]

    def good(B):
        return all(abs(u[n] - B) > abs(u[n + 1] - B) for n in range(1, 2022))

    ok = True
    for k in range(-300, 301):
        B = Fr(k, 200)
        if good(B) != (Fr(-1, 2) < B < Fr(1, 2)):
            ok = False
            print('  E10 mismatch', B)
    check('E10 B∈(-1/2,1/2)', ok)
    ok2 = all(Fr(u[n] + u[n + 1], 2) == Fr((-1) ** n, 2) for n in range(1, 2022))
    ok2 = ok2 and all((u[n] < 0 <= u[n + 1]) if n % 2 else (u[n + 1] < 0 < u[n]) for n in range(1, 2022))
    rnd = random.Random(5)
    for _ in range(3000):
        B = Fr(rnd.randint(-4000, 4000), 1000)
        n = rnd.randint(1, 2021)
        mid = Fr(u[n] + u[n + 1], 2)
        side = (B - mid) * (u[n + 1] - mid) > 0
        ok2 = ok2 and (side == (abs(u[n + 1] - B) < abs(u[n] - B)))
    check('E10 解法二：中点为 (-1)^n/2，距离比较等价于位于中点靠 u_{n+1} 的一侧', ok2)


# ---------------------------------------------------------------- E11 2024金山一模 T18
def e11():
    a = [None, Fr(2)]
    for n in range(1, 40):
        # log2 a_{n+1} = 1 + log2 a_n
        a.append(Fr(2) ** (1 + int(math.log2(a[n]))))
    ok1 = a[10] == 1024 and all(a[n] == 2 ** n for n in range(1, 40))
    def inc(lam):
        c = [a[n] + lam / a[n] for n in range(1, 40)]
        return all(c[i] < c[i + 1] for i in range(len(c) - 1))
    ok2 = True
    for k in range(-400, 1201):
        lam = Fr(k, 100)
        if inc(lam) != (lam < 8):
            ok2 = False
            print('  E11 mismatch', lam)
    check('E11 a_10=1024；λ<8（λ=8 时 c_1=c_2）', ok1 and ok2 and not inc(Fr(8)) and inc(Fr(6)))


# ---------------------------------------------------------------- E12 2010上海高考 T20
def e12():
    # 由 S_{n-1}+a_n=n-5a_n-85 逐项解出 6a_n=n-85-S_{n-1}（精确有理数，S_0=0）
    a, S = [None], [Fr(0)]
    for n in range(1, 60):
        an = (Fr(n - 85) - S[-1]) / 6
        a.append(an)
        S.append(S[-1] + an)
    ok1 = a[1] == -14 and all(a[n] - 1 == Fr(5, 6) * (a[n - 1] - 1) for n in range(2, 60))
    ok2 = all(S[n] == n - 90 + 75 * Fr(5, 6) ** (n - 1) for n in range(1, 60))
    m = min(S[1:])
    arg = [n for n in range(1, 60) if S[n] == m]
    check('E12 {a_n-1} 为公比 5/6 的等比数列，S_n=n-90+75(5/6)^{n-1}，n=15 时最小',
          ok1 and ok2 and arg == [15] and a[15] < 0 < a[16], f'{arg}')


# ---------------------------------------------------------------- E13 2024虹口二模 T17
def e13():
    sols = [(a1, d) for a1 in range(-20, 21) for d in range(-20, 21) if a1 + d == 5 and a1 + 8 * d + 7 == 2 * (a1 + 5 * d)]
    a = lambda n: 3 + 2 * (n - 1)
    S = list(itertools.accumulate(a(n + 1) ** 2 - a(n) ** 2 for n in range(1, 100)))
    mmin = next(i + 1 for i, s in enumerate(S) if s > 432)
    ok = sols == [(3, 2)] and mmin == 10 and S[8] == 432
    ok = ok and all(S[m - 1] == (2 * m + 3) ** 2 - 9 == 4 * m * m + 12 * m for m in range(1, 100))
    check('E13 a_n=2n+1，S_m=(2m+3)^2-9，S_9=432，m 的最小值为 10', ok)


# ---------------------------------------------------------------- E14 原创 错位相减
def e14():
    a, S = [None], [Fr(0)]
    for n in range(1, 80):
        an = S[-1] + 2   # 由 S_{n-1}+a_n=2a_n-2 得 a_n=S_{n-1}+2（n=1 时 S_0=0）
        a.append(an)
        S.append(S[-1] + an)
    ok1 = all(S[n] == 2 * a[n] - 2 for n in range(1, 80)) and all(a[n] == 2 ** n for n in range(1, 80))
    T = list(itertools.accumulate(Fr(n, a[n]) for n in range(1, 80)))
    ok2 = all(T[n - 1] == 2 - Fr(n + 2, 2 ** n) for n in range(1, 80))
    ok3 = all(T[i] < T[i + 1] for i in range(len(T) - 1)) and T[0] == Fr(1, 2) and all(t < 2 for t in T) and 2 - T[-1] < Fr(1, 10 ** 20)
    c = lambda n: Fr(n + 2, 2 ** n)
    ok4 = all(c(n - 1) - c(n) == Fr(n, 2 ** n) for n in range(1, 80)) and c(0) == 2
    check('E14 a_n=2^n，T_n=2-(n+2)/2^n，T_n∈[1/2,2)：λ 最大 1/2，μ 最小 2', ok1 and ok2 and ok3 and ok4)


# ---------------------------------------------------------------- E15 2021闵行一模 T9
def e15():
    def f(x):
        if x < 2:
            return 15 - abs(x - 1)
        return f(x - 2) - 2
    a = []
    for n in range(1, 30):
        xs = [2 * n - 2 + Fr(k, 200) for k in range(0, 400)]
        a.append(max(f(x) for x in xs))
    S = list(itertools.accumulate(a))
    check('E15 a_n=17-2n，S_n 的最大值为 64（n=8）', a == [17 - 2 * n for n in range(1, 30)] and max(S) == 64 and S.index(64) == 7)


# ---------------------------------------------------------------- E16 2022普陀二模 T15
def e16():
    def seq(a1, N=2030):
        # S_{n+1}+S_n=n：S_1=a1，S_{n+1}=n-S_n
        S = [None, Fr(a1)]
        for n in range(1, N):
            S.append(n - S[n])
        a = [None, S[1]] + [S[n] - S[n - 1] for n in range(2, N + 1)]
        return S, a
    # A：a_1=1 时 a_2+a_1=0，a_3+a_2=1，不是常数列
    S, a = seq(1)
    A = all(a[n + 1] + a[n] == a[2] + a[1] for n in range(1, 50))
    # B：a_1=0.1<1/3 时不严格增
    S, a = seq(Fr(1, 10))
    B = all(a[n] < a[n + 1] for n in range(1, 50))
    S, a = seq(-1)
    C = S[2022] == 1013
    S1012 = S[2022]
    S, a = seq(1)
    D = min(a[1:2000]) == -1
    # B 对每个 a_1<1/3 都不成立：a_4=a_2
    Ball = all(seq(Fr(k, 30), 10)[1][4] == seq(Fr(k, 30), 10)[1][2] for k in range(-60, 10))
    check('E16 A、B、C 错（S_2022=1012），D 对，选 D', (not A) and (not B) and (not C) and D and S1012 == 1012 and Ball)


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, e15, e16):
    fn()
bad = [n for n, ok in RESULTS if not ok]
print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
sys.exit(1 if bad else 0)
