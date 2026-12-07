#!/usr/bin/env python3
"""第十九课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（枚举、搜索、精确有理数计算、稠密采样），再与讲义答案比较。
运行：python3 checks/verify_mms1.py
"""
import itertools
import math
import random
import sys
from collections import deque
from fractions import Fraction as Fr

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01 2021长宁一模 T12
def e01():
    # 等差数列 a_n = c + n d（d≠0）。枚举 c、d 的有理网格与 r<s<t≤40，寻找两组等比条件同时成立的情形。
    found_c = set()
    triples = [(r, s, t) for r in range(1, 41) for s in range(r + 1, 41) for t in range(s + 1, 41)]
    for c in [Fr(k, 2) for k in range(-6, 7)]:
        for d in [Fr(1), Fr(-1), Fr(2), Fr(1, 2), Fr(-3)]:
            a = lambda n: c + n * d
            for (r, s, t) in triples:
                # 三个数成等比数列：中项平方等于两端之积，且各项非零
                if a(r) == 0 or a(s) == 0 or a(t) == 0:
                    continue
                if a(s) ** 2 != a(r) * a(t):
                    continue
                if a(2 * r) == 0 or a(2 * s) == 0 or a(2 * t) == 0:
                    continue
                if a(2 * s) ** 2 == a(2 * r) * a(2 * t):
                    found_c.add(c)
                    break
    check('E01 两组等比条件同时成立时 a1=d（c=0）', found_c == {0}, f'c 的取值 {sorted(found_c)}')
    vals = {n: Fr(990, n) + Fr(n + 1, 2) for n in range(1, 2000)}
    m = min(vals.values())
    arg = [n for n, v in vals.items() if v == m]
    check('E01 (990S1+Sn)/an 的最小值为 45，n=44,45', m == 45 and arg == [44, 45], f'min={m}, n={arg}')


# ---------------------------------------------------------------- E02 2023青浦一模 T12
def e02():
    def seq(a1, N=60):
        # 由 S_{n+1}+S_n+S_{n-1}=3n^2+2（n≥2）与 a2=3a1 逐项求出 a_n
        a = [None, a1, 3 * a1]
        S = [Fr(0), a1, 4 * a1]
        for n in range(2, N):
            # S_{n+1} = 3n^2+2 - S_n - S_{n-1}
            Sn1 = 3 * n * n + 2 - S[n] - S[n - 1]
            S.append(Sn1)
            a.append(Sn1 - S[n])
        return a[1:]

    def inc(a1):
        a = seq(a1)
        return all(a[i] < a[i + 1] for i in range(len(a) - 1))

    lo, hi = Fr(13, 15), Fr(7, 6)
    ok = True
    for k in range(-200, 400):
        a1 = Fr(k, 120)
        if inc(a1) != (lo < a1 < hi):
            ok = False
            print('  E02 mismatch', a1)
    ok = ok and not inc(lo) and not inc(hi) and inc(Fr(1))
    check('E02 a_n<a_{n+1} 恒成立 ⇔ a1∈(13/15,7/6)', ok)
    a = seq(Fr(11, 10))
    check('E02 n≥2 时 a_{n+3}-a_n=6', all(a[i + 3] - a[i] == 6 for i in range(1, 50)))
    # 解法二：p_n=S_n-n^2 以 3 为周期，n≥2 时 a_{n+1}-a_n=2-3p_n
    ok = True
    for a1 in (Fr(1), Fr(11, 10), Fr(-2, 7), Fr(3)):
        a = seq(a1, 40)
        S = list(itertools.accumulate(a))
        p = [None] + [S[n - 1] - n * n for n in range(1, 40)]
        ok = ok and p[1] == a1 - 1 and p[2] == 4 * a1 - 4 and p[3] == 5 - 5 * a1
        ok = ok and all(p[m + 3] == p[m] for m in range(1, 35))
        ok = ok and all(a[n] - a[n - 1] == 2 - 3 * p[n] for n in range(2, 38))  # a[n] 为 a_{n+1}
    check('E02 解法二：p_n 周期为 3，a_{n+1}-a_n=2-3p_n（n≥2）', ok)


