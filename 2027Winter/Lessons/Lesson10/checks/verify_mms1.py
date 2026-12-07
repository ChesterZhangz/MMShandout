#!/usr/bin/env python3
"""第十课 MMS1（不变量与极端原理：离散过程与结构的分析）例题答案的独立验算。

每个检查只从题目条件出发（穷举小规模情形、广度优先搜索、随机检验、模 2 线性代数），
再与讲义答案比较；可达性给出构造的检验，不可达性由搜索确认。
E01—E11 为讲义例 1—例 11；检查名中的小问号沿用原卷题号（讲义中删去原第（1）问的，原（2）（3）记为（1）（2））。
运行（在 2027Winter/ 下）：python3 Lessons/Lesson10/checks/verify_mms1.py
"""
import itertools
import random
import sys
from collections import deque
from fractions import Fraction as Fr

RESULTS = []
random.seed(20261110)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


# ---------------------------------------------------------------- E01 2011北京卷（理）·T20（3）
def e01():
    """首项为 0 的 E 数列（相邻两项之差的绝对值为 1）使 S(A_n)=0 ⇔ n≡0,1 (mod 4)。"""
    ok = True
    for n in range(2, 17):
        exists = False
        for steps in itertools.product((1, -1), repeat=n - 1):
            a = [0]
            for c in steps:
                a.append(a[-1] + c)
            if sum(a) == 0:
                exists = True
                break
        if exists != (n % 4 in (0, 1)):
            ok = False
    check('E01 存在 S(A_n)=0 ⇔ n≡0 或 1 (mod 4)（n=2..16 穷举）', ok)
    # 构造：0,1,0,-1 循环，取前 n 项
    ok = True
    for n in range(2, 80):
        if n % 4 not in (0, 1):
            continue
        a = [(0, 1, 0, -1)[i % 4] for i in range(n)]
        ok &= all(abs(a[i + 1] - a[i]) == 1 for i in range(n - 1)) and sum(a) == 0 and a[0] == 0
    check('E01 构造 0,1,0,-1,0,1,0,-1,… 的前 n 项满足要求（n≡0,1 mod 4，n<80）', ok)
    # 奇偶性：S ≡ n(n-1)/2 (mod 2)
    ok = True
    for n in range(2, 13):
        for steps in itertools.product((1, -1), repeat=n - 1):
            a = [0]
            for c in steps:
                a.append(a[-1] + c)
            ok &= (sum(a) - n * (n - 1) // 2) % 2 == 0
    check('E01 S(A_n) 与 n(n-1)/2 同奇偶（n≤12 穷举）', ok)


# ---------------------------------------------------------------- E02 2024北京卷·T21（2）（3）
I_SET = [(i, j, k, w) for i in (1, 2) for j in (3, 4) for k in (5, 6) for w in (7, 8) if (i + j + k + w) % 2 == 0]


def apply_op(a, t):
    b = list(a)
    for idx in t:
        b[idx - 1] += 1
    return b


def e02():
    ok = len(I_SET) == 8
    # (2) 每次变换使 a1+a2、a3+a4、a5+a6、a7+a8 各增加 1；目标增量为 8、6、10、8
    inc = [2, 6, 4, 2, 8, 2, 4, 4]
    pair = [inc[0] + inc[1], inc[2] + inc[3], inc[4] + inc[5], inc[6] + inc[7]]
    for t in I_SET:
        e = apply_op([0] * 8, t)
        ok &= [e[0] + e[1], e[2] + e[3], e[4] + e[5], e[6] + e[7]] == [1, 1, 1, 1]
    check('E02（2）每次变换使四个两项和各加 1；目标增量 8,6,10,8 不全相等，不存在 Ω', ok and len(set(pair)) > 1,
          'pair increments=%s' % pair)

    # (3) 以 d_p=a_{2p-1}-a_{2p} 记状态；一次变换使 d 加上偶数个 +1 的符号向量
    moves = []
    for t in I_SET:
        e = apply_op([0] * 8, t)
        moves.append(tuple(e[2 * p] - e[2 * p + 1] for p in range(4)))
    ok = sorted(moves) == sorted(v for v in itertools.product((1, -1), repeat=4) if v.count(1) % 2 == 0)
    check('E02（3）变换对应偶数个 +1 的符号向量 ε∈{±1}^4（共 8 个）', ok)
    # 广度优先搜索：盒子 [-B,B]^4 内由 0 可达的 d
    B = 9
    seen = {(0, 0, 0, 0)}
    dq = deque(seen)
    while dq:
        v = dq.popleft()
        for mv in moves:
            u = tuple(x + y for x, y in zip(v, mv))
            if max(map(abs, u)) <= B and u not in seen:
                seen.add(u)
                dq.append(u)
    ok = True
    for v in itertools.product(range(-6, 7), repeat=4):
        crit = len({x % 2 for x in v}) == 1 and sum(v) % 4 == 0
        ok &= (v in seen) == crit
    check('E02（3）d 可化为 0 ⇔ 四个 d_p 同奇偶且和为 4 的倍数（|d_p|≤6 全部情形）', ok)

    # 直接在原数列上检验充要条件，并检验讲义中的构造算法
    def construct(a):
        """讲义解答中的构造：返回变换序列（每项为 ε）；a 满足条件时使各项相等。"""
        d = [a[2 * p] - a[2 * p + 1] for p in range(4)]
        ops = []

        def do(eps):
            ops.append(eps)
            for p in range(4):
                d[p] += eps[p]

        def U(p, q):  # d_p、d_q 各加 2
            do(tuple(1 if r in (p, q) else -1 for r in range(4)))
            do((1, 1, 1, 1))

        def D(p, q):  # d_p、d_q 各减 2
            do(tuple(-1 if r in (p, q) else 1 for r in range(4)))
            do((-1, -1, -1, -1))

        if d[0] % 2:
            do((1, 1, 1, 1))
        for p in range(3):
            while d[p] > 0:
                D(p, 3)
            while d[p] < 0:
                U(p, 3)
        while d[3] > 0:
            D(0, 3); D(1, 3); U(0, 1)
        while d[3] < 0:
            U(0, 3); U(1, 3); D(0, 1)
        if not ops:
            do((1, 1, 1, 1)); do((-1, -1, -1, -1))
        return ops

    def eps_to_t(eps):
        return tuple((2 * p + 1) if eps[p] == 1 else (2 * p + 2) for p in range(4))

    ok_c = True
    ok_n = True
    tested = 0
    for _ in range(4000):
        S = random.randint(2, 12)
        a = []
        for p in range(4):
            x = random.randint(1, S - 1)
            a += [x, S - x]
        if random.random() < 0.3:
            a[random.randrange(8)] += random.randint(1, 3)
        pair_eq = len({a[0] + a[1], a[2] + a[3], a[4] + a[5], a[6] + a[7]}) == 1
        par = (a[0] + a[2] + a[4] + a[6]) % 2 == 0
        if not par:
            continue
        tested += 1
        if pair_eq:
            ops = construct(a)
            b = list(a)
            for eps in ops:
                t = eps_to_t(eps)
                ok_c &= t in I_SET
                b = apply_op(b, t)
            ok_c &= len(set(b)) == 1
        else:
            # 必要性：两项和的差不变，变换后不可能全相等（检验任意 6 步内都不相等）
            states = {tuple(a)}
            for _ in range(3):
                states = {tuple(apply_op(s, t)) for s in states for t in I_SET}
                ok_n &= all(len(set(s)) > 1 for s in states)
    check('E02（3）充分性：构造算法对随机满足条件的 A 得到各项相等，且每步属于 M（%d 例）' % tested, ok_c)
    check('E02（3）必要性：两项和不全相等时，任意 3 步变换后各项都不全相等（随机检验）', ok_n)


# ---------------------------------------------------------------- E03 原创：变号操作
def e03():
    """m×n 数表，每次将和为负的一行或一列全部变号；必在有限次后停止；±1 表至多 mn 次。"""
    def lines(T, m, n):
        res = []
        for i in range(m):
            if sum(T[i]) < 0:
                res.append(('r', i))
        for j in range(n):
            if sum(T[i][j] for i in range(m)) < 0:
                res.append(('c', j))
        return res

    def flip(T, m, n, ln):
        T = [list(r) for r in T]
        if ln[0] == 'r':
            T[ln[1]] = [-x for x in T[ln[1]]]
        else:
            for i in range(m):
                T[i][ln[1]] = -T[i][ln[1]]
        return tuple(tuple(r) for r in T)

    worst = {}
    ok = True
    for (m, n) in [(2, 2), (2, 3), (3, 3), (2, 4)]:
        memo = {}

        def longest(T):
            if T in memo:
                return memo[T]
            L = lines(T, m, n)
            r = 0 if not L else 1 + max(longest(flip(T, m, n, ln)) for ln in L)
            memo[T] = r
            return r

        w = 0
        for bits in itertools.product((1, -1), repeat=m * n):
            T = tuple(tuple(bits[i * n:(i + 1) * n]) for i in range(m))
            w = max(w, longest(T))
        worst[(m, n)] = w
        ok &= w <= m * n
    check('E03（2）±1 数表的最长操作次数不超过 mn（穷举全部选择顺序）', ok, str(worst))
    # 实数表：随机选择顺序，总和严格增加，有限步停止
    ok = True
    for _ in range(300):
        m, n = random.randint(2, 5), random.randint(2, 5)
        T = tuple(tuple(round(random.uniform(-5, 5), 3) for _ in range(n)) for _ in range(m))
        seen = set()
        steps = 0
        while True:
            L = lines(T, m, n)
            if not L:
                break
            s0 = sum(map(sum, T))
            T = flip(T, m, n, random.choice(L))
            ok &= sum(map(sum, T)) > s0 and T not in seen
            seen.add(T)
            steps += 1
            if steps > 2 ** (m * n):
                ok = False
                break
    check('E03（1）实数表：每次操作总和严格增加、状态不重复，随机检验均有限步停止', ok)


# ---------------------------------------------------------------- E04 2020上海高考·T21（3）
def e04():
    def P(a):
        d = [abs(a[0] - x) for x in a[1:]]
        return all(d[i] <= d[i + 1] for i in range(len(d) - 1))

    ok = True
    for m in range(4, 10):
        sols = sorted(p for p in itertools.permutations(range(1, m + 1)) if P(p) and P(p[1:]))
        expect = sorted([tuple(range(1, m + 1)), tuple([2, 1] + list(range(3, m + 1))),
                         tuple(range(m, 0, -1)), tuple([m - 1, m] + list(range(m - 2, 0, -1)))])
        ok &= sols == expect
    check('E04 满足条件的排列恰为 1,2,…,m；2,1,3,…,m；m,m-1,…,1；m-1,m,m-2,…,1（m=4..9 穷举）', ok)


# ---------------------------------------------------------------- E05 2020北京卷·T21（3）
def e05():
    """等比数列满足性质①②；最小反例论证中的关键不等式。"""
    def props(a, N):
        vals = {}
        for idx, v in enumerate(a, start=1):
            vals[v] = idx
        ok1 = all((a[i] ** 2 / a[j]) in vals for i in range(N) for j in range(i) if 2 * (i + 1) - (j + 1) <= len(a))
        ok2 = all(any(a[n] == a[k] ** 2 / a[l] for k in range(n) for l in range(k)) for n in range(2, N))
        return ok1 and ok2

    ok = True
    for a1, r in [(Fr(1), Fr(2)), (Fr(3), Fr(3, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-5), Fr(1, 3)), (Fr(2, 7), Fr(5))]:
        a = [a1 * r ** n for n in range(60)]
        ok &= all(a[i] < a[i + 1] for i in range(59)) and props(a, 25)
    check('E05 递增等比数列（含负项、公比在 (0,1) 内）满足性质①②', ok)
    # 改动一项后性质②在该项处不成立（a_n 落在 a_{n-1} 与 a_1 r^{n-1} 之间）
    ok = True
    for a1, r in [(Fr(1), Fr(2)), (Fr(-1), Fr(1, 3))]:
        for n in range(3, 9):
            g = [a1 * r ** t for t in range(n - 1)]
            lo, hi = g[-1], a1 * r ** (n - 1)
            for x in [lo + (hi - lo) * Fr(s, 7) for s in range(1, 7)]:
                cand = {g[k] ** 2 / g[l] for k in range(n - 1) for l in range(k)}
                ok &= x not in cand
            # 由前 n-1 项按②得到的值都形如 a_1 r^e（e 为整数），没有严格介于 a_{n-1} 与 a_1 r^{n-1} 之间的
            cand = [g[k] ** 2 / g[l] for k in range(n - 1) for l in range(k)]
            ok &= all(not (min(lo, hi) < c < max(lo, hi)) for c in cand)
            ok &= all(any(c == a1 * r ** e for e in range(0, 2 * n)) for c in cand)
    check('E05 a_1r^{2k-l-1}（l<k≤n-1）都不落在 a_{n-1} 与 a_1r^{n-1} 之间', ok)
    # 变号的递增数列：第一个正项 a_N 的下一项不能满足性质②
    ok = True
    for _ in range(2000):
        neg = sorted(random.sample(range(-60, 0), 3))
        pos = sorted(random.sample(range(1, 60), 3))
        a = [Fr(x) for x in neg + pos]
        N = len(neg)  # a[N] 是第一个正项（0 起算）
        n = N + 1
        ok &= not any(a[n] == a[k] ** 2 / a[l] and a[l] > 0 for k in range(n) for l in range(k))
    check('E05 变号时：第一个正项之后的项不能由正项按②表示（随机检验）', ok)


# ---------------------------------------------------------------- E06 2025北京卷·T21（2）（3）
def kn(p):
    x, y = p
    res = []
    for dx, dy in [(3, 4), (4, 3)]:
        for sx in (1, -1):
            for sy in (1, -1):
                q = (x + sx * dx, y + sy * dy)
                if 1 <= q[0] <= 8 and 1 <= q[1] <= 8:
                    res.append(q)
    return res


def e06():
    pts = [(x, y) for x in range(1, 9) for y in range(1, 9)]
    ok = kn((3, 3)) and sorted(kn((3, 3))) == [(6, 7), (7, 6)]
    check('E06（1）第 1 项为 (3,3) 时第 2 项为 (6,7) 或 (7,6)', ok)
    ok = all((p[0] + p[1] + q[0] + q[1]) % 2 == 1 for p in pts for q in kn(p))
    ok &= (3 + 2) % 2 != (4 + 4) % 2
    check('E06（2）相邻两项的横纵坐标之和奇偶相反；(3,2)、(4,4) 横坐标都属于 {3,4,5,6} 而坐标和奇偶不同', ok)
    # 讲义中用到的邻点集合
    ok = sorted(kn((1, 1))) == sorted(kn((8, 8))) == [(4, 5), (5, 4)]
    ok &= sorted(kn((1, 8))) == sorted(kn((8, 1))) == [(4, 4), (5, 5)]
    ok &= sorted(kn((1, 2))) == [(4, 6), (5, 5)] and sorted(kn((2, 1))) == [(5, 5), (6, 4)]
    ok &= sorted(kn((5, 5))) == [(1, 2), (1, 8), (2, 1), (8, 1)]
    check('E06（3）四角与 (1,2)、(2,1)、(5,5) 的邻点集合', ok)

    # 独立确认：对任意两个端点，按“内部点恰用两条边”传播约束，均导出矛盾
    adj = {p: set(kn(p)) for p in pts}

    def contradiction(ends):
        need = {p: (1 if p in ends else 2) for p in pts}
        avail = {p: set(adj[p]) for p in pts}
        forced = {p: set() for p in pts}
        changed = True
        while changed:
            changed = False
            for p in pts:
                if len(avail[p]) < need[p] or len(forced[p]) > need[p]:
                    return True
                if len(avail[p]) == need[p] and forced[p] != avail[p]:
                    for q in avail[p] - forced[p]:
                        forced[p].add(q); forced[q].add(p); changed = True
                if len(forced[p]) == need[p] and avail[p] != forced[p]:
                    for q in avail[p] - forced[p]:
                        avail[p].discard(q); avail[q].discard(p); changed = True
        # 已确定的边构成圈时矛盾
        parent = {p: p for p in pts}

        def find(u):
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            return u
        for p in pts:
            for q in forced[p]:
                if p < q:
                    a, b = find(p), find(q)
                    if a == b:
                        return True
                    parent[a] = b
        return False

    bad = [e for e in itertools.combinations(pts, 2) if not contradiction(set(e))]
    check('E06（3）任取两个端点，约束传播均导出矛盾：64 个点不能排成 K 列', not bad, 'open cases=%d' % len(bad))


# ---------------------------------------------------------------- E07 2016北京卷（理）·T20（2）（3）
def G(a):
    return [n for n in range(1, len(a)) if all(a[k] < a[n] for k in range(n))]


def e07():
    ok = G([-2, 2, -1, 1, 3]) == [1, 4]  # 0 起算，即第 2、5 项
    check('E07（1）A:-2,2,-1,1,3 的 G 时刻为 2、5', ok)
    ok2 = ok3 = True
    for _ in range(20000):
        N = random.randint(2, 9)
        a = [random.randint(-5, 5) for _ in range(N)]
        if any(x > a[0] for x in a):
            ok2 &= len(G(a)) > 0
        b = [Fr(random.randint(-20, 20), 4)]
        for _ in range(N - 1):
            b.append(b[-1] + Fr(random.randint(-20, 4), 4))  # 每步增加至多 1
        ok3 &= len(G(b)) >= b[-1] - b[0]
    check('E07（2）存在 a_n>a_1 时 G(A) 非空（随机）', ok2)
    check('E07（3）a_n-a_{n-1}≤1 时 |G(A)|≥a_N-a_1（随机，含非整数项）', ok3)
    # 取等：a_n=a_1+(n-1)
    ok = all(len(G(list(range(N)))) == N - 1 for N in range(2, 10))
    check('E07（3）a_n=n 时取等，下界不能改进', ok)


# ---------------------------------------------------------------- E08 2019上海高考·T21（2）（3）
def e08():
    def gen_all(n):
        """k_1=0，k_t=k_i+1（i<t）的全部系数序列。"""
        out = [[0]]
        for t in range(1, n):
            out = [s + [s[i] + 1] for s in out for i in range(t)]
        return out

    ok2 = ok3 = True
    for n in range(2, 8):
        for ks in gen_all(n):
            arith = ks == list(range(n))
            hasP = any(ks[t] in ks[:t] for t in range(1, n))
            ok2 &= arith or hasP
            vals = sorted(set(ks))
            ok2 &= vals == list(range(len(vals)))  # 系数取遍 0..max
            Pt = [t for t in range(1, n) if ks[t] in ks[:t]]
            if len(Pt) == 3:
                for a, d in [(Fr(2), Fr(3)), (Fr(-1), Fr(1, 2))]:
                    seq = [a + k * d for k in ks]
                    c = sum(seq[t] for t in Pt)
                    ok3 &= sum(seq) == (n - 3) * a + Fr((n - 3) * (n - 4), 2) * d + c
    check('E08（2）d≠0 时不是等差数列必有具有性质 P 的项；系数集合为 {0,1,…,max}（n≤7 穷举）', ok2)
    check('E08（3）恰有三项具有性质 P 时和为 (n-3)a+(n-3)(n-4)d/2+c（n≤7 穷举）', ok3)
    # n=100：随机生成恰有三项具有性质 P 的数列
    ok = True
    for _ in range(300):
        ks = [0]
        Ppos = set(random.sample(range(2, 100), 3))
        for t in range(1, 100):
            if t in Ppos:
                ks.append(random.choice([v for v in ks if v >= 1]))  # 重复已有的值 v=(v-1)+1
            else:
                ks.append(max(ks) + 1)
        a, d = Fr(random.randint(-9, 9)), Fr(random.randint(1, 9), random.randint(1, 4))
        seq = [a + k * d for k in ks]
        Pt = [t for t in range(1, 100) if ks[t] in ks[:t]]
        ok &= len(Pt) == 3 and all(any(seq[t] == seq[i] + d for i in range(t)) for t in range(1, 100))
        c = sum(seq[t] for t in Pt)
        ok &= sum(seq) == 97 * a + 4656 * d + c
    check('E08（3）n=100：a_1+…+a_100=97a+4656d+c（随机 300 例）', ok)


# ---------------------------------------------------------------- E09 2023北京卷·T21（3）
def e09():
    ok = True
    total = 0
    for m in (3, 4):
        for a in itertools.product(range(1, m + 1), repeat=m):
            A = [0]
            for x in a:
                A.append(A[-1] + x)
            for b in itertools.product(range(1, m + 1), repeat=m):
                B = [0]
                for x in b:
                    B.append(B[-1] + x)
                total += 1
                dA = {}
                for p in range(m + 1):
                    for q in range(p):
                        dA.setdefault(A[p] - A[q], True)
                found = any((B[s] - B[t]) in dA for s in range(m + 1) for t in range(s))
                ok &= found
    check('E09 存在 p>q、s>t 使 A_p+B_t=A_q+B_s（m=3、4 全部数列）', ok, 'cases=%d' % total)
    # 讲义中的论证：A_m≤B_m 时 A_k-B_{r_k}∈{0,…,m-1}
    ok = True
    for _ in range(5000):
        m = random.randint(3, 8)
        a = [random.randint(1, m) for _ in range(m)]
        b = [random.randint(1, m) for _ in range(m)]
        A = [0]; B = [0]
        for x in a: A.append(A[-1] + x)
        for x in b: B.append(B[-1] + x)
        if A[m] > B[m]:
            A, B = B, A
        r = [max(i for i in range(m + 1) if B[i] <= A[k]) for k in range(m + 1)]
        ok &= all(0 <= A[k] - B[r[k]] <= m - 1 for k in range(m + 1))
    check('E09 A_m≤B_m 时 0≤A_k-B_{r_k}≤m-1（随机）', ok)


# ---------------------------------------------------------------- E10 2024新高考Ⅰ卷·T19
def partitionable(S):
    S = sorted(S)
    if not S:
        return True
    x = S[0]
    rest = set(S[1:])
    for d in range(1, (S[-1] - x) // 3 + 1):
        g = {x + d, x + 2 * d, x + 3 * d}
        if g <= rest:
            if partitionable(rest - g):
                return True
    return False


def e10():
    good = lambda m, i, j: partitionable(set(range(1, 4 * m + 3)) - {i, j})
    ok = sorted((i, j) for i in range(1, 7) for j in range(i + 1, 7) if good(1, i, j)) == [(1, 2), (1, 6), (5, 6)]
    check('E10（1）m=1 时 (i,j)=(1,2)、(1,6)、(5,6)', ok)
    ok = all(good(m, 2, 13) for m in range(3, 7))
    check('E10（2）m=3..6 时 (2,13)-可分', ok)
    # 讲义中的两族：(4p+1,4q+2)（p≤q）与 (4p+2,4q+1)（q-p≥2）
    ok = True
    vals = {}
    for m in range(1, 6):
        fam = {(4 * p + 1, 4 * q + 2) for p in range(m + 1) for q in range(p, m + 1)}
        fam |= {(4 * p + 2, 4 * q + 1) for p in range(m + 1) for q in range(p + 2, m + 1)}
        ok &= len(fam) == m * m + m + 1 and all(good(m, i, j) for (i, j) in fam)
        n = 4 * m + 2
        cnt = sum(good(m, i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1))
        Pm = Fr(cnt, n * (n - 1) // 2)
        vals[m] = Pm
        ok &= Pm > Fr(1, 8) and Fr(m * m + m + 1, n * (n - 1) // 2) > Fr(1, 8)
    check('E10（3）两族共 m²+m+1 对均可分，且 P_m>1/8（m=1..5 精确计数）', ok, str({k: str(v) for k, v in vals.items()}))
    # 一般的 (2,4t+1) 构造：{1..4t+2}\{2,4t+1} 以公差 t 分组
    ok = True
    for t in range(2, 12):
        groups = [[r + s * t for s in range(4)] for r in [1] + list(range(3, t + 1)) + [t + 2]]
        flat = sorted(x for g in groups for x in g)
        ok &= flat == sorted(set(range(1, 4 * t + 3)) - {2, 4 * t + 1})
    check('E10 公差 t 的分组恰覆盖 {1,…,4t+2}\\{2,4t+1}（t=2..11）', ok)


# ---------------------------------------------------------------- E11 2026北京卷·T21（Ⅱ）（Ⅲ）
def quads(m, n):
    Q = []
    for k in range(m):
        for l in range(k + 1, m):
            for p in range(n):
                for q in range(p + 1, n):
                    if (l - k) - (q - p) in (-2, 2):
                        Q.append((k, l, p, q))
    return Q


def e11():
    m, n = 4, 5
    Q = quads(m, n)
    best = 0
    for mask in range(1 << (m * n)):
        okm = True
        for (k, l, p, q) in Q:
            s = ((mask >> (k * n + p)) & 1) + ((mask >> (k * n + q)) & 1) + ((mask >> (l * n + p)) & 1) + ((mask >> (l * n + q)) & 1)
            if s != 2:
                okm = False
                break
        if okm:
            best = max(best, bin(mask).count('1'))
    check('E11（Ⅱ）m=4，n=5 时 1 的个数的最大值为 12（2^20 个数表穷举）', best == 12)
    # 讲义中的四个两两不交的四元组与例子
    four = [(0, 1, 0, 3), (0, 1, 1, 4), (2, 3, 0, 3), (2, 3, 1, 4)]
    cells = [(k, p) for (k, l, p, q) in four for (k, p) in [(k, p), (k, q), (l, p), (l, q)]]
    ok = all(x in Q for x in four) and len(set(cells)) == 16 and all(c[1] != 2 for c in cells)
    ex = [[1, -1, 1, -1, 1], [-1, 1, 1, 1, -1], [-1, 1, 1, 1, -1], [1, -1, 1, -1, 1]]
    ok &= all(ex[k][p] + ex[k][q] + ex[l][p] + ex[l][q] == 0 for (k, l, p, q) in Q) and sum(r.count(1) for r in ex) == 12
    check('E11（Ⅱ）四个不交的四元组覆盖第 1、2、4、5 列；讲义中的数表具有性质 P 且含 12 个 1', ok)

    # （Ⅲ）回溯枚举 6×6 具有性质 P 且 a11=1 的数表，逐一检验 a_ij=a_i1 a_1j
    m = n = 6
    Q6 = quads(6, 6)
    byLast = {}
    for (k, l, p, q) in Q6:
        last = max(k * n + p, k * n + q, l * n + p, l * n + q)
        byLast.setdefault(last, []).append((k, l, p, q))
    A = [[0] * n for _ in range(m)]
    sols = []

    def rec(idx):
        if idx == m * n:
            sols.append([r[:] for r in A])
            return
        i, j = divmod(idx, n)
        for v in ((1,) if idx == 0 else (1, -1)):
            A[i][j] = v
            if all(A[k][p] + A[k][q] + A[l][p] + A[l][q] == 0 for (k, l, p, q) in byLast.get(idx, [])):
                rec(idx + 1)
        A[i][j] = 0

    rec(0)
    ok = bool(sols) and all(S[i][j] == S[i][0] * S[0][j] for S in sols for i in range(m) for j in range(n))
    check('E11（Ⅲ）全部具有性质 P 且 a11=1 的 6×6 数表都满足 a_ij=a_i1·a_1j', ok, 'tables=%d' % len(sols))

    # 讲义中的推导：c_{kl}(p)=a_kp a_lp；行距 3 时为常数，行距 4 时以 2 为周期，行距 1 时以 3 为周期
    ok = True
    for S in sols:
        c = lambda k, l: [S[k][p] * S[l][p] for p in range(n)]
        for k in range(m):
            for l in range(k + 1, m):
                v = c(k, l)
                if l - k == 3:
                    ok &= len(set(v)) == 1
                if l - k == 4:
                    ok &= all(v[p] == v[p + 2] for p in range(n - 2))
                if l - k == 1:
                    ok &= all(v[p] == v[p + 3] for p in range(n - 3))
    check('E11（Ⅲ）推导中各行对乘积列的周期性质', ok)


# ---------------------------------------------------------------- 图形坐标
def figures():
    # 图 E06：四角及 (1,2)、(2,1) 的邻点
    ok = sorted(kn((1, 2)) + kn((2, 1))) == [(4, 6), (5, 5), (5, 5), (6, 4)]
    # 图 E10：m=3，删去 2、13，三组公差为 3
    groups = [[1, 4, 7, 10], [3, 6, 9, 12], [5, 8, 11, 14]]
    ok &= sorted(x for g in groups for x in g) == sorted(set(range(1, 15)) - {2, 13})
    check('图形中的点与分组', ok)


def main():
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, figures):
        fn()
    bad = [n for n, ok in RESULTS if not ok]
    print('%d checks, %d failed' % (len(RESULTS), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
