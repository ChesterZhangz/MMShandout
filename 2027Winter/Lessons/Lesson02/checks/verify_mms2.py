#!/usr/bin/env python3
"""第二课 MMS2 例题答案的独立验算。

每个检查只从题目条件出发：概率一律用分数精确枚举（样本空间逐点列举或树形
展开），必要处再用随机模拟作数量级核对，然后与讲义答案比较。
运行：python3 checks/verify_mms2.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

RESULTS = []
random.seed(20261106)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def prob(space, event):
    return Fr(sum(1 for w in space if event(w)), len(space))


# ---------------------------------------------------------------- E01 2025崇明一模T15（互斥与独立）
def e01():
    S = list(itertools.product(range(1, 7), repeat=2))
    E = lambda w: w[0] + w[1] == 8
    F = lambda w: 6 in w
    G = lambda w: w[0] > 4
    H = lambda w: w[1] < 4
    A = any(E(w) and F(w) for w in S)          # E、F 有公共样本点则不互斥
    B = any(F(w) and G(w) for w in S)
    C = prob(S, lambda w: E(w) and G(w)) == prob(S, E) * prob(S, G)
    D = prob(S, lambda w: G(w) and H(w)) == prob(S, G) * prob(S, H)
    check('E01 只有 D 正确', A and B and not C and D)


# ---------------------------------------------------------------- E02 2024闵行一模T19
def e02():
    # (1) 36 人中 20 人会说日语
    p1 = 1 - Fr(comb(16, 2), comb(36, 2))
    check('E02(1) 至少一名会说日语的概率 17/21', p1 == Fr(17, 21))
    sols = []
    for m in range(6, 9):
        for n in range(1, 25):
            pa, pb, pab = Fr(12, 36), Fr(m + n, 36), Fr(m, 36)
            if pab == pa * pb:
                sols.append((m, n))
    check('E02(2) A、B 独立 ⇔ (m,n)=(6,12),(7,14),(8,16)', sols == [(6, 12), (7, 14), (8, 16)], str(sols))


# ---------------------------------------------------------------- E03 2025宝山一模T19（掷骰子）
def e03():
    S = list(itertools.product(range(1, 7), repeat=2))
    check('E03(1) 两颗骰子点数不同的概率 5/6', prob(S, lambda w: w[0] != w[1]) == Fr(5, 6))
    S4 = list(itertools.product(range(1, 7), repeat=4))
    p2 = prob(S4, lambda w: w[0] + w[1] - w[2] - w[3] == 7)
    check('E03(2) 甲的点数和比乙大 7 的概率 5/324', p2 == Fr(5, 324))
    q = prob(S, lambda w: w[0] + w[1] > 6)
    pa = q / (1 - (1 - q) ** 2)
    s = sum((1 - q) ** (2 * k) * q for k in range(200))
    N, win = 200000, 0
    for _ in range(N):
        t = 0
        while True:
            if random.randint(1, 6) + random.randint(1, 6) > 6:
                win += (t % 2 == 0)
                break
            t += 1
    check('E03(3) 甲最终获胜的概率 12/17', pa == Fr(12, 17) and abs(float(s) - 12 / 17) < 1e-12
          and abs(win / N - 12 / 17) < 0.005, f'模拟 {win / N:.4f}')


# ---------------------------------------------------------------- E04 2024长宁二模T19
def e04():
    tot = Fr(0)
    for first in ['R'] * 6 + ['W'] * 3:
        r, w = (9, 3) if first == 'R' else (6, 6)
        tot += Fr(1, 9) * Fr(r, r + w)
    check('E04(1) 第二次取出红球的概率 2/3', tot == Fr(2, 3))
    balls = ['R'] * 6 + ['W'] * 3
    perms = list(itertools.permutations(range(9), 2))
    dist = {}
    for p in perms:
        k = sum(balls[i] == 'R' for i in p)
        dist[k] = dist.get(k, 0) + Fr(1, len(perms))
    E = sum(k * v for k, v in dist.items())
    D = sum(k * k * v for k, v in dist.items()) - E ** 2
    check('E04(2) X 的分布 1/12,1/2,5/12，E=4/3，D=7/18',
          dist == {0: Fr(1, 12), 1: Fr(1, 2), 2: Fr(5, 12)} and E == Fr(4, 3) and D == Fr(7, 18))


# ---------------------------------------------------------------- E05 2023闵行二模T19（抗原检测）
def e05():
    PB = Fr(1, 1000)
    PA_B, PnA_nB = Fr(99, 100), Fr(98, 100)
    PAnB = (1 - PB) * (1 - PnA_nB)
    PA = PB * PA_B + PAnB
    PB_A = PB * PA_B / PA
    check('E05(1) P(A∩B̄)=0.01998', PAnB == Fr(1998, 100000))
    check('E05(1) P(B|A)≈0.04721', round(float(PB_A), 5) == 0.04721, f'{float(PB_A):.7f}')
    dist = [comb(3, k) * PA_B ** k * (1 - PA_B) ** (3 - k) for k in range(4)]
    want = [0.0, 0.0003, 0.0294, 0.9703]
    check('E05(2) X~B(3,0.99)：0.00000,0.00030,0.02940,0.97030，E=2.97',
          [round(float(v), 5) for v in dist] == want and sum(k * v for k, v in enumerate(dist)) == Fr(297, 100))


# ---------------------------------------------------------------- E06 2023普陀二模T19（任取盒子再取球）
def e06():
    boxes = [(1, 4), (2, 3), (3, 2)]
    p1 = Fr(0)
    EX = Fr(0)
    for w, b in boxes:
        balls = ['W'] * w + ['B'] * b
        cs = list(itertools.combinations(range(5), 3))
        for c in cs:
            k = sum(balls[i] == 'W' for i in c)
            pr = Fr(1, 3) * Fr(1, len(cs))
            if k >= 2:
                p1 += pr
            EX += k * pr
    check('E06(1) 白球数不少于 2 的概率 1/3', p1 == Fr(1, 3))
    check('E06(2) 白球数的期望 6/5', EX == Fr(6, 5))


# ---------------------------------------------------------------- E07 2023杨浦二模T17
def e07():
    sol = []
    for a10 in range(0, 11):
        for b10 in range(0, 11):
            a, b = Fr(a10, 10), Fr(b10, 10)
            p = {6: Fr(1, 10), 7: a, 8: Fr(2, 10), 9: Fr(3, 10), 10: b}
            if sum(p.values()) == 1 and sum(k * v for k, v in p.items()) == Fr(43, 5):
                sol.append((a, b))
    check('E07(1) a=0.1，b=0.3', sol == [(Fr(1, 10), Fr(3, 10))], str(sol))
    a, b = Fr(2, 10), Fr(2, 10)   # 由 a+b=0.4 与 P(A)=0.1+0.2+b=1/2
    p = {6: Fr(1, 10), 7: a, 8: Fr(2, 10), 9: Fr(3, 10), 10: b}
    PA = sum(v for k, v in p.items() if k % 2 == 0)
    PB = sum(v for k, v in p.items() if k <= 8)
    PAB = sum(v for k, v in p.items() if k % 2 == 0 and k <= 8)
    check('E07(2) P(B)=1/2，P(A∩B)=3/10，A、B 不独立', PA == Fr(1, 2) and PB == Fr(1, 2)
          and PAB == Fr(3, 10) and PAB != PA * PB)


# ---------------------------------------------------------------- E08 2024宝山二模T19（与 MMS1 例 7 相同）
def e08():
    distX = {}
    for s in itertools.product([0, 1], repeat=3):
        pr = Fr(1, 2)
        for i in (1, 2):
            hit_prev = s[i - 1] == 1
            p_hit = Fr(3, 5) if hit_prev else Fr(2, 5)
            pr *= p_hit if s[i] == 1 else 1 - p_hit
        distX[2 * sum(s)] = distX.get(2 * sum(s), 0) + pr
    EX = sum(k * v for k, v in distX.items())
    DX = sum(k * k * v for k, v in distX.items()) - EX ** 2
    check('E08(1) 甲得 2 分的概率 3/8', Fr(comb(3, 1), 8) == Fr(3, 8))
    check('E08(2) 乙的得分分布 9/50,8/25,8/25,9/50，E=3',
          distX == {0: Fr(9, 50), 2: Fr(8, 25), 4: Fr(8, 25), 6: Fr(9, 50)} and EX == 3)
    check('E08(3) 甲：E=3，D=3；乙：E=3，D=97/25', DX == Fr(97, 25))


# ---------------------------------------------------------------- E09 2023金山二模T19（进货量）
def e09():
    PX = {600: Fr(36, 60), 900: Fr(24, 60)}
    check('E09(1) P(X=600)=3/5，P(X=900)=2/5', PX == {600: Fr(3, 5), 900: Fr(2, 5)})
    best = None
    for n in range(600, 901):
        EY = Fr(0)
        for d, p in PX.items():
            sold = min(n, d)
            Y = 20 * sold + 10 * (n - sold) - 15 * n
            EY += p * Y
        if EY != 3600 - n:
            best = 'formula mismatch'
            break
        if best is None or EY > best[1]:
            best = (n, EY)
    check('E09(2) n=600 时 E[Y] 最大，为 3000 元', best == (600, 3000), str(best))


# ---------------------------------------------------------------- E13 2024闵行二模T19
def e13():
    known = [1] * 9 + [0]
    cs = list(itertools.combinations(range(10), 9))
    dist = {}
    for c in cs:
        k = sum(known[i] for i in c)
        dist[k] = dist.get(k, 0) + Fr(1, len(cs))
    check('E13(1) 小张全部答对的概率 1/10', dist.get(9, 0) == Fr(1, 10))
    p = Fr(9, 10) * Fr(98, 100) + Fr(1, 10) * Fr(18, 100)
    check('E13(2) ChatGPT 答对一题的概率 0.9', p == Fr(9, 10))
    E1 = sum(k * v for k, v in dist.items())
    D1 = sum(k * k * v for k, v in dist.items()) - E1 ** 2
    distY = {k: comb(9, k) * p ** k * (1 - p) ** (9 - k) for k in range(10)}
    E2 = sum(k * v for k, v in distY.items())
    D2 = sum(k * k * v for k, v in distY.items()) - E2 ** 2
    check('E13(3) 小张 E=8.1，D=0.09；ChatGPT E=8.1，D=0.81',
          (E1, D1, E2, D2) == (Fr(81, 10), Fr(9, 100), Fr(81, 10), Fr(81, 100)))


# ---------------------------------------------------------------- E10 2023黄浦二模T10（与 MMS1 例 10 相同）
def e10():
    up = 0
    for s in itertools.product([Fr(102, 100), Fr(98, 100)], repeat=6):
        prod = Fr(1)
        for t in s:
            prod *= t
        up += prod > 1
    check('E10 价格上涨的概率 11/32', Fr(up, 64) == Fr(11, 32))


# ---------------------------------------------------------------- E11 2025虹口二模T9（正态与二项）
def e11():
    p = (1 - Fr(8, 10)) / 2      # P(X>3.5)，由正态密度曲线关于 x=3 对称
    ans = comb(4, 1) * p * (1 - p) ** 3
    N, hit = 200000, 0
    sigma = 0.5 / 1.2815515655446004  # 使 P(|X-3|≤0.5)=0.8 的 σ
    for _ in range(N):
        hit += sum(random.gauss(3, sigma) > 3.5 for _ in range(4)) == 1
    check('E11 仅有 1 个零件长度大于 3.5 毫米的概率 0.2916', ans == Fr(2916, 10000)
          and abs(hit / N - 0.2916) < 0.005, f'模拟 {hit / N:.4f}')


# ---------------------------------------------------------------- E12 2025嘉定二模T10（正态 2σ）
def e12():
    p = Fr(1, 2) + Fr(954, 1000) / 2    # 91=75+2·8
    exact = 0.5 * (1 + math.erf(2 / math.sqrt(2)))
    check('E12 成绩超过约 97.7% 的学生', round(float(p) * 100, 1) == 97.7 and abs(exact - 0.977) < 1e-3)


# ---------------------------------------------------------------- E14 2025长宁二模T19（抽奖方案）
def e14():
    balls = ['R'] * 5 + ['B'] * 3
    perms = list(itertools.permutations(range(8), 3))
    first_red = [p for p in perms if balls[p[0]] == 'R']
    good = [p for p in first_red if sum(balls[i] == 'R' for i in p) >= 2]
    check('E14(1) 第一次摸出红球时享受优惠的概率 6/7', Fr(len(good), len(first_red)) == Fr(6, 7))
    pay1 = {}
    for s in itertools.product(range(8), repeat=3):
        k = sum(balls[i] == 'R' for i in s)
        pay = 800 - 150 * k - (200 if k == 3 else 0)
        pay1[pay] = pay1.get(pay, 0) + Fr(1, 512)
    E1 = sum(k * v for k, v in pay1.items())
    pay2 = {}
    for p in perms:
        k = sum(balls[i] == 'R' for i in p)
        pay = 0 if k == 3 else (400 if k == 2 else 800)
        pay2[pay] = pay2.get(pay, 0) + Fr(1, len(perms))
    E2 = sum(k * v for k, v in pay2.items())
    check('E14(2)① 方案 1 实付金额分布 27,135,225,125 (/512)，期望≈469.92',
          pay1 == {800: Fr(27, 512), 650: Fr(135, 512), 500: Fr(225, 512), 150: Fr(125, 512)}
          and round(float(E1), 2) == 469.92)
    check('E14(2)② 方案 2 期望≈442.86<469.92，选方案 2', round(float(E2), 2) == 442.86 and E2 < E1)


for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14):
    fn()
bad = [n for n, ok in RESULTS if not ok]
print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed')
sys.exit(1 if bad else 0)