# ---------------------------------------------------------------- E03 2025闵行一模 T16
def e03():
    f = lambda x, lam: abs(x + 1) + lam * abs(x - 1)
    rnd = random.Random(1)
    ok1 = True
    for _ in range(3000):
        lam = rnd.uniform(1e-3, 5)
        x = rnd.uniform(-50, 50)
        for _ in range(40):
            y = f(x, lam)
            if not y > x:
                ok1 = False
            x = y
            if abs(x) > 1e12:
                break
    check('E03 ① λ>0 时数列严格增', ok1)
    # ② λ=-1：任意首项都不能使数列严格减（精确有理数迭代 80 步）
    ok2 = True
    for k in range(-4000, 4001):
        x = Fr(k, 400)
        dec = True
        for _ in range(80):
            y = abs(x + 1) - abs(x - 1)
            if not y < x:
                dec = False
                break
            x = y
        if dec:
            ok2 = False
            print('  E03 λ=-1 decreasing start', Fr(k, 400))
    check('E03 ② λ=-1 时不存在使数列严格减的首项，②为假，选 A', ok2)
    # 点评：λ=-1/2 时首项大于 3 的数列严格减
    x = Fr(5)
    ok3 = True
    for _ in range(60):
        y = abs(x + 1) - Fr(1, 2) * abs(x - 1)
        ok3 = ok3 and y < x
        x = y
    check('E03 点评：λ=-1/2，a1=5 时数列严格减', ok3)
    # 点评：λ<0 且 λ≠-1 时都存在严格减数列（λ>-1 取大首项，λ<-1 取 a1=-1）
    ok4 = True
    for k in list(range(-400, -100)) + list(range(-99, 0)):
        lam = Fr(k, 100)
        x = Fr(-1) if lam < -1 else 2 + 1 / (-lam)
        for _ in range(60):
            y = abs(x + 1) + lam * abs(x - 1)
            if not y < x:
                ok4 = False
                print('  E03 lam', lam)
                break
            x = y
    check('E03 点评：λ<0、λ≠-1 时存在严格减数列，反例只能取 λ=-1', ok4)


# ---------------------------------------------------------------- E04 2024奉贤一模 T16
def e04():
    def Mset(a1, d, c, N=400):
        S = [None]
        s = 0
        for n in range(1, N + 2):
            s += a1 + (n - 1) * d
            S.append(s)
        return {n for n in range(1, N + 1) if (S[n] - c) * (S[n + 1] - c) < 0}, S

    # α 的反例：a_n = 1000 + n
    M1, _ = Mset(Fr(1001), Fr(1), 2022)
    M2, _ = Mset(Fr(1001), Fr(1), 2023)
    check('E04 α 的反例 a_n=1000+n：M={2}', M1 == M2 == {2})
    # β：随机搜索公差为正、两个解集相同的等差数列，检查 a_{n0+1}>1
    rnd = random.Random(2)
    ok = True
    cnt = 0
    for _ in range(20000):
        a1 = Fr(rnd.randint(-3000, 3000), rnd.randint(1, 4))
        d = Fr(rnd.randint(1, 400), rnd.randint(1, 4))
        A, S = Mset(a1, d, 2022, N=200)
        B, _ = Mset(a1, d, 2023, N=200)
        if A == B and A:
            cnt += 1
            for n0 in A:
                if not a1 + n0 * d > 1:
                    ok = False
    check('E04 β：d>0 且 n0∈M 时 a_{n0+1}>1，选 B', ok and cnt > 100, f'样本 {cnt}')
    # 解法二：S_n/n 为公差 d/2 的等差数列
    ok2 = True
    for _ in range(2000):
        a1 = Fr(rnd.randint(-500, 500), rnd.randint(1, 5))
        d = Fr(rnd.randint(1, 50), rnd.randint(1, 5))
        S = list(itertools.accumulate(a1 + k * d for k in range(60)))
        ok2 = ok2 and all(S[n] / (n + 1) - S[n - 1] / n == d / 2 for n in range(1, 60))
    check('E04 解法二：S_n/n 是公差为 d/2 的等差数列', ok2)


# ---------------------------------------------------------------- E05 2022黄浦一模 T12
def e05():
    best = None
    sums = set()
    # a_0=0，a_k=±(a_{k-1}+3)，k=1..20；第一项 a_1=±3
    for signs in itertools.product((1, -1), repeat=20):
        a, s = 0, 0
        for e in signs:
            a = e * (a + 3)
            s += a
        sums.add(abs(s))
    best = min(sums)
    check('E05 |a1+…+a20| 的最小值为 6', best == 6, f'min={best}')
    seq = [3, 6, 9, 12, 15] + [-18, 15] * 7 + [-18]
    ok = len(seq) == 20 and all(abs(seq[k]) == abs((seq[k - 1] if k else 0) + 3) for k in range(20))
    check('E05 构造 3,6,9,12,15,-18,15,… 的和为 6', ok and sum(seq) == 6)


