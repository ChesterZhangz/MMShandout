#!/usr/bin/env python3
"""第三课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发（枚举、构造满足条件的样本、精确分数运算、随机检验），
再与讲义答案比较；不复用讲义解答中的推导结论。运行：python3 checks/verify_mms2.py
"""
import math
import sys
from fractions import Fraction as Fr

import numpy as np

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def percentile(data, p):
    """教材定义：i=n·p%，非整数取第 ⌈i⌉ 项，整数取第 i、i+1 项的平均数。"""
    s = sorted(data)
    i = Fr(len(s)) * Fr(p) / 100
    if i.denominator == 1:
        k = int(i)
        return (s[k - 1] + s[k]) / 2
    return s[math.ceil(i) - 1]


def chi2(a, b, c, d):
    n = a + b + c + d
    return Fr(n * (a * d - b * c) ** 2, (a + b) * (c + d) * (a + c) * (b + d))


def corr(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def hist_quantile(edges, freqs, q):
    """组内均匀分布时累计频率达到 q 的点（二分法）。"""
    def F(x):
        tot = Fr(0)
        for k in range(len(freqs)):
            lo, hi = edges[k], edges[k + 1]
            if x >= hi:
                tot += freqs[k]
            elif x > lo:
                tot += freqs[k] * (x - lo) / (hi - lo)
        return tot
    lo, hi = Fr(edges[0]), Fr(edges[-1])
    for _ in range(80):
        mid = (lo + hi) / 2
        if F(mid) < q:
            lo = mid
        else:
            hi = mid
    return float(lo)


# ---------------------------------------------------------------- E01 2024长宁二模T15
def e01():
    data = [Fr(v) for v in ('9.6', '9.7', '9.5', '9.9', '9.4', '9.8', '9.3', '10.0')]
    bad = []
    for x in (65, 70, 75, 80):
        m = percentile(data, x)
        prob = Fr(sum(1 for v in data if v > m), len(data))
        if prob != Fr(1, 4):
            bad.append(x)
    check('E01 只有 x=80 不满足（选 D）', bad == [80], f'不满足：{bad}')


# ---------------------------------------------------------------- E02 2025杨浦一模T19（2）
def e02():
    sols = []
    for k in range(0, 1000):
        x = Fr(k, 100)
        if x >= 10:
            continue
        n = 100 - 32 - 13 - 11 - 4
        if n <= 0:
            continue
        vals = [x, Fr(17, 2), Fr(9), Fr(19, 2), Fr(10)]
        if max(vals) - min(vals) == 2:
            sols.append((x, n))
    x, n = sols[0]
    data = [x] * n + [Fr(17, 2)] * 32 + [Fr(9)] * 13 + [Fr(19, 2)] * 11 + [Fr(10)] * 4
    p40 = percentile(data, 40)
    check('E02 x=8，n=40，第 40 百分位数 8.25', sols == [(8, 40)] and p40 == Fr(33, 4), f'{sols}, {p40}')


# ---------------------------------------------------------------- E03 2025松江二模T19（1）
def e03():
    edges = [Fr(1), Fr(3, 2), Fr(2), Fr(5, 2), Fr(3), Fr(7, 2), Fr(4)]
    heights = [Fr(4, 100), Fr(12, 100), Fr(24, 100), Fr(40, 100), Fr(80, 100), Fr(40, 100)]
    freqs = [h / 2 for h in heights]
    mids = [(edges[k] + edges[k + 1]) / 2 for k in range(6)]
    mean = sum(m * f for m, f in zip(mids, freqs))
    med = hist_quantile(edges, freqs, Fr(1, 2))
    check('E03 频率之和为 1，平均数 3，中位数 3.125',
          sum(freqs) == 1 and mean == 3 and abs(med - 3.125) < 1e-12, f'{mean}, {med}')


# ---------------------------------------------------------------- E04 2024浦东一模T14
def e04():
    rng = np.random.default_rng(4)
    med_same = True
    for _ in range(2000):
        d = rng.choice(np.arange(-500, 500), size=10, replace=False).astype(float)
        s = np.sort(d)
        med_same &= np.median(d) == np.median(s[1:-1])
    d = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 100.0])
    t = d[1:-1]
    others_change = d.mean() != t.mean() and d.var() != t.var() and np.ptp(d) != np.ptp(t)
    check('E04 中位数一定相同；平均数、方差、极差可改变（选 C）', med_same and others_change,
          f'{d.mean()}→{t.mean()}, {d.var()}→{t.var()}')


