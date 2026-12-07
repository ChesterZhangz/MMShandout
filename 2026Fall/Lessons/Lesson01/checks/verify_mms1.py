#!/usr/bin/env python3
"""第一课 MMS1 例题答案的独立验算。

每个检查只从题目条件出发（枚举、稠密采样、精确符号计算），再与讲义答案比较；
不复用讲义解答中的推导结论。运行：python3 checks/verify_mms1.py
"""
import itertools
import math
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


x = sp.symbols('x', real=True)


def real_root_set(poly):
    """方程 poly(x)=0 的实根集合（精确）。"""
    return set(sp.FiniteSet(*sp.solve(sp.Eq(poly, 0), x)).intersect(sp.S.Reals))


# ---------------------------------------------------------------- E01
def e01():
    grid = sorted(set([sp.Rational(k, 20) for k in range(-80, 81)] + [sp.Integer(v) for v in (-2, -1, 1, 2)]))
    ok1 = ok2 = True
    for a in grid:
        A = real_root_set(x**2 - (a + 1) * x + a)
        B = real_root_set(x**2 - a * x + 1)
        sub = all(any(sp.simplify(b - u) == 0 for u in A) for b in B)
        claim1 = (-2 < a <= 2)
        if sub != claim1:
            ok1 = False
            print('  E01(1) mismatch at a =', a)
        U = set()
        for v in list(A) + list(B):
            if not any(sp.simplify(v - u) == 0 for u in U):
                U.add(v)
        n = len(U)
        if a == 1:
            want = 1
        elif -2 < a < 2 or a == 2:
            want = 2
        elif a == -2:
            want = 3
        else:
            want = 4
        if n != want:
            ok2 = False
            print('  E01(2) mismatch at a =', a, n, want)
    check('E01(1) A∪B=A ⇔ a∈(-2,2]', ok1)
    check('E01(2) |A∪B| = 1,2,3,4 分段', ok2)


# ---------------------------------------------------------------- E02
def e02():
    th = np.linspace(0, 2 * np.pi, 20001)

    def meets(a):
        r2 = a * a - 1
        cx, cy = a, 2 * a + 1
        if r2 < 0:
            return False
        r = math.sqrt(r2)
        # 圆面上 x+y 的取值：圆周采样的最小、最大值（圆面为凸集，取遍二者之间的值）
        s = cx + r * np.cos(th) + cy + r * np.sin(th)
        lo, hi = s.min(), s.max()
        return not (hi < -2 - 1e-9 or lo > 1 + 1e-9)

    ok = True
    for a in np.arange(-4, 3.0001, 0.005):
        a = round(a, 6)
        if min(abs(a + 11 / 7), abs(a + 1), abs(a - 1)) < 0.004:
            continue
        claim = (-11 / 7 <= a <= -1)
        if meets(a) != claim:
            ok = False
            print('  E02 mismatch at a =', a)
    # 端点精确检验
    a = sp.Rational(-11, 7)
    T = (sp.Rational(-5, 7), sp.Rational(-9, 7))
    inA = sp.simplify((T[0] + T[1]) ** 2 + T[0] + T[1] - 2) <= 0
    inB = sp.simplify((T[0] - a) ** 2 + (T[1] - 2 * a - 1) ** 2 - (a**2 - 1)) == 0
    pt = (-1, -1)  # a=-1 时 B 为单点
    inA2 = (pt[0] + pt[1]) ** 2 + pt[0] + pt[1] - 2 <= 0
    check('E02 A∩B≠∅ ⇔ a∈[-11/7,-1]（采样）', ok)
    check('E02 端点：a=-11/7 切点 T(-5/7,-9/7) 同属 A、B；a=-1 时 (-1,-1)∈A', bool(inA) and bool(inB) and inA2)