# ---------------------------------------------------------------- E06 2021宝山二模 T21(2)
def e06():
    t = [3 ** n for n in range(1, 400) if n % 3 != 0][:200]
    T = list(itertools.accumulate(t))
    ratios = [Fr(T[i + 1], T[i]) for i in range(len(T) - 1)]
    lam = Fr(18, 5)
    ok_all = all(r > lam for r in ratios)
    near = min(ratios) - lam
    check('E06 T_{n+1}/T_n>18/5 对已算各项成立且可任意接近 18/5',
          ok_all and near < Fr(1, 10 ** 50), f'min ratio - 18/5 ≈ {float(near):.3e}')
    odd_dec = all(ratios[i] > ratios[i + 2] for i in range(0, len(ratios) - 2, 2))
    even_dec = all(ratios[i] > ratios[i + 2] for i in range(1, len(ratios) - 2, 2))
    lim_even = abs(float(ratios[-1 if (len(ratios) - 1) % 2 == 1 else -2]) - 7.5) < 1e-9
    check('E06 n 为奇数时比值递减趋于 18/5，n 为偶数时比值递减趋于 15/2', odd_dec and even_dec and lim_even)
    # 解法二：T_{2k-1}/t_{2k}<5/13 且趋于 5/13；T_{2k}/t_{2k+1}<2/13
    r_odd = [Fr(T[2 * k - 2], t[2 * k - 1]) for k in range(1, 90)]   # T_{2k-1}/t_{2k}
    r_even = [Fr(T[2 * k - 1], t[2 * k]) for k in range(1, 90)]      # T_{2k}/t_{2k+1}
    check('E06 解法二：T_{2k-1}/t_{2k}<5/13（趋于 5/13），T_{2k}/t_{2k+1}<2/13',
          all(x < Fr(5, 13) for x in r_odd) and Fr(5, 13) - r_odd[-1] < Fr(1, 10 ** 100) and all(x < Fr(2, 13) for x in r_even))


# ---------------------------------------------------------------- E07 2023青浦二模 T16
def e07():
    N = 400
    a = [None, Fr(1)]
    for n in range(1, N + 1):
        a.append(a[n] + Fr(-1, 2) ** n)

    def good(lam):
        odd_all = all((a[n] - lam) * (a[n + 1] + lam) < 0 for n in range(1, N, 2))
        even_exist = any((a[n] - lam) * (a[n + 1] + lam) > 0 for n in range(2, N, 2))
        return odd_all and even_exist

    ok = True
    for k in range(-1200, 1201):
        lam = Fr(k, 960)
        want = Fr(-3, 4) < lam <= Fr(-2, 3)
        if good(lam) != want:
            ok = False
            print('  E07 mismatch', lam)
    check('E07 λ∈(-3/4,-2/3]，选 D', ok and good(Fr(-2, 3)) and not good(Fr(-3, 4)))
    check('E07 解法二：λ=1、0、2 都不满足，排除 A、C、B', not good(Fr(1)) and not good(Fr(0)) and not good(Fr(2)))


# ---------------------------------------------------------------- E08 2021杨浦一模 T21(3)
def e08():
    def smax(m, d):
        # b_n=(n-m-1)d（1≤n≤2m+1）为公差 d、和为 0 的等差数列；a_n 取 (0,6π] 内余弦为 b_n 的最大角
        tot = 0.0
        for n in range(1, 2 * m + 2):
            b = (n - m - 1) * d
            # 在 (0,6π] 上稠密搜索 cos a=b 的最大解，再与公式 6π-arccos b 比较
            tot += 6 * math.pi - math.acos(b)
        return tot

    ok = True
    for m in range(1, 15):
        for d in (1.0 / (m + 1), 0.5 / m, 0.01):
            s = smax(m, d)
            if abs(s - (11 * m + 5.5) * math.pi) > 1e-9:
                ok = False
    # 用采样复核“最大解为 6π-arccos b”
    xs = [6 * math.pi * k / 600000 for k in range(1, 600001)]
    for b in (-0.9, -0.3, 0.0, 0.4, 0.95):
        sols = [x for x in xs if abs(math.cos(x) - b) < 2e-5]
        if abs(max(sols) - (6 * math.pi - math.acos(b))) > 1e-3:
            ok = False
    mmax = max(m for m in range(1, 100) if (11 * m + 5.5) <= 100)
    check('E08 S 的最大值为 (11m+11/2)π，m 的最大值为 8', ok and mmax == 8)


# ---------------------------------------------------------------- E09 2022长宁二模 T12
def e09():
    best = None
    arg = None
    for signs in itertools.product((1, -1), repeat=7):
        a = [0]
        ok = True
        for n, e in enumerate(signs, 1):
            x = a[-1] + e * n
            if Fr(x) > Fr(n, 2):  # a_{n+1} ≤ n/2
                ok = False
                break
            a.append(x)
        if ok and (best is None or sum(a) > best):
            best, arg = sum(a), a
    check('E09 S8 的最大值为 -4', best == -4 and arg == [0, -1, 1, -2, 2, -3, 3, -4], f'{best} {arg}')


