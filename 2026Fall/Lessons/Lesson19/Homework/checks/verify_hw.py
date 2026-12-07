#!/usr/bin/env python3
"""第十九课课后作业（MMS1、MMS2）各题答案的独立验算.

运行：python3 -I verify_hw.py
每项检查打印 PASS；全部通过时以 0 退出.
"""
import itertools
import math
import sys
from fractions import Fraction as F

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


# ---------------------------------------------------------------- MMS1
# P01 2025黄浦一模·T12：a_n=(n+b)^2+b/2，min_{m>=1}(a_m+a_{m+1}+a_{m+2})=-7，求整数 b．
def p01_min(b, M=400):
    a = lambda n: F((n + b) ** 2) + F(b, 2)
    return min(a(m) + a(m + 1) + a(m + 2) for m in range(1, M))


sols = [b for b in range(-150, 151) if p01_min(b) == -7]
check("1  MMS1-P01 满足条件的整数 b 只有 -6", sols == [-6])
check("2  MMS1-P01 b=-6 时最小值在 m=5 取到且为 -7",
      (lambda b: (5 + b) ** 2 + (6 + b) ** 2 + (7 + b) ** 2 + F(3 * b, 2))(-6) == -7)
check("3  MMS1-P01 b>=-1 时方程 6b^2+27b+42=0 判别式为负", 27 ** 2 - 4 * 6 * 42 < 0)

# P02 2024徐汇一模·T16：① b_n=cos n-n/2 是 l 阶弱减数列当且仅当 l>=4；② c_n=an+(1-q^n)/(1-q)．
def weak(l, N=5000):
    return all(math.cos(n + l) - (n + l) / 2 <= math.cos(n) - n / 2 + 1e-12 for n in range(1, N))


check("4  MMS1-P02 ① l=1,2,3 不满足，l=4..12 满足（数值检查 n<5000）",
      [weak(l) for l in range(1, 13)] == [False] * 3 + [True] * 9)
check("5  MMS1-P02 ① 反例 b5>b4, b5>b3, b6>b3",
      math.cos(5) - math.cos(4) - 0.5 > 0 and math.cos(5) - math.cos(3) - 1 > 0
      and math.cos(6) - math.cos(3) - 1.5 > 0)


def exists_a(q, N=3000, cap=1e4):
    # c_{n+2}-c_n=2a+q^n(1+q)；存在 a 使其对一切 n 不大于 0，当且仅当 q^n(1+q) 有上界．
    # 逐项计算 q^n，超过 cap 视为无上界；有上界时取 a=-sup/2 即满足．
    p, sup = 1.0, -float("inf")
    for n in range(1, N):
        p *= q
        v = p * (1 + q)
        sup = max(sup, v)
        if sup > cap:
            return False
    return True


qs = [-3, -2, -1.5, -1.01, -1, -0.5, 0, 0.5, 0.99, 1.01, 1.5, 2, 3]
check("6  MMS1-P02 ② 存在 a 当且仅当 -1<=q<1（抽样，q≠1）",
      all(exists_a(q) == (-1 <= q < 1) for q in qs))
check("7  MMS1-P02 ① 中 l=4 时 b_{n+l}-b_n<=2-l/2<=0，l=3 时不成立；结合 ② 得答案 C",
      weak(4) and not weak(3) and all(exists_a(q) for q in (-1, 0, 0.5)))

# P03 2021嘉定一模·T11：a_n=a1(2-n)，k=(n^2-3n+4)/2，求 k-3n 最小值．
a1 = F(1)
d = -a1
ok = True
vals = []
for n in range(1, 60):
    Sn = n * a1 + F(n * (n - 1), 2) * d
    ks = [k for k in range(1, 3000) if (2 * k - 1) * (a1 + (k - 1) * d) == (2 * k - 1) * Sn]
    ok = ok and len(ks) == 1
    vals.append(ks[0] - 3 * n)
check("8  MMS1-P03 d=-a1 时对每个 n 恰有一个 k", ok)
check("9  MMS1-P03 k-3n 的最小值为 -8（n=4,5）",
      min(vals) == -8 and [n + 1 for n, v in enumerate(vals) if v == -8] == [4, 5])