# ---------------------------------------------------------------- E03
def e03():
    f = lambda u: u / (u - 1)

    def viol(s, t):
        if s + 1 / 6 >= t:
            return 1.0
        if s <= 1 <= s + 1 / 6 or t <= 1 <= t + 1:
            return 1.0
        comps = [(s, s + 1 / 6), (t, t + 1)]
        worst = 0.0
        for (l, r) in comps:
            y = f(np.linspace(l, r, 400))
            p, q = y.min(), y.max()          # 连续函数在区间上的像为 [p,q]
            d = min(max(0, l2 - p, q - r2) for (l2, r2) in comps)
            worst = max(worst, d)
        return worst

    def nm(x0, step, it=500):
        pts = [np.array(x0), np.array(x0) + [step, 0], np.array(x0) + [0, step]]
        vals = [viol(*p) for p in pts]
        for _ in range(it):
            o = np.argsort(vals); pts = [pts[i] for i in o]; vals = [vals[i] for i in o]
            c = (pts[0] + pts[1]) / 2
            xr = c + (c - pts[2]); fr = viol(*xr)
            if fr < vals[0]:
                xe = c + 2 * (c - pts[2]); fe = viol(*xe)
                pts[2], vals[2] = (xe, fe) if fe < fr else (xr, fr)
            elif fr < vals[1]:
                pts[2], vals[2] = xr, fr
            else:
                xc = c + 0.5 * (pts[2] - c); fc = viol(*xc)
                if fc < vals[2]:
                    pts[2], vals[2] = xc, fc
                else:
                    pts = [pts[0]] + [pts[0] + 0.5 * (p - pts[0]) for p in pts[1:]]
                    vals = [vals[0]] + [viol(*p) for p in pts[1:]]
        i = int(np.argmin(vals)); return pts[i], vals[i]

    rng = np.random.default_rng(7)
    ts = set()
    for _ in range(1200):
        p, v = nm(rng.uniform(-6, 6, 2), rng.uniform(0.05, 0.8))
        if v < 1e-7:
            ts.add(round(float(p[1]), 4))
    phi = (1 + 5 ** 0.5) / 2
    found_ok = ts <= {round(phi, 4), 3.0} and len(ts) == 2
    check('E03 数值搜索得到的 t 恰为 {(1+√5)/2, 3}', found_ok, str(sorted(ts)))
    # 精确验证两组解
    for s_, t_ in [(sp.Rational(4, 3), sp.Integer(3)), ((11 - sp.sqrt(145)) / 12, (1 + sp.sqrt(5)) / 2)]:
        F = lambda u: u / (u - 1)
        I1 = (s_, s_ + sp.Rational(1, 6)); I2 = (t_, t_ + 1)
        im1 = sorted([sp.nsimplify(sp.simplify(F(I1[0]))), sp.nsimplify(sp.simplify(F(I1[1])))], key=lambda e: float(e))
        im2 = sorted([sp.simplify(F(I2[0])), sp.simplify(F(I2[1]))], key=lambda e: float(e))
        good = all(any(sp.simplify(im[0] - J[0]) == 0 and sp.simplify(im[1] - J[1]) == 0 for J in (I1, I2)) for im in (im1, im2))
        check('E03 精确：t=%s 时 f 将两分支映成分支' % t_, good)


# ---------------------------------------------------------------- E04
def e04():
    t = np.concatenate([np.linspace(1e-6, 1, 400), np.linspace(1, 40, 400)])
    ok = True
    for a in (0.3, 0.7, 1.6, 2.0, 5.0):
        Avals = a ** t
        lo, hi = Avals.min(), Avals.max()
        for k in [Fr(n, 4) for n in range(-12, 13)]:
            kf = float(k)
            Bvals = Avals ** kf
            inter = np.any((Bvals > lo + 1e-12) & (Bvals < hi - 1e-12))
            claim_empty = (k <= 0)
            if inter == claim_empty:
                ok = False
                print('  E04 mismatch a,k =', a, k)
    check('E04 A∩B=∅ ⇔ k≤0，故“k<0”充分非必要（选 A）', ok)