# ---------------------------------------------------------------- E05 2025金山一模T19（3）
def e05():
    rng = np.random.default_rng(5)
    S = 880.0 - 95 - 81
    Q = 10 * (25 + 88 ** 2) - 95 ** 2 - 81 ** 2
    for _ in range(1000):
        six = list(rng.normal(88, 4, 6))
        s2 = S - sum(six)
        q2 = Q - sum(v * v for v in six)
        disc = 2 * q2 - s2 * s2
        if disc >= 0:
            a = (s2 + math.sqrt(disc)) / 2
            rest = np.array(six + [a, s2 - a])
            break
    full = np.append(rest, [95.0, 81.0])
    ok = abs(full.mean() - 88) < 1e-9 and abs(full.var() - 25) < 1e-8
    check('E05 构造的 10 个分数满足题设；剩余 8 个平均数 88、方差 19',
          ok and abs(rest.mean() - 88) < 1e-9 and abs(rest.var() - 19) < 1e-8, f'{rest.mean():.6f}, {rest.var():.6f}')


# ---------------------------------------------------------------- E06 2025崇明一模T19（1）（3）
def e06():
    A = np.array([[10.0, 10.0], [20.0, 10.0]])     # 10(a+b)=0.3；10(2a+b+0.065)=1
    a, b = np.linalg.solve(A, np.array([0.3, 1 - 0.65]))
    freqs = [10 * a, 10 * b, 0.45, 0.20, 10 * a]
    mean = sum(m * f for m, f in zip([55, 65, 75, 85, 95], freqs))
    check('E06(1) a=0.005，b=0.025，平均值 74.5',
          abs(a - 0.005) < 1e-12 and abs(b - 0.025) < 1e-12 and abs(mean - 74.5) < 1e-9)
    rng = np.random.default_rng(6)

    def sample(n, m, v):
        z = rng.normal(size=n)
        z = (z - z.mean()) / z.std()
        return m + math.sqrt(v) * z
    g2 = sample(int(round(40 * freqs[1])), 65, 40)
    g4 = sample(int(round(40 * freqs[3])), 83, 70)
    allv = np.concatenate([g2, g4])
    check('E06(2) 第二、四组共 18 人，平均数 73，方差 400/3',
          len(allv) == 18 and abs(allv.mean() - 73) < 1e-9 and abs(allv.var() - 400 / 3) < 1e-9, f'{allv.var():.6f}')


# ---------------------------------------------------------------- E07 2025徐汇二模T14
def e07():
    rng = np.random.default_rng(7)
    ok = True
    for _ in range(100):
        x = rng.normal(size=int(rng.integers(3, 15)))
        ok &= abs(corr(x, -x / 3 + 2) + 1) < 1e-12
    check('E07 点都在 y=-x/3+2 上时 r=-1（选 A）', ok)


# ---------------------------------------------------------------- E08 2024浦东二模T15
def e08():
    x = [4, 4, 4.6, 5, 5.2, 5.6, 6, 6.6, 7, 10]
    y = [3.5, 3, 2.7, 2.4, 2.5, 2, 1.5, 1.2, 1.2, 1]
    r_all, r_no = corr(x, y), corr(x[:-1], y[:-1])
    check('E08 去掉 A 后 r 由 -0.863 变为 -0.973，r 变小、|r| 变大（选 D）',
          r_all < 0 and r_no < r_all and abs(r_no) > abs(r_all) and round(r_all, 3) == -0.863 and round(r_no, 3) == -0.973,
          f'{r_all:.4f} → {r_no:.4f}')


