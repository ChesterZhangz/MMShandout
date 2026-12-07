#!/usr/bin/env python3
"""第三课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（枚举、构造满足条件的样本、精确分数运算、随机检验），
再与讲义答案比较；不复用讲义解答中的推导结论。运行：python3 checks/verify_mms1.py
"""
import math
import random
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


def pvar(data):
    m = sum(data) / len(data)
    return sum((v - m) ** 2 for v in data) / len(data)


def chi2(a, b, c, d):
    n = a + b + c + d
    return Fr(n * (a * d - b * c) ** 2, (a + b) * (c + d) * (a + c) * (b + d))


def chi2_tail(x):
    """自由度为 1 的 χ² 分布：P(χ²≥x)=erfc(√(x/2))。"""
    return math.erfc(math.sqrt(x / 2))


def reg(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    xb, yb = x.mean(), y.mean()
    lxy = ((x - xb) * (y - yb)).sum()
    lxx = ((x - xb) ** 2).sum()
    lyy = ((y - yb) ** 2).sum()
    b = lxy / lxx
    return b, yb - b * xb, lxy / math.sqrt(lxx * lyy), ((y - (yb - b * xb) - b * x) ** 2).sum()


# ---------------------------------------------------------------- 临界值表
def critical_table():
    table = {0.10: 2.706, 0.05: 3.841, 0.025: 5.024, 0.01: 6.635, 0.005: 7.879, 0.001: 10.828}
    ok = all(abs(chi2_tail(x) - a) / a < 0.002 for a, x in table.items())
    check('临界值表：P(χ²≥x_α)≈α（自由度 1）', ok)


# ---------------------------------------------------------------- E01 2025浦东二模T9
def e01():
    known = [Fr(v) for v in (5, 6, 6, 7, 7, 7, 8, 9, 9)]
    cands = sorted(set([Fr(k, 100) for k in range(0, 1301)]))
    sols = [x for x in cands if percentile(known + [x], 25) == x]
    ok = sols == [6]
    var = pvar(known + [Fr(6)])
    check('E01 遗失成绩唯一为 6，方差 1.6', ok and var == Fr(8, 5), f'解 {sols}，方差 {var}')


# ---------------------------------------------------------------- E02 2023崇明二模T19（3）改编
def e02():
    heights = [Fr(2, 100), Fr(4, 100), Fr(6, 100), Fr(5, 100), Fr(3, 100)]
    freqs = [h * 5 for h in heights]
    edges = [0, 5, 10, 15, 20, 25]
    # 第 75 百分位数：累计频率函数（组内均匀）的 0.75 分位，二分求根
    def F(x):
        tot = Fr(0)
        for k in range(5):
            lo, hi = edges[k], edges[k + 1]
            if x >= hi:
                tot += freqs[k]
            elif x > lo:
                tot += freqs[k] * Fr(x - lo) / (hi - lo)
        return tot
    lo, hi = Fr(0), Fr(25)
    for _ in range(60):
        mid = (lo + hi) / 2
        if F(mid) < Fr(3, 4):
            lo = mid
        else:
            hi = mid
    check('E02(1) 第 75 百分位数估计值 18 千步', abs(float(lo) - 18) < 1e-9, f'{float(lo):.6f}')
    counts = [int(f * 200) for f in freqs]
    # 由大到小排名：先排最高组
    ranks = []
    for k in reversed(range(5)):
        ranks += [k] * counts[k]
    g_jia, g_yi = ranks[68 - 1], ranks[142 - 1]
    jia = [8566, 19891, 16820, 5207, 13022, 11860, 15524]
    yi = [11845, 10577, 9780, 4872, 17022, 9655, 12396]
    days = [d + 1 for d in range(7)
            if edges[g_jia] * 1000 <= jia[d] < edges[g_jia + 1] * 1000
            and edges[g_yi] * 1000 <= yi[d] < edges[g_yi + 1] * 1000]
    check('E02(2) 唯一符合的日期为 3 月 3 日', days == [3], f'甲组 {g_jia}，乙组 {g_yi}，日期 {days}')


# ---------------------------------------------------------------- E03 2025黄浦一模T19（3）
def e03():
    rng = np.random.default_rng(1)
    target_sum = 32 * 161.0
    target_sq = 32 * (23.6875 + 161.0 ** 2)
    for _ in range(1000):
        others = list(rng.normal(161, 3, 29))
        S = target_sum - 156 - sum(others)
        Q = target_sq - 156 ** 2 - sum(v * v for v in others)
        disc = 2 * Q - S * S          # a+b=S，a²+b²=Q
        if disc >= 0:
            a = (S + math.sqrt(disc)) / 2
            b = S - a
            wrong = np.array([156.0] + others + [a, b])
            break
    ok_wrong = abs(wrong.mean() - 161) < 1e-9 and abs(wrong.var() - 23.6875) < 1e-7
    right = wrong.copy()
    right[0] = 165.0
    mean, var = right.mean(), right.var()
    check('E03 构造的错误数据满足题设', ok_wrong)
    check('E03 原始数据平均数 161+9/32，方差 23.33',
          abs(mean - (161 + 9 / 32)) < 1e-9 and round(var, 2) == 23.33, f'{mean:.6f}, {var:.6f}')


# ---------------------------------------------------------------- E04 2024普陀一模T15
def e04():
    base = [3, 1, 5, 3, 2]
    random.seed(4)
    var_up = True
    mean_down = mode_same = False
    med_same = True
    trials = 0
    while trials < 20000:
        p = random.uniform(-20, 30)
        q = random.uniform(-30, 20)
        new = base + [p, q]
        if abs((max(new) - min(new)) - (p - q)) > 1e-12:
            continue
        trials += 1
        if not pvar(new) > pvar(base) + 1e-12:
            var_up = False
        if sum(new) / 7 < sum(base) / 5:
            mean_down = True
        if np.median(new) != np.median(base):
            med_same = False
    # 整数 p、q 的众数反例
    for p in range(5, 12):
        for q in range(-5, 2):
            new = base + [p, q]
            modes = [v for v in set(new) if new.count(v) == max(new.count(u) for u in new)]
            if modes == [3]:
                mode_same = True
    check('E04 方差一定变大；平均数、众数可不变大；中位数不变（选 B）',
          var_up and mean_down and mode_same and med_same)


# ---------------------------------------------------------------- E05 相关系数的命题（原创）
def e05():
    x = [-2, -1, 0, 1, 2]
    y = [v * v for v in x]
    r1 = reg(x, y)[2]
    s1 = abs(r1) < 1e-12               # r=0 而 y=x² 是函数关系，命题①假
    rng = np.random.default_rng(5)
    s2 = True
    for _ in range(200):
        xs = rng.normal(size=8)
        ys = 0.7 * xs + rng.normal(size=8)
        s2 &= abs(reg(2 * xs + 1, 5 - 3 * ys)[2] + reg(xs, ys)[2]) < 1e-12
    full = reg([0, 1, 2, 3], [0, 1, 2, 0])[2]
    part = reg([0, 1, 2], [0, 1, 2])[2]
    s3 = abs(part) > abs(full)        # 删点后 |r| 变大，命题③假
    xs = rng.normal(size=7)
    r4 = reg(xs, -xs / 3 + 2)[2]
    s4 = abs(r4 + 1) < 1e-12          # r=-1≠-1/3，命题④假
    true_count = [False, True, False, False].count(True)
    check('E05 ①假（r=0 且 y=x²）、②真、③假、④假，真命题 1 个（选 B）',
          s1 and s2 and s3 and s4 and true_count == 1, f'r1={r1:.3g}, full={full:.4f}, r4={r4:.6f}')


# ---------------------------------------------------------------- E06 2025奉贤二模T9
def e06():
    x = [4, 4, 4.6, 5, 5.2, 5.6, 6, 6.6, 7, 10]
    y = [3.5, 3, 2.7, 2.4, 2.5, 2, 1.5, 1.2, 1.2, 1]
    r = np.corrcoef(x, y)[0, 1]
    check('E06 r≈-0.863', round(r, 3) == -0.863, f'{r:.6f}')


# ---------------------------------------------------------------- E07 两条经验回归直线（原创）
def e07():
    # 构造 x̄=5，ȳ=6，s_x²=9，s_y²=16，r=0.6 的样本，检验两条经验回归方程
    rng = np.random.default_rng(7)
    u = rng.normal(size=50)
    v = rng.normal(size=50)
    u = (u - u.mean()) / u.std()
    v = v - v.mean()
    v = v - (v @ u) / (u @ u) * u
    v = v / v.std()
    x = 5 + 3 * u
    y = 6 + 4 * (0.6 * u + 0.8 * v)
    by, ay, r, _ = reg(x, y)
    bx, ax, _, _ = reg(y, x)
    ok_exist = all(abs(p - q) < 1e-9 for p, q in [(by, 0.8), (ay, 2), (bx, 0.45), (ax, 2.3), (r, 0.6)])
    check('E07 存在满足题设的样本（ŷ=0.8x+2，x̂=0.45y+2.3）', ok_exist, f'{by:.4f},{ay:.4f},{bx:.4f},{ax:.4f}')
    # 由两条直线求中心与 r：解方程组
    A = np.array([[-0.8, 1.0], [1.0, -0.45]])
    c = np.linalg.solve(A, np.array([2.0, 2.3]))
    check('E07(1) x̄=5，ȳ=6，r=0.6', np.allclose(c, [5, 6]) and abs(math.sqrt(0.8 * 0.45) - 0.6) < 1e-12)
    check('E07(2) y 的方差为 16', abs(y.var() - 16) < 1e-9 and abs(x.var() - 9) < 1e-9)


# ---------------------------------------------------------------- E08 2025浦东二模T15
def e08():
    rng = np.random.default_rng(8)
    ok = True
    for _ in range(300):
        n = int(rng.integers(3, 12))
        x = rng.normal(size=n)
        y = 2 * x + rng.normal(size=n)
        b0, a0, r0, q0 = reg(x, y)
        x1 = np.append(x, x.mean())
        y1 = np.append(y, y.mean())
        b1, a1, r1, q1 = reg(x1, y1)
        ok &= abs(b0 - b1) < 1e-10 and abs(a0 - a1) < 1e-10 and abs(r0 - r1) < 1e-10 and abs(q0 - q1) < 1e-9
    check('E08 增加样本中心后 r、经验回归方程、拟合误差均不变（选 C）', ok)


# ---------------------------------------------------------------- E09 2021闵行一模T19
def e09():
    xs = [1, 2, 3, 4, 5]
    ys = [Fr(22, 10), Fr(1), Fr(2), Fr(46, 10), Fr(7)]
    d1 = sum((Fr(x * x - 4 * x + 5) - y) ** 2 for x, y in zip(xs, ys)) / 5
    check('E09(1) Δ(f1)=1.84', d1 == Fr(184, 100), str(float(d1)))

    def d2(m):
        return sum((Fr(2) ** abs(x - 2) + m - y) ** 2 for x, y in zip(xs, ys)) / 5
    grid = [Fr(k, 10000) for k in range(-10000, 10001)]
    best = min(grid, key=d2)
    check('E09(2) Δ(f2) 最小值 0.2784，m=-0.04，f2 优于 f1',
          best == Fr(-4, 100) and d2(best) == Fr(2784, 10000) and d2(best) < d1, f'm={float(best)}, {float(d2(best))}')


# ---------------------------------------------------------------- E10 2024金山二模T9
def e10():
    good = []
    for m in range(40, 51):
        a, b, c, d = m, 50 - m, 80 - m, m - 30
        if min(a, b, c, d) < 0:
            continue
        if chi2(a, b, c, d) >= Fr(3841, 1000):
            good.append(m)
    check('E10 m 的最小值为 44', good and good[0] == 44, f'满足的 m：{good}')


# ---------------------------------------------------------------- E11 疫苗列联表（原创）
def e11():
    x = chi2(20, 5, 15, 10)
    check('E11(1) χ²=50/21<3.841，不能认为有关联', x == Fr(50, 21) and x < Fr(3841, 1000), f'{float(x):.4f}')
    kmin = next(k for k in range(1, 100) if chi2(20 * k, 5 * k, 15 * k, 10 * k) >= Fr(6635, 1000))
    check('E11(2) k 的最小值为 3', kmin == 3)


# ---------------------------------------------------------------- E12 2025虹口一模T19（1）（3）
def e12():
    rng = np.random.default_rng(12)
    ok = True
    for _ in range(50):
        hidden = list(rng.integers(80, 101, 6))          # 污损的 6 个数据（80～100 分）
        data = [51, 54, 61, 62, 63, 63, 65, 71, 73, 74, 74, 74, 75, 78] + hidden
        ok &= percentile(data, 35) == 68
    check('E12(1) 第 35 百分位数为 68（与污损数据无关）', ok)

    def sample(n, mean, var):
        z = rng.normal(size=n)
        z = (z - z.mean()) / z.std()
        return mean + math.sqrt(var) * z
    low = sample(700, 67, 64.7)
    high = sample(300, 87, 17.7)
    allv = np.concatenate([low, high])
    check('E12(2) [80,100] 均值 87、方差 17.7 时总体均值 73、方差 134.6',
          abs(allv.mean() - 73) < 1e-9 and abs(allv.var() - 134.6) < 1e-8, f'{allv.mean():.6f}, {allv.var():.6f}')
    check('E12(2) 各层比例 0.7：0.3 由分层抽样人数 14：6 得到', Fr(2 + 5 + 7, 20) == Fr(7, 10))


# ---------------------------------------------------------------- E13 2024奉贤一模T19
def e13():
    yrs = list(range(2014, 2024))
    y = [27.6, 42.0, 38.4, 48.0, 63.6, 63.7, 72.8, 80.1, 60.5, 99.3]
    a = sum(1 for yr, v in zip(yrs, y) if yr <= 2018 and v > 45)
    b = sum(1 for yr, v in zip(yrs, y) if yr >= 2019 and v > 45)
    c, d = 5 - a, 5 - b
    x2 = chi2(a, b, c, d)
    check('E13(1) 列联表 2,5,3,0，χ²=30/7≥3.841', (a, b, c, d) == (2, 5, 3, 0) and x2 == Fr(30, 7) and x2 >= Fr(3841, 1000))
    x1 = [t for t in yrs if t != 2022]
    y1 = [v for t, v in zip(yrs, y) if t != 2022]
    b1, a1, _, _ = reg(x1, y1)
    b1r, a1r = round(b1, 3), round(a1, 3)
    pred1_rounded = round(b1r * 2024 + a1r, 1)
    pred1_exact = round(b1 * 2024 + a1, 1)
    check('E13(2) 模型① ŷ=7.627x-15332.178，预测 104.9（精确系数 104.4）',
          b1r == 7.627 and a1r == -15332.178 and pred1_rounded == 104.9 and pred1_exact == 104.4,
          f'{b1:.6f}, {a1:.4f}, {pred1_rounded}, {pred1_exact}')
    b2, a2, _, _ = reg(yrs[5:], y[5:])
    res2022 = 60.5 - (a2 + b2 * 2022)
    others = [abs(v - (a2 + b2 * t)) for t, v in zip(yrs[5:], y[5:]) if t != 2022]
    check('E13(2) 模型② ŷ=5.890x-11828.410，预测 93.0；2022 年残差 -20.67，其余不超过 12.24',
          round(b2, 3) == 5.89 and round(a2, 3) == -11828.41 and round(a2 + b2 * 2024, 1) == 93.0
          and round(res2022, 2) == -20.67 and round(max(others), 2) == 12.24)


def main():
    critical_table()
    for f in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13):
        f()
    bad = [n for n, ok in RESULTS if not ok]
    print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