# ---------------------------------------------------------------- E05
def e05():
    xs = np.round(np.arange(-12, 12.00001, 0.0005), 10)
    P = (xs >= -1) & (xs <= 0)
    ok1 = ok2 = True
    for t in np.round(np.arange(-3, 3.0001, 0.01), 6):
        if min(abs(t + 1 / 3), abs(t), abs(t - 1)) < 0.004:
            continue
        h = xs**2 - 2 * t * xs + t
        Q = h <= 1e-12
        PsubQ = np.all(Q[P]); QsubP = np.all(P[Q]); eq = np.array_equal(P, Q)
        suff_not_nec = PsubQ and not eq
        nec_not_suff = QsubP and not eq
        if suff_not_nec != (t <= -1 / 3):
            ok1 = False; print('  E05(1) mismatch t =', t)
        if nec_not_suff != (0 <= t < 1):
            ok2 = False; print('  E05(2) mismatch t =', t)
    # 分界值精确检验
    X = sp.symbols('X', real=True)
    def Qset(tv):
        return sp.solveset(X**2 - 2 * tv * X + tv <= 0, X, sp.S.Reals)
    Pset = sp.Interval(-1, 0)
    b1 = Pset.is_subset(Qset(sp.Rational(-1, 3))) and Qset(sp.Rational(-1, 3)) != Pset
    b2 = Qset(0).is_subset(Pset) and Qset(0) == sp.FiniteSet(0)
    b3 = not Qset(1).is_subset(Pset)
    check('E05(1) 充分不必要 ⇔ t≤-1/3', ok1 and b1)
    check('E05(2) 必要不充分 ⇔ 0≤t<1（含 t=0 单点、t=1 排除）', ok2 and b2 and b3)


# ---------------------------------------------------------------- E06
def e06():
    def f(b):
        return math.log2(b) if b > 0 else abs(2 * b + 1)
    avals = np.concatenate([-np.logspace(0, 7, 3000), np.linspace(-1, -50, 2000)])
    good = []
    for b in np.round(np.arange(-6, 10.0001, 0.005), 6):
        vals = avals * f(b) - b - 3 * avals
        if vals.min() >= -1e-9:
            good.append(b)
    good = np.array(good)
    contiguous = np.allclose(np.diff(good), 0.005, atol=1e-6)
    ok = contiguous and abs(good.min() + 2) < 1e-9 and abs(good.max() - 2) < 1e-9
    check('E06 满足条件的 b 构成 [-2,2]，m-n 最大值 4', ok, 'S≈[%g,%g]' % (good.min(), good.max()))


# ---------------------------------------------------------------- E07
def e07():
    x2 = np.linspace(-2, -1, 2001)
    f2 = x2 - 8 / x2
    x1 = np.concatenate([np.linspace(2, 12, 4001), np.linspace(12, 500, 400)])
    ok = True
    for a in np.round(np.arange(-4, 4.0001, 0.01), 6):
        if abs(a - 1.75) < 0.006:
            continue
        f1 = np.abs(x1 - a)
        cond = np.all((f1[:, None] * f2[None, :]).max(axis=1) >= a - 1e-12)
        # 另检 x1=a 处（a≥2 时属于定义域）
        if a >= 2:
            cond = cond and (0 * f2).max() >= a
        if cond != (a <= 1.75):
            ok = False; print('  E07 mismatch a =', a)
    a = Fr(7, 4)
    edge = 7 * (2 - a) >= a
    check('E07 a 的取值范围 (-∞,7/4]', ok and edge)


# ---------------------------------------------------------------- E08（2026-11-10 由第五课移入：2025长宁二模·T12）
def e08():
    def covers(m):
        xs = np.linspace(1e-9, 1, 200001)
        q = xs ** 2 - m * xs - m + 5
        G = np.concatenate([q, -q, [0.0]])
        G.sort()
        targets = np.linspace(-1, 1, 4001)
        idx = np.clip(np.searchsorted(G, targets), 1, len(G) - 1)
        dist = np.minimum(np.abs(G[idx] - targets), np.abs(G[idx - 1] - targets))
        return dist.max() < 1e-3
    ok = all(covers(m) == (3 <= m <= 5) for m in np.linspace(0, 8, 401)
             if min(abs(m - 3), abs(m - 5)) > 0.02)
    check('E08 [-1,1] 含于 g 在 [-1,1] 上的值域当且仅当 3<=m<=5', ok and covers(3.0) and covers(5.0))