# ---------------------------------------------------------------- E09 2024徐汇二模T14
def e09():
    x = np.array([1, 2, 3, 4, 5.0])
    y = np.array([0.5, 0.9, 1, 1.1, 1.5])
    a = (y.mean() - 0.34) / x.mean()          # 由最小二乘回归直线过样本中心
    slope = np.polyfit(x, y, 1)[0]
    pred8 = a * 8 + 0.34
    p40 = percentile([Fr(str(v)) for v in y], 40)
    r_all = corr(x, y)
    r_drop = corr(np.delete(x, 2), np.delete(y, 2))
    okA = abs(a - 0.22) < 1e-12 and abs(slope - 0.22) < 1e-12
    check('E09 A 错（a=0.22）、B 错（2.1）、C 错（0.95）、D 对（选 D）',
          okA and abs(pred8 - 2.1) < 1e-12 and p40 == Fr(19, 20) and abs(r_all - r_drop) < 1e-12,
          f'a={a}, ŷ(8)={pred8}, P40={p40}, r={r_all:.6f}/{r_drop:.6f}')


# ---------------------------------------------------------------- E10 2023长宁二模T19
def e10():
    M = 290.0
    lam = round(M / 9.6 - 1, 2)
    x5 = M / (1 + lam * math.exp(-0.31 * 5))
    check('E10(1) λ≈29.21，2023 年约 40.3 万辆', lam == 29.21 and round(x5, 1) == 40.3, f'{x5:.4f}')
    t = np.arange(5.0)
    X = np.array([9.6, 12.9, 17.1, 23.2, 31.4])
    u = np.log(M / X - 1)
    slope, inter = np.polyfit(t, u, 1)
    lam2, r2 = math.exp(inter), -slope
    check('E10(2) λ≈29.48，r≈0.32', round(lam2, 2) == 29.48 and round(r2, 2) == 0.32, f'{lam2:.4f}, {r2:.4f}')


# ---------------------------------------------------------------- E11 2025青浦二模T19（1）
def e11():
    x = chi2(45, 15, 35, 5)
    check('E11 χ²≈2.344<6.635，不能认为有关联', x < Fr(6635, 1000) and round(float(x), 3) == 2.344, f'{float(x):.5f}')


# ---------------------------------------------------------------- E12 2023黄浦二模T19
def e12():
    old = [Fr(5, 1000), Fr(35, 1000), Fr(35, 1000), Fr(20, 1000), Fr(5, 1000)]
    young = [Fr(5, 1000), Fr(25, 1000), Fr(325, 10000), Fr(325, 10000), Fr(5, 1000)]
    ok_sum = sum(old) * 10 == 1 and sum(young) * 10 == 1
    a = int(80 * 10 * (old[3] + old[4]))
    b = int(80 * 10 * (young[3] + young[4]))
    x = chi2(a, b, 80 - a, 80 - b)
    check('E12(1) 标兵 20、30 人，χ²=32/11<3.841', ok_sum and (a, b) == (20, 30) and x == Fr(32, 11) and x < Fr(3841, 1000))
    p1, p2 = Fr(a, 80), Fr(b, 80)
    p = next(Fr(k, 1000) for k in range(1001) if p1 * (1 - Fr(k, 1000)) + p2 * Fr(k, 1000) == Fr(3, 10))
    post = p * p2 / Fr(3, 10)
    check('E12(2) 35 周岁以下约占 40%，标兵中约占 50%', p == Fr(2, 5) and post == Fr(1, 2))


# ---------------------------------------------------------------- E13 2023嘉定二模T19
def e13():
    up = [37, 38, 38, 39, 40, 41, 41, 42, 42, 42, 43, 43, 44, 44, 45, 46, 51, 52, 52, 54]
    down = [36, 37, 38, 38, 38, 39, 40, 40, 41, 43, 43, 43, 43, 44, 44, 45, 45, 51, 57, 64]
    M = percentile(up + down, 50)
    a = sum(v > M for v in up)
    c = sum(v > M for v in down)
    x = chi2(a, 20 - a, c, 20 - c)
    check('E13 M=43；列联表 8,12,7,13；χ²=8/75<3.841',
          len(up) == len(down) == 20 and M == 43 and (a, c) == (8, 7) and x == Fr(8, 75) and x < Fr(3841, 1000))


def main():
    for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13):
        f()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
