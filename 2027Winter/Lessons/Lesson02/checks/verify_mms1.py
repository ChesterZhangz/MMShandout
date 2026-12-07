#!/usr/bin/env python3
"""第二课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发：概率一律用分数精确枚举（样本空间逐点列举、
状态递推或树形展开），必要处再用随机模拟作数量级核对，然后与讲义答案比较；
不复用讲义解答中的推导结论。运行：python3 checks/verify_mms1.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

RESULTS = []
random.seed(20261105)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


# ---------------------------------------------------------------- E01 2025静安二模T11
def e01():
    vals = set()
    for m in range(4, 11):
        for n in range(4, m):
            people = ['M'] * m + ['F'] * n
            same = diff = 0
            for i, j in itertools.combinations(range(m + n), 2):
                if people[i] == people[j]:
                    same += 1
                else:
                    diff += 1
            if same == diff:
                vals.add(m - n)
    check('E01 m-n 的可能值为 {4}', vals == {4}, str(vals))


# ---------------------------------------------------------------- E02 原创：1..n 中偶数与 3 的倍数的独立性
def e02():
    good = []
    for n in range(3, 61):
        A = {k for k in range(1, n + 1) if k % 2 == 0}
        B = {k for k in range(1, n + 1) if k % 3 == 0}
        pa, pb, pab = Fr(len(A), n), Fr(len(B), n), Fr(len(A & B), n)
        if pab == pa * pb:
            good.append(n)
    want = [n for n in range(3, 61) if n % 6 in (0, 2)]
    check('E02(1) n=8 时 A、B 相互独立', 8 in good)
    check('E02(2) 3≤n≤60 中 A、B 相互独立 ⇔ n≡0 或 2 (mod 6)', good == want, str(good[:8]))


# ---------------------------------------------------------------- E03 2025奉贤二模T10（波利亚坛子）
def e03():
    ok = True
    for a in range(1, 6):
        for b in range(1, 6):
            for c in range(0, 6):
                # 第一次取球：a+b 个球逐一等可能
                tot = Fr(0)
                for first in ['R'] * a + ['W'] * b:
                    r, w = a + (c if first == 'R' else 0), b + (c if first == 'W' else 0)
                    tot += Fr(1, a + b) * Fr(w, r + w)
                if tot != Fr(b, a + b):
                    ok = False
    check('E03 第二次取到白球的概率为 b/(a+b)（a,b≤5, c≤5 全部枚举）', ok)


# ---------------------------------------------------------------- E06 原创：三人传球的递推与稳态
def e06():
    # 状态 0=甲，1=乙，2=丙；甲持球时等可能传给乙、丙；乙（丙）持球时以 2/3 传给甲、1/3 传给丙（乙）
    T = {0: {1: Fr(1, 2), 2: Fr(1, 2)}, 1: {0: Fr(2, 3), 2: Fr(1, 3)}, 2: {0: Fr(2, 3), 1: Fr(1, 3)}}
    dist = {0: Fr(1), 1: Fr(0), 2: Fr(0)}
    ok = True
    P = []
    for n in range(1, 31):
        new = {0: Fr(0), 1: Fr(0), 2: Fr(0)}
        for s_, pr in dist.items():
            for t, q in T[s_].items():
                new[t] += pr * q
        dist = new
        P.append(dist[0])
        if dist[0] != Fr(2, 5) + Fr(3, 5) * Fr(-2, 3) ** n:
            ok = False
    check('E06(1) P1=0，P2=2/3，Pn=2/5+(3/5)(-2/3)^n（n≤30 精确验证）', ok and P[0] == 0 and P[1] == Fr(2, 3))
    # (2) 逐条路径枚举前 n 次传球中球回到甲手中的次数，求期望
    ok2 = True
    for n in range(1, 11):
        EX = Fr(0)

        def walk(state, step, pr, cnt):
            nonlocal EX
            if step == n:
                EX += pr * cnt
                return
            for t, q in T[state].items():
                walk(t, step + 1, pr * q, cnt + (t == 0))
        walk(0, 0, Fr(1), 0)
        want = Fr(2 * n, 5) - Fr(6, 25) * (1 - Fr(-2, 3) ** n)
        if EX != want:
            ok2 = False
    check('E06(2) E[Xn]=2n/5-(6/25)(1-(-2/3)^n)（n≤10 路径枚举）', ok2)


# ---------------------------------------------------------------- E07 2025虹口二模T15（吃花生）
def e07():
    # 记下点数 k 后，每次投掷：k 的概率 1/6，6 的概率 1/6，其余 2/3；按轮数截断求和并取极限
    p_after = Fr(1, 6) / (Fr(1, 6) + Fr(1, 6))  # 等比级数之和的精确值
    total = Fr(1, 6) + Fr(5, 6) * p_after
    # 有限截断与精确值比较
    s = sum(Fr(2, 3) ** (j - 1) * Fr(1, 6) for j in range(1, 80))
    ok = total == Fr(7, 12) and abs(float(s) - 0.5) < 1e-12
    # 模拟
    N, win = 200000, 0
    for _ in range(N):
        d = random.randint(1, 6)
        if d == 6:
            win += 1
            continue
        while True:
            t = random.randint(1, 6)
            if t == d:
                win += 1
                break
            if t == 6:
                break
    check('E07 弟弟吃到 1 颗花生的概率为 7/12（选 D）', ok and abs(win / N - 7 / 12) < 0.005, f'模拟 {win / N:.4f}')


# ---------------------------------------------------------------- E05 2025黄浦二模T15（方差比较）
def e05():
    ok = True
    for _ in range(2000):
        xs = sorted(random.sample(range(-50, 51), 4))
        x = [Fr(v) for v in xs]
        X1 = [(x[i] + x[(i + 1) % 4]) / 2 for i in range(4)]
        X2 = [2 * x[i] - x[(i + 1) % 4] for i in range(4)]

        def var(v):
            m = sum(v) / 4
            return sum((t - m) ** 2 for t in v) / 4
        if not (var(X1) < var(x) < var(X2)):
            ok = False
    check('E05 D[X1]<D[X]<D[X2]，选 A（2000 组随机整数取值）', ok)


# ---------------------------------------------------------------- E08 2024金山二模T19（盒子传球）
def e08():
    def transfer(box, k=2):
        """box=(红,白)，不放回取 k 个，返回 {取出的红球数: 概率}"""
        r, w = box
        out = {}
        for red in range(0, k + 1):
            pr = Fr(comb(r, red) * comb(w, k - red), comb(r + w, k))
            if pr:
                out[red] = pr
        return out

    def last_box(n):
        dist = {(3, 3): Fr(1)}  # 当前送出球的盒子状态
        for _ in range(2, n + 1):
            new = {}
            for (r, w), pr in dist.items():
                for red, q in transfer((r, w)).items():
                    nb = (1 + red, 1 + 2 - red)
                    new[nb] = new.get(nb, 0) + pr * q
            dist = new
        return {r: p for (r, w), p in dist.items()}

    d2 = last_box(2)
    check('E08(1) n=2 时 2 号盒子有 2 个红球的概率 3/5', d2.get(2, 0) == Fr(3, 5))
    d3 = last_box(3)
    check('E08(2) X3 的分布 1/5,3/5,1/5，E[X3]=2', d3 == {1: Fr(1, 5), 2: Fr(3, 5), 3: Fr(1, 5)})
    ok = all(sum(r * p for r, p in last_box(n).items()) == 2 for n in range(2, 9))
    check('E08(2) 猜想 E[Xn]=2（n=2,…,8 精确验证）', ok)


# ---------------------------------------------------------------- E09 2025徐汇二模T19（正态与二项）
def e09():
    Phi1, Phi2 = 0.8413, 0.9772
    p1 = 2 * (1 - Phi2)
    exact = math.erfc(2 / math.sqrt(2))
    check('E09(1) P(|ξ-500|>5)≈0.046', round(p1, 3) == 0.046 and abs(exact - 0.0455) < 1e-3, f'{p1:.4f}')
    p = 1 - Phi1
    dist = [comb(3, k) * p ** k * (1 - p) ** (3 - k) for k in range(4)]
    want = [0.595, 0.337, 0.064, 0.004]
    ok = [round(v, 3) for v in dist] == want and round(3 * p, 3) == 0.476
    # 模拟
    N = 200000
    cnt = [0] * 4
    for _ in range(N):
        cnt[sum(random.gauss(500, 2.5) < 497.5 for _ in range(3))] += 1
    sim = [c / N for c in cnt]
    check('E09(2) X~B(3,0.1587)：0.595,0.337,0.064,0.004，E[X]≈0.476', ok and abs(sim[0] - 0.595) < 0.01,
          f'模拟 {[round(s, 3) for s in sim]}')


# ---------------------------------------------------------------- E10 2025黄浦二模T19(2)（超几何概率的最值）
def e10():
    f = {n: Fr(comb(n, 3) * comb(20 - n, 7), comb(20, 10)) for n in range(3, 14)}
    nmax = max(f, key=f.get)
    nmin = min(f, key=f.get)
    check('E10 n=6 时获奖概率最大，n=13 时最小', nmax == 6 and nmin == 13,
          f'f(6)={f[6]}, f(13)={f[13]}, f(3)={f[3]}')


# ---------------------------------------------------------------- E11 2024松江二模T19（派出顺序）
def e11():
    p = [Fr(3, 4), Fr(2, 3), Fr(1, 2)]
    win = 1 - (1 - p[0]) * (1 - p[1]) * (1 - p[2])
    check('E11(1) 比赛胜利的概率 23/24', win == Fr(23, 24))

    def EX(q):
        # 逐人派出，成功即停，三人都派出时 X=3
        e = Fr(0)
        fail = Fr(1)
        for i, qi in enumerate(q):
            if i < 2:
                e += (i + 1) * fail * qi
                fail *= 1 - qi
            else:
                e += 3 * fail
        return e
    ok2 = True
    for q in itertools.product([Fr(k, 10) for k in range(1, 10)], repeat=3):
        if EX(q) != 3 - 2 * q[0] - q[1] + q[0] * q[1]:
            ok2 = False
    check('E11(2) E[X]=p1p2-2p1-p2+3', ok2)
    ok3 = True
    grid = [Fr(k, 20) for k in range(1, 20)]
    for p1, p2, p3 in itertools.product(grid, repeat=3):
        if 1 > p1 > p2 > p3:
            if not EX((p1, p2, p3)) < EX((p3, p2, p1)):
                ok3 = False
    check('E11(3) 1>p1>p2>p3 时先派甲的期望较小', ok3)


# ---------------------------------------------------------------- E12 2025浦东一模T19(2)（轮流投篮）
def e12():
    def first_wins(p_first, p_second, k):
        """先投者获胜的概率（精确分数）：命中即胜；k 次都不中时第二次投篮者获胜"""
        prob = Fr(0)
        miss = Fr(1)
        for t in range(1, k + 1):
            pt = p_first if t % 2 == 1 else p_second
            if t % 2 == 1:
                prob += miss * pt
            miss *= 1 - pt
        return prob
    pa, pb = Fr(2, 5), Fr(3, 10)
    ok1 = all(first_wins(pa, pb, k) > Fr(1, 2) for k in range(3, 21))
    check('E12① 小 a 先投时，3≤k≤20 均有小 a 获胜概率较大', ok1)
    res = {k: first_wins(pb, pa, k) for k in range(3, 21)}
    ok2 = all((res[k] < Fr(1, 2)) == (k <= 6) and res[k] != Fr(1, 2) for k in res)
    check('E12② 小 b 先投时，k≤6 小 a 获胜概率大，k≥7 小 b 获胜概率大', ok2,
          f'k=6: {float(res[6]):.5f}, k=7: {float(res[7]):.5f}')


# ---------------------------------------------------------------- E04 2024静安二模T10（抽检与贝叶斯公式）
def e04():
    prior = {0: Fr(3, 10), 1: Fr(1, 2), 2: Fr(1, 5)}
    passp = {}
    for i, pr in prior.items():
        # 100 个产品中 i 个次品，不放回抽 10 个全为正品
        passp[i] = Fr(comb(100 - i, 10), comb(100, 10))
    total = sum(prior[i] * passp[i] for i in prior)
    post0 = prior[0] * passp[0] / total
    check('E04(1) 通过检查的概率≈0.91', round(float(total), 2) == 0.91, f'{total} ≈ {float(total):.5f}')
    check('E04(2) 通过检查的一批中没有次品的概率≈0.33', round(float(post0), 2) == 0.33, f'{float(post0):.5f}')


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12):
    fn()
bad = [n for n, ok in RESULTS if not ok]
print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
sys.exit(1 if bad else 0)