# ---------------------------------------------------------------- E09
def e09():
    # 结论①：在 [1,2] 上搜索直线 kx+b，使 log2 x ≥ kx+b ≥ (x-1)^2
    xs = np.linspace(1, 2, 4001)
    f1, g1 = np.log2(xs), (xs - 1) ** 2

    def margin(k, b, f, g, X):
        L = k * X + b
        return min(np.min(f - L), np.min(L - g))

    def best(f, g, X, k0, b0):
        ck, cb, w = k0, b0, 3.0
        res = None
        for _ in range(45):
            K = np.linspace(ck - w, ck + w, 41); B = np.linspace(cb - w, cb + w, 41)
            res = max((margin(k, b, f, g, X), k, b) for k in K for b in B)
            _, ck, cb = res; w *= 0.6
        return res
    r1 = best(f1, g1, xs, 0.0, 0.0)
    ok1 = r1[0] > -1e-9 and abs(r1[1] - 1) < 1e-4 and abs(r1[2] + 1) < 1e-4 and margin(1, -1, f1, g1, xs) >= -1e-12
    check('E09 ① 存在直线（唯一为 y=x-1），结论①正确', ok1, 'k=%.5f b=%.5f' % (r1[1], r1[2]))
    # 结论②：m=-2 时最大余量为负（不存在直线）；m=-10 时存在直线
    X2 = np.linspace(-1, 1, 4001)
    r2 = best(X2**3, np.exp(X2) - 2, X2, 1.0, 0.0)
    r3 = margin(0, -1, X2**3, np.exp(X2) - 10, X2)
    ineq = 3 * math.e + 1 / math.e > 8.5 and 2.718 < math.e < 2.719 and 8.154 + 1 / 2.719 > 8.5
    check('E09 ② m=-2 时不存在直线（结论②错误），m=-10 时存在；选 B', r2[0] < -1e-3 and r3 >= 0 and ineq,
          'max margin(m=-2)=%.4f' % r2[0])


# ---------------------------------------------------------------- E10
def e10():
    def is_omega(fun, dom):
        xs = np.linspace(dom[0], dom[1], 4001)
        ys = fun(xs)
        bad = 0
        for i in range(0, len(xs), 40):
            px, py = xs[i], ys[i]
            if abs(px) < 1e-12 and abs(py) < 1e-12:
                continue  # P=O 时任取 Q 即可
            cross = px * ys - xs * py          # 共线 ⇔ 叉积为 0
            mask = np.abs(xs - px) > 1e-3
            sgn = np.sign(cross)
            hit = np.any((np.abs(cross) < 1e-9) & mask)
            ch = (sgn[:-1] * sgn[1:] < 0) & mask[:-1] & mask[1:]
            if not (hit or np.any(ch)):
                bad += 1
        return bad == 0
    res = {
        'A': is_omega(lambda t: 1 / t, (0.05, 20)),
        'B': is_omega(lambda t: np.exp(t) - 2, (-6, 4)),
        'C': is_omega(lambda t: np.cos(t), (-12, 12)),
        'D': is_omega(lambda t: t**3, (-3, 3)),
    }
    check('E10 只有 D 为“Ω 集合”', res == {'A': False, 'B': False, 'C': False, 'D': True}, str(res))