# 必要性：a1>0,d<0，n=2 时存在 k 使 a_k=S_2 只能 d=-a1
cand = []
for A in range(1, 8):
    for D in range(-20, 0):
        A1, DD = F(A), F(D, 3)
        good = all(any(A1 + (k - 1) * DD == n * A1 + F(n * (n - 1), 2) * DD for k in range(1, 400))
                   for n in range(1, 8))
        if good:
            cand.append((A1, DD))
check("10 MMS1-P03 满足条件的 (a1,d) 均有 d=-a1（网格搜索）",
      len(cand) > 0 and all(dd == -aa for aa, dd in cand))

# P04 2021徐汇一模·T21（3）：d_{i+1}>d_i 对 i=1..m-2 成立的 λ 范围 (1/3,1)．
def p04_ok(lam, m):
    a = [F(1)]
    for _ in range(m - 1):
        a.append(lam * a[-1] + F(2, 3))
    dd = [max(a[:i]) - min(a[i:]) for i in range(1, m)]
    return all(dd[i + 1] > dd[i] for i in range(m - 2))


lams = [F(k, 60) for k in range(1, 121)]
good = all(p04_ok(l, m) == (F(1, 3) < l < 1) for l in lams for m in (3, 4, 6, 9))
check("11 MMS1-P04 λ∈(1/3,1) 当且仅当条件成立（λ=k/60，m=3,4,6,9）", good)

# P05 2026徐汇一模·T12：k 的最大值为 6．
def all_ok(k):
    for ds in itertools.product([1, 2], repeat=9):
        a = [0]
        for x in ds:
            a.append(a[-1] + x)
        if sum(a[:k]) > sum(a[k:]):
            return False
    return True


check("12 MMS1-P05 k=1..6 对所有数列成立，k=7,8,9 不成立",
      [all_ok(k) for k in range(1, 10)] == [True] * 6 + [False] * 3)
seq = [0, 2, 4, 6, 7, 8, 9, 10, 11, 12]
check("13 MMS1-P05 反例数列 0,2,4,6,7,…,12 使 L7=36>33，L8=46>23，L9=57>12",
      (sum(seq[:7]), sum(seq[7:])) == (36, 33) and (sum(seq[:8]), sum(seq[8:])) == (46, 23)
      and (sum(seq[:9]), sum(seq[9:])) == (57, 12))

# P06 2021杨浦二模·T21（3）：T_2021 最大值 2^{-1020100}．
def logT(a, N):
    # 返回 (符号, log2|T_N|)，b1=1
    sign, lg, lb, sb = 1, 0.0, 0.0, 1
    for n in range(1, N + 1):
        if n >= 2:
            c = abs(F(a[n - 2], 2) - F(a[n - 1], 4))
            if c == 0:
                return None
            sb *= (-1) ** (n - 1)
            lb += math.log2(c)
        sign *= sb
        lg += lb
    return sign, lg


best = {}
for N in (3, 5, 7, 9):
    bestv = None
    for a in itertools.product([0, 1, 2], repeat=N):
        r = logT(list(a), N)
        if r is None:
            continue
        v = r[1] if r[0] > 0 else None
        if v is not None and (bestv is None or v > bestv):
            bestv = v
    best[N] = bestv