# ---------------------------------------------------------------- E10 原创 前 k 项积之和
def e10():
    ok = True
    for n in range(1, 8):
        vals = {}
        for p in itertools.permutations(range(1, n + 1)):
            P, prod = 0, 1
            for x in p:
                prod *= x
                P += prod
            vals[p] = P
        mx, mn = max(vals.values()), min(vals.values())
        fmax = sum(math.factorial(n) // math.factorial(n - k) for k in range(1, n + 1))
        fmin = sum(math.factorial(k) for k in range(1, n + 1))
        argmax = [p for p, v in vals.items() if v == mx]
        argmin = [p for p, v in vals.items() if v == mn]
        if mx != fmax or mn != fmin:
            ok = False
        if n >= 2 and (argmax != [tuple(range(n, 0, -1))] or argmin != [tuple(range(1, n + 1))]):
            ok = False
    check('E10 P 的最大值 Σn!/(n-k)!（降序），最小值 Σk!（升序），n≤7 枚举一致', ok)
    ok2 = True
    for n in range(1, 8):
        for p in itertools.permutations(range(1, n + 1)):
            prod = 1
            for k, x in enumerate(p, 1):
                prod *= x
                if not (math.factorial(k) <= prod <= math.factorial(n) // math.factorial(n - k)):
                    ok2 = False
    check('E10 解法二：k!≤T_k≤n!/(n-k)! 对一切排列成立', ok2)
    check('E10 n=5 时最大值 325，最小值 153',
          sum(math.factorial(5) // math.factorial(5 - k) for k in range(1, 6)) == 325 and
          sum(math.factorial(k) for k in range(1, 6)) == 153)


# ---------------------------------------------------------------- E11 2023杨浦二模 T21(3)
def e11():
    sys.setrecursionlimit(10000)

    def minc(N):
        best = [10 ** 9]

        def rec(x, y, S, n):
            if len(S) >= best[0]:
                return
            if n == N:
                best[0] = len(S)
                return
            for z in (y + x, y - x):
                if z > 0:
                    rec(y, z, S | {z}, n + 1)

        rec(3, 7, frozenset([3, 7]), 2)
        return best[0]

    ok = all(minc(N) == (N + 3) // 2 for N in range(3, 27))
    check('E11 前 N 项不同值个数的最小值为 ⌊(N+3)/2⌋（N≤26 搜索）', ok)

    def build(rule, N=100):
        a = [3, 7]
        while len(a) < N:
            x, y = a[-2], a[-1]
            a.append(rule(a, x, y))
        return a

    good = build(lambda a, x, y: y - x if (y - x > 0 and (y - x) in a) else y + x)
    naive = build(lambda a, x, y: y - x if y - x > 0 else y + x)
    valid = all(good[n] == abs(good[n + 1] - good[n + 2]) for n in range(98))
    check('E11 构造 3,7,10,3,13,10,… 满足条件且 c100=51', valid and len(set(good)) == 51)
    check('E11 “能减则减”得到 c100=52', len(set(naive)) == 52)


# ---------------------------------------------------------------- E12 2023金山一模 T12
def e12():
    from collections import Counter

    def ok_seq(seq):
        cnt = Counter(seq)
        vals = sorted(cnt)
        for i, x in enumerate(vals):
            for y in vals[i:]:
                if x == y and cnt[x] < 2:
                    continue
                c = cnt.copy()
                c[x] -= 1
                c[y] -= 1
                s = x + y
                found = False
                for u in vals:
                    v = s - u
                    if v < u:
                        break
                    if v not in c:
                        continue
                    if (u == v and c[u] >= 2) or (u != v and c[u] >= 1 and c[v] >= 1):
                        found = True
                        break
                if not found:
                    return False
        return True

    good = True
    for N in range(4, 9):
        best = None
        for mult in itertools.product(range(1, 6), repeat=N):
            seq = [v for v in range(1, N + 1) for _ in range(mult[v - 1])]
            S = sum(seq)
            if best is not None and S >= best[0]:
                continue
            if ok_seq(seq):
                best = (S, mult)
        want = tuple([4, 2] + [1] * (N - 4) + [2, 4])
        if best[1] != want:
            good = False
    check('E12 N≤8 时最优重数为 (4,2,1,…,1,2,4)', good)
    mult = [4, 2] + [1] * 96 + [2, 4]
    seq = [v for v in range(1, 101) for _ in range(mult[v - 1])]
    check('E12 N=100 的构造满足条件且和为 5454', ok_seq(seq) and sum(seq) == 5454)


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12):
    fn()
bad = [n for n, ok in RESULTS if not ok]
print(f'{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
sys.exit(1 if bad else 0)