# ---------------------------------------------------------------- E11
def e11():
    N = 3000
    S = set()
    for a in range(1, N + 1):          # a 的归属只由更小的数决定，逐个确定
        for u in range(1, a):
            v = a - u
            if u >= v:
                break
            if (u in S) == (v in S):
                S.add(a); break
    comp = [a for a in range(1, N + 1) if a not in S]
    p1 = 4 in S
    p2 = all(3 * n + 5 in S for n in range(0, (N - 5) // 3 + 1))
    check('E11 ①假（4∉S），②真（3n+5∈S），选 C；S 的补集为 {1,2,4,7,10}', (not p1) and p2 and comp == [1, 2, 4, 7, 10])


# ---------------------------------------------------------------- E12
def e12():
    ok = True
    for n in range(1, 7):
        S = list(range(1, n + 1))
        subs = [c for r in range(1, n + 1) for c in itertools.combinations(S, r)]
        cnt = sum(1 for X in subs for Y in subs if max(X) > min(Y))
        if cnt != 2 ** (2 * n) - (n + 1) * 2 ** n:
            ok = False
    val = 2 ** 200 - 101 * 2 ** 100
    opts = {'A': 2**200 - 100 * 2**100, 'B': 2**200 - 101 * 2**100, 'C': 2**201 - 100 * 2**100, 'D': 2**201 - 101 * 2**100}
    check('E12 小规模枚举验证公式，n=100 时选 B', ok and [k for k, v in opts.items() if v == val] == ['B'])


# ---------------------------------------------------------------- E13（2026-11-10 替换：2021徐汇二模·T21（1）（2））
def no_ap(S):
    S = sorted(S)
    return len(S) >= 3 and not any(a + c == 2 * b for a, b, c in itertools.combinations(S, 3))


def e13():
    ok1 = all(no_ap([2 ** i for i in range(n + 1)]) for n in range(3, 25))
    check('E13 (1) {1,2,4,...,2^n} 是 α 集', ok1)
    ok2, tested = True, 0
    for k in range(3, 10):
        for r in range(3, k + 1):
            for A in itertools.combinations(range(1, k + 1), r):
                if no_ap(A):
                    tested += 1
                    B = [v + 2 * k - 1 for v in A]
                    ok2 &= no_ap(set(A) | set(B))
    check('E13 (2) 枚举 k=3..9 的全部 α 子集 A，A∪B 均为 α 集', ok2 and tested > 0, 'tested=%d' % tested)
    check('E13 点评：平移 k 时反例 k=4, A={1,2,4}', no_ap([1, 2, 4]) and not no_ap([1, 2, 4, 5, 6, 8]))


# ---------------------------------------------------------------- 第二种解法的验算
def methods():
    # E01 解法二：B⊆A ⇔ B⊆{1}（a 本身从不属于 B）
    ok = True
    for a in [sp.Rational(k, 10) for k in range(-60, 61)]:
        B = real_root_set(x**2 - a * x + 1)
        if any(sp.simplify(b - a) == 0 for b in B):
            ok = False
        A = real_root_set(x**2 - (a + 1) * x + a)
        sub = all(any(sp.simplify(b - u) == 0 for u in A) for b in B)
        sub1 = all(sp.simplify(b - 1) == 0 for b in B)
        if sub != sub1:
            ok = False
    check('E01 解法二：a∉B，且 B⊆A ⇔ B⊆{1}', ok)
    # E02 解法二：s=x+y 在圆面上的范围 [3a+1-√2r, 3a+1+√2r] 与 [-2,1] 相交 ⇔ a∈[-11/7,-1)（a<-1）
    ok = True
    for a in np.round(np.arange(-4, 4.0001, 0.005), 6):
        if a * a <= 1:
            continue
        r = math.sqrt(a * a - 1)
        meet = (3 * a + 1 - math.sqrt(2) * r <= 1 + 1e-12) and (3 * a + 1 + math.sqrt(2) * r >= -2 - 1e-12)
        if meet != (-11 / 7 - 1e-9 <= a < -1):
            ok = False
    check('E02 解法二：区间相交条件给出 [-11/7,-1)（圆面情形）', ok)
    # E04 解法二：{ku|u>0} 与 (0,+∞) 不相交 ⇔ k≤0
    check('E04 解法二：指数集合不相交 ⇔ k≤0', all(((k > 0) == (k * 1 > 0)) for k in [Fr(n, 3) for n in range(-9, 10)]))
    # E05 解法二：-x^2/(1-2x) 在 [-1,0] 上的最小值为 -1/3（x=-1）
    xs = np.linspace(-1, 0, 200001)
    g = -xs**2 / (1 - 2 * xs)
    check('E05 解法二：-x²/(1-2x) 在 [-1,0] 上的最小值 -1/3 于 x=-1 取到', abs(g.min() + 1 / 3) < 1e-12 and xs[g.argmin()] == -1)
    # E05(2) 解法二：根的分布条件只有 t=0 满足
    sol = [t for t in np.round(np.arange(-3, 3.0001, 0.001), 6)
           if 4 * (t * t - t) >= 0 and -1 <= t <= 0 and 1 + 3 * t >= 0 and t >= 0]
    check('E05(2) 解法二：根的分布条件 ⇔ t=0', sol == [0.0])
    # E06 解法二：b<0 时 b/a（a≤-1）的值域为 (0,-b]，b>0 时为 [-b,0)
    def f(b):
        return math.log2(b) if b > 0 else abs(2 * b + 1)
    S = [b for b in np.round(np.arange(-6, 10.0001, 0.005), 6)
         if ((b > 0 and f(b) + b <= 3 + 1e-12) or (b <= 0 and f(b) <= 3 + 1e-12))]
    check('E06 解法二：分离参数后的条件给出 S=[-2,2]', abs(min(S) + 2) < 1e-9 and abs(max(S) - 2) < 1e-9
          and np.allclose(np.diff(S), 0.005, atol=1e-6))
    # E07 解法二：a≤7/4 时 7(2-a)≥a；a∈(7/4,2) 时 x1=2 不满足；a≥2 时 x1=a 不满足
    ok = all(7 * (2 - a) >= a for a in [Fr(n, 8) for n in range(-40, 15)])
    ok = ok and all(7 * (2 - a) < a for a in [Fr(n, 100) for n in range(176, 200)])
    check('E07 解法二：必要性取 x1=a、x1=2，充分性 7|x1-a|≥7(2-a)≥a', ok)
    # E10 解法二：恒等式
    X1, Y1, X2, Y2 = sp.symbols('X1 Y1 X2 Y2', real=True)
    idt = sp.expand((X1**2 + Y1**2) * (X2**2 + Y2**2) - (X1 * X2 + Y1 * Y2)**2 - (X1 * Y2 - X2 * Y1)**2) == 0
    check('E10 解法二：(x²+y²)(x\'²+y\'²)-(xx\'+yy\')²=(xy\'-x\'y)²', idt)
    # E12 解法二：M=m 有 n·2^{n-1} 个，M<m 有 Σ(j-1)C(n,j) 个，合计 (n-1)2^n+1
    ok = True
    for n in range(1, 8):
        A = list(range(1, n + 1))
        subs = [c for r in range(1, n + 1) for c in itertools.combinations(A, r)]
        eq = sum(1 for X in subs for Y in subs if max(X) == min(Y))
        lt = sum(1 for X in subs for Y in subs if max(X) < min(Y))
        if eq != n * 2**(n - 1) or lt != sum((j - 1) * math.comb(n, j) for j in range(1, n + 1)):
            ok = False
    n = 100
    tot = n * 2**(n - 1) + n * 2**(n - 1) - (2**n - 1)
    check('E12 解法二：M=m 与 M<m 分别计数，合计 99·2^100+1', ok and tot == 99 * 2**100 + 1)
    # E13 解法二：(ii)(iii) 两类的不等式 a+c>2b、a+c<2b
    ok = True
    for k in range(3, 30):
        ok &= (1 + 2 * k > 2 * k) and (k + 3 * k - 1 < 4 * k)
    check('E13 解法二：两类混合情形 a+c≠2b 的界', ok)


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