check("14 MMS1-P06 小规模穷举：T_N（N=3,5,7,9）的最大值为 2^{-((N-1)/2)^2}",
      all(abs(best[N] + ((N - 1) // 2) ** 2) < 1e-9 for N in best))
pat = [2 if n % 2 == 1 else 0 for n in range(1, 2023)]
r = logT(pat, 2021)
check("15 MMS1-P06 a_n=2,0,2,0,… 时 T_2021=2^{-1020100}，且 1010^2=1020100",
      r[0] == 1 and abs(r[1] + 1020100) < 1e-6 and 1010 ** 2 == 1020100)
ok = all(abs(F(x, 2) - F(y, 4)) * abs(F(y, 2) - F(z, 4)) <= F(1, 2)
         for x in range(3) for y in range(3) for z in range(3))
check("16 MMS1-P06 c_k c_{k+1}<=1/2 对一切取值成立", ok)

# ---------------------------------------------------------------- MMS2
# P01 2024青浦一模·T11：S_{n+30}-S_n=225 的正整数 n．
g = lambda n: sum(abs(i - 18) for i in range(n + 1, n + 31))
check("17 MMS2-P01 g(n)=225 的正整数解为 n=2,3，且 225 为 g 的最小值",
      [n for n in range(1, 500) if g(n) == 225] == [2, 3] and min(g(n) for n in range(1, 500)) == 225)

# P02 2026黄浦一模·T15：答案 D．
a = [-F(1, 2 ** n) for n in range(1, 60)]
S = list(itertools.accumulate(a))
check("18 MMS2-P02 a_n=-(1/2)^n 严格增且 |S_n|<1",
      all(a[i + 1] > a[i] for i in range(len(a) - 1)) and all(abs(s) < 1 for s in S))
ok = True
for a1_ in (-100, -5, 0, 3):
    for d_ in (0.01, 0.5, 1, 7):
        # 公差为正时 S_n 无上界：存在 n 使 S_n>10^4
        ok = ok and any(n * a1_ + n * (n - 1) / 2 * d_ > 1e4 for n in range(1, 100000))
check("19 MMS2-P02 严格增等差数列（抽样）的 S_n 无界，①为假", ok)

# P03 2022长宁一模·T10：S_n 最小值 -12（原卷答案 -49/4 有误）．
sols = []
for A3 in (F(-2), F(0)):
    for A4 in (F(-10), F(0)):
        dd = A4 - A3
        if dd == 0:
            continue
        if 7 * A4 in (-10, 0) and 5 * A3 in (-10, 0) and A4 in (-10, 0):
            sols.append((A3 - 2 * dd, dd))
# 也对 a3 的所有可能（5a3∈{-10,0}）穷举
check("20 MMS2-P03 满足条件的等差数列唯一：a1=-6，d=2", sols == [(-6, 2)])
Sn = lambda n: n * (-6) + n * (n - 1)
check("21 MMS2-P03 S_n 的最小值为 -12（n=3,4），不等于 -49/4",
      min(Sn(n) for n in range(1, 200)) == -12 and [n for n in range(1, 200) if Sn(n) == -12] == [3, 4])

# P04 2023浦东一模·T17：a_n=5-n，S_n 在 n=4,5 取最大值 10．
dd = [x for x in (F(-1), F(0)) if (4 + 2 * x) ** 2 == 4 * (4 + 3 * x)]
check("22 MMS2-P04 (4+2d)^2=4(4+3d) 的根为 d=-1 与 d=0（舍去 d=0）", dd == [-1, 0])
Sn = lambda n: sum(5 - k for k in range(1, n + 1))
check("23 MMS2-P04 S_n 最大值 10，取到于 n=4,5",
      max(Sn(n) for n in range(1, 100)) == 10 and [n for n in range(1, 100) if Sn(n) == 10] == [4, 5])

# P05 2021奉贤二模·T8：q=2．
def p05_ok(q, N=80):
    a = [F(1)]
    S = [F(1)]
    for n in range(1, N):
        S.append(q * S[-1] + S[0])
        a.append(S[-1] - S[-2])
    return all(S[n] <= 4 * a[n - 1] for n in range(1, N))


qs = [F(k, 20) for k in range(21, 120)]
check("24 MMS2-P05 q∈(1,6) 的格点中只有 q=2 满足条件", [q for q in qs if p05_ok(q)] == [2])

# P06 2021崇明一模·T21（1）（2）：(3,5)；(0,8/27)．
def isP(seq):
    return all(seq[k] > sum(seq[:k]) for k in range(1, len(seq)))


xs = [F(k, 100) for k in range(0, 800)]
X = [x for x in xs if isP([1, 2, x, 8])]
check("25 MMS2-P06 (a) x 的范围为 (3,5)", min(X) > 3 and max(X) < 5 and F(301, 100) in X and F(499, 100) in X)
Ds = [F(k, 2700) for k in range(-3000, 3000)]
DG = [dd for dd in Ds if isP([-1 + k * dd for k in range(10)])]
check("26 MMS2-P06 (b) d 的范围为 (0,8/27)",
      min(DG) > 0 and max(DG) < F(8, 27) and F(1, 2700) in DG and F(799, 2700) in DG
      and not isP([-1 + k * F(8, 27) for k in range(10)]))
ek = [F(2 * (k - 1), k * (k - 3)) for k in range(4, 10)]
check("27 MMS2-P06 (b) e_k=2(k-1)/(k(k-3)) 在 k=4..9 上严格减，最小为 8/27",
      all(ek[i + 1] < ek[i] for i in range(len(ek) - 1)) and ek[-1] == F(8, 27))

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed.")
sys.exit(1 if failed else 0)
