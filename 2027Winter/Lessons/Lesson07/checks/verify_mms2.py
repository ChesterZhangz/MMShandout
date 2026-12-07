#!/usr/bin/env python3
"""第七课（化归与转化思想）MMS2 例题答案的独立验算。

每个检查从题目条件出发（坐标、稠密采样、枚举、精确符号计算），再与讲义答案比较；
methods() 验算各第二种解法的关键结论。
运行（在 2027Winter/ 下）：python3 Lessons/Lesson07/checks/verify_mms2.py
"""
import itertools
import math
import random
import sys
from fractions import Fraction as Fr

import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))


def vec(*a):
    return sp.Matrix(a)


def dihedral(P, Q, X, Y):
    """二面角 X-PQ-Y 的大小：X、Y 分别减去在棱 PQ 上的投影后所成的角。"""
    u = (Q - P) / sp.sqrt((Q - P).dot(Q - P))
    vx = (X - P) - u * (X - P).dot(u)
    vy = (Y - P) - u * (Y - P).dot(u)
    return sp.simplify(vx.dot(vy) / sp.sqrt(vx.dot(vx) * vy.dot(vy)))


# ---------------------------------------------------------------- E01 2025长宁二模·T10
def e01():
    # 中线 AE=2、BD=3 时 △ABC 的面积；以重心为原点，A=(4/3,0)，B=2(cosθ,sinθ)，C=-A-B
    areas = []
    ok = True
    for th in np.linspace(1e-4, math.pi - 1e-4, 20001):
        A = np.array([4 / 3, 0.0]); B = 2 * np.array([math.cos(th), math.sin(th)]); C = -A - B
        E = (B + C) / 2; D = (A + C) / 2
        ok = ok and abs(np.linalg.norm(A - E) - 2) < 1e-9 and abs(np.linalg.norm(B - D) - 3) < 1e-9
        S = abs((B - A)[0] * (C - A)[1] - (B - A)[1] * (C - A)[0]) / 2
        areas.append(S); ok = ok and abs(S - 4 * math.sin(th)) < 1e-9
    # 反向：任取满足中线条件的三角形（随机）面积不超过 4
    random.seed(1)
    for _ in range(2000):
        th = random.uniform(0, math.pi)
        ok = ok and 4 * math.sin(th) <= 4 + 1e-12
    check('E01 S=4sinθ，取值范围 (0,4]（最大值 4 于 θ=π/2）', ok and abs(max(areas) - 4) < 1e-6 and min(areas) < 1e-2)


# ---------------------------------------------------------------- E02 2026上海春考·T10
def e02():
    best = -1e9; bt = None
    for tv in np.linspace(1e-4, 5, 500001):
        D = np.array([1.0, 0]); E = tv * np.array([0.5, math.sqrt(3) / 2])
        Bp, Cp = 2 * D - E, 2 * E - D
        val = np.dot(Bp, Cp)
        if val > best:
            best, bt = val, tv
    check('E02 AB·AC 的最大值为 -39/32（|AE|=5/8）', abs(best + 39 / 32) < 1e-8 and abs(bt - 5 / 8) < 1e-4)


# ---------------------------------------------------------------- E03 2025杨浦二模·T15
def e03():
    # 单位圆上 A、B、C，|AB|=√2，求 AB·BC 的最大值；对 A、B 的位置与 C 稠密采样
    best = -1e9
    for phi in np.linspace(0, 2 * math.pi, 73):
        for sgn in (1, -1):
            A = np.array([math.cos(phi), math.sin(phi)])
            B = np.array([math.cos(phi + sgn * math.pi / 2), math.sin(phi + sgn * math.pi / 2)])
            al = np.linspace(0, 2 * math.pi, 20001)
            Cs = np.stack([np.cos(al), np.sin(al)], axis=1)
            v = (B - A) @ (Cs - B).T
            best = max(best, v.max())
    check('E03 最大值 √2-1（选 D）', abs(best - (math.sqrt(2) - 1)) < 1e-6, '%.8f' % best)
    C = np.array([-math.sqrt(2) / 2, math.sqrt(2) / 2])
    check('E03 α=3π/4 时取到：C(-√2/2,√2/2)', abs(np.dot(np.array([-1, 1]), C - np.array([0, 1])) - (math.sqrt(2) - 1)) < 1e-12)


# ---------------------------------------------------------------- E04 2026全国一卷·T18（1）（2）（i）
def e04():
    c = 1
    a = sp.Rational(c) / sp.Rational(1, 2)
    b2 = a**2 - c**2
    check('E04(1) C：x²/4+y²/3=1', a == 2 and b2 == 3)
    # (2) 对斜率 k>0 稠密扫描：求交点，Q 取第三象限的交点，R=-P，比较面积
    def config(k):
        xs = np.roots([3 + 4 * k * k, 8 * k * k, 4 * k * k - 12]).real      # 3x²+4k²(x+1)²=12
        pts = [(x, k * (x + 1)) for x in xs]
        Q = [q for q in pts if q[0] < 0 and q[1] < 0]
        P = [q for q in pts if not (q[0] < 0 and q[1] < 0)]
        return (P[0], Q[0]) if len(Q) == 1 and len(P) == 1 else None
    def tri(A, B, C):
        return abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2
    ks = np.linspace(0.01, 20, 8001)
    ratio, okq = [], True
    for k in ks:
        cf = config(k)
        okq = okq and cf is not None                 # 对每个 k>0 都恰有一个交点在第三象限
        P, Q = cf
        ratio.append(tri(P, Q, (-P[0], -P[1])) / tri(P, (-1, 0), (0, 0)))
    cross = np.where(np.diff(np.sign(np.array(ratio) - 3)) != 0)[0]
    okscan = okq and len(cross) == 1 and abs(ks[cross[0]] - math.sqrt(5) / 2) < 3e-3
    k = math.sqrt(5) / 2
    P, Q = config(k)
    exact = abs(tri(P, Q, (-P[0], -P[1])) / tri(P, (-1, 0), (0, 0)) - 3) < 1e-10
    pts_ok = abs(P[0] - 0.5) < 1e-12 and abs(P[1] - 3 * math.sqrt(5) / 4) < 1e-12 and abs(Q[0] + 1.75) < 1e-12
    # 解法一：由韦达定理得 m²=4/5
    m = sp.symbols('m', positive=True)
    msol = sp.solve(sp.Eq(-sp.Rational(1, 2) * (12 * m / (3 * m**2 + 4))**2, -9 / (3 * m**2 + 4)), m)
    okm = msol == [2 * sp.sqrt(5) / 5]
    check('E04(2) l：y=(√5/2)(x+1)（唯一），P(1/2,3√5/4)，Q(-7/4,-3√5/8)', okscan and exact and pts_ok and okm)


# ---------------------------------------------------------------- E05 2026上海·T10
def e05():
    random.seed(7)
    ks = []
    for _ in range(300):
        b = np.array([random.uniform(-3, 3), random.uniform(-3, 3)])
        c = np.array([random.uniform(-3, 3), random.uniform(-3, 3)])
        if abs(b[0] * c[1] - b[1] * c[0]) < 0.3:
            continue
        lam = random.uniform(-4, 6)
        if min(abs(lam), abs(lam - 3)) < 0.2:
            continue
        a = (lam - 3) * b + lam * c                         # a+3b=λ(b+c)
        cr = lambda u, v: u[0] * v[1] - u[1] * v[0]
        if min(abs(cr(a, b)), abs(cr(a, c))) < 1e-6:
            continue
        # (2a+kc)×(b+c)=0 对 k 是一次方程
        s = b + c
        k = -cr(2 * a, s) / cr(c, s)
        ks.append(k)
    check('E05 k=-6（%d 组随机向量）' % len(ks), len(ks) > 100 and max(abs(k + 6) for k in ks) < 1e-8)
    # 特殊化：b=(1,0)，c=(0,1)，a=(-2,1)
    a, b, c = np.array([-2, 1.0]), np.array([1, 0.0]), np.array([0, 1.0])
    check('E05 特例 a=(-2,1) 满足两两不平行且 a+3b∥b+c', abs((a + 3 * b)[0] * 1 - (a + 3 * b)[1] * 1) < 1e-12
          and a[0] * b[1] - a[1] * b[0] != 0 and a[0] * c[1] - a[1] * c[0] != 0)


# ---------------------------------------------------------------- E06 2025天津·T15
def e06():
    a, b, x = sp.symbols('a b x', real=True)
    f = (2 * a + b) * x**2 + b * x - a - 1
    check('E06 f(-1/2)=-(2a+b)/4-1', sp.simplify(f.subs(x, sp.Rational(-1, 2)) + (2 * a + b) / 4 + 1) == 0)
    xs = np.linspace(-2, 2, 4001)
    def feasible(av, bv):
        return np.max((2 * av + bv) * xs**2 + bv * xs - av - 1) <= 1e-12
    # s=2a+b<-4 时（b 取遍网格）均不可行；s=-4 时仅 b=-4 可行
    ok = True
    for s in np.linspace(-8, -4.01, 60):
        for bv in np.linspace(-30, 30, 601):
            if feasible((s - bv) / 2, bv):
                ok = False
    feas4 = [bv for bv in np.linspace(-30, 30, 6001) if feasible((-4 - bv) / 2, bv)]
    ok = ok and len(feas4) == 1 and abs(feas4[0] + 4) < 1e-9
    check('E06 2a+b 的最小值为 -4（a=0，b=-4）', ok and feasible(0, -4))


# ---------------------------------------------------------------- E07 原创（三角定值）
def e07():
    al, be = sp.symbols('alpha beta', real=True)
    g = sp.sin(al)**2 + sp.sin(al + be)**2 + sp.sin(al - be)**2
    red = sp.Rational(3, 2) - sp.Rational(1, 2) * (1 + 2 * sp.cos(2 * be)) * sp.cos(2 * al)
    ok_red = all(abs(float((g - red).subs({al: a_, be: b_}))) < 1e-12 for a_ in (0.3, 1.7, -2.2) for b_ in (0.4, 2.5))
    found = []
    for b_ in np.linspace(1e-3, math.pi - 1e-3, 31401):
        vals = [math.sin(a)**2 + math.sin(a + b_)**2 + math.sin(a - b_)**2 for a in (0, 0.7, math.pi / 2, 2.1)]
        if max(vals) - min(vals) < 1e-3:
            found.append(b_)
    ok = len(found) > 0 and all(min(abs(f - math.pi / 3), abs(f - 2 * math.pi / 3)) < 1e-3 for f in found)
    vals = {sp.nsimplify(sp.simplify(g.subs({be: b_, al: a_}))) for b_ in (sp.pi / 3, 2 * sp.pi / 3) for a_ in (0, sp.Rational(1, 3), 1)}
    check('E07 化简式 g=3/2-(1+2cos2β)cos2α/2', ok_red)
    check('E07 β=π/3 或 2π/3，定值 3/2', ok and all(abs(float(v) - 1.5) < 1e-12 for v in vals))


# ---------------------------------------------------------------- E08 原创（归纳通项）
def e08():
    a = Fr(1, 2); ok = True
    for n in range(1, 200):
        ok = ok and a == Fr(n, n + 1)
        a = 1 / (2 - a)
    k = sp.symbols('k', positive=True)
    step = sp.simplify(1 / (2 - k / (k + 1)) - (k + 1) / (k + 2)) == 0
    check('E08 a2=2/3，a3=3/4，a4=4/5；a_n=n/(n+1)（前 199 项与归纳步）', ok and step)
    x = sp.symbols('x')
    check('E08 解法二：1/(a_(n+1)-1)=1/(a_n-1)-1', sp.simplify(1 / (1 / (2 - x) - 1) - (1 / (x - 1) - 1)) == 0)


# ---------------------------------------------------------------- E09 原创（无解取补集）
def e09():
    # 4^x - a·2^x + a + 3 = 0 在 [0,1] 上无解 ⇔ a<7
    xs = np.linspace(0, 1, 200001); t = 2.0**xs
    def has(a):
        v = t * t - a * t + a + 3
        return bool(np.any(v == 0) or np.any(v[:-1] * v[1:] <= 0))
    ok = True
    for a in np.concatenate([np.linspace(-20, 6.99, 400), np.linspace(7.0, 40, 400)]):
        if has(a) != (a >= 7):
            ok = False; print('  E09 mismatch a =', a)
    u = sp.symbols('u', positive=True)
    h = u + 4 / u + 2
    mono = all(sp.diff(h, u).subs(u, sp.Rational(k_, 100)) < 0 for k_ in range(1, 101))
    check('E09 有解 ⇔ a≥7（h(u)=u+4/u+2 在 (0,1] 上严格减，h(1)=7），无解 ⇔ a<7', ok and mono and h.subs(u, 1) == 7)


# ---------------------------------------------------------------- E10 2026全国一卷·T8
def e10():
    U = list(itertools.product([-2, -1, 1, 2], repeat=3))
    Om = [A for A in U if A != (1, 1, 1)]
    EX = Fr(sum(sum(A) for A in Om), len(Om))
    check('E10 E(X)=-1/21（选 A）', len(U) == 64 and EX == Fr(-1, 21), str(EX))


# ---------------------------------------------------------------- E11 2024徐汇一模·T13
def e11():
    pts = [complex(a, b) for a in range(-2, 3) for b in range(-2, 3)]
    nonreal = lambda z: z.imag != 0
    suff = all(nonreal(z1 - z2) for z1 in pts for z2 in pts if nonreal(z1) or nonreal(z2))
    nec = all(nonreal(z1) or nonreal(z2) for z1 in pts for z2 in pts if nonreal(z1 - z2))
    check('E11 必要非充分（选 B）', nec and not suff)


# ---------------------------------------------------------------- E12 2025长宁二模·T15
def fold(tv, thv):
    """A(0,0,0)，B(2,0,0)，C(0,2,0)，E(0,1,0)，D=(2t,2-2t,0)（t=0 为 C，t=1 为 B）；
    C 绕 DE 旋转 θ 得 C1，二面角 C1-DE-C 为 θ。"""
    B, C, E = np.array([2, 0, 0.0]), np.array([0, 2, 0.0]), np.array([0, 1, 0.0])
    D = np.array([2 * tv, 2 - 2 * tv, 0.0])
    u = (E - D) / np.linalg.norm(E - D)
    K = D + u * np.dot(C - D, u)
    w = C - K
    n = np.cross(u, w)
    C1 = K + w * math.cos(thv) + n * math.sin(thv)
    return B, C, D, E, C1


def e13():
    AC = np.array([0, 2, 0.0])
    # A：D 为 BC 中点，θ=π/2
    B, C, D, E, C1 = fold(0.5, math.pi / 2)
    okA = abs(np.dot(C1 - D, AC)) < 1e-12
    # C：D 为 E 在 BC 上的垂足（t=1/4），任意 θ
    B, C, D, E, C1 = fold(0.25, 1.0)
    okC = abs(np.dot(C1 - B, E - D)) < 1e-12
    # D：任意 D、θ，CC1⊥DE
    okD = all(abs(np.dot(fold(tv, thv)[4] - fold(tv, thv)[1], fold(tv, thv)[3] - fold(tv, thv)[2])) < 1e-9
              for tv in np.linspace(0.01, 1, 40) for thv in np.linspace(0.05, 3.1, 40))
    # B：精确式 BC1·AC=4(2t²cosθ+6t²-4t+1)/(8t²-4t+1)，分子 >0
    t, th = sp.symbols('t theta', real=True)
    num = 2 * t**2 * sp.cos(th) + 6 * t**2 - 4 * t + 1
    # 分子 ≥ 2t²(cosθ+1)+(2t-1)²，等号须 t=1/2 且 θ=π
    okB_sym = sp.simplify(num - (2 * t**2 * (sp.cos(th) + 1) + (2 * t - 1)**2)) == 0
    vals = [np.dot(fold(tv, thv)[4] - fold(tv, thv)[0], AC)
            for tv in np.linspace(0.0005, 1, 400) for thv in np.linspace(1e-3, math.pi - 1e-3, 400)]
    okB = okB_sym and min(vals) > 0
    check('E13 A、C、D 成立，B 不成立（选 B）', okA and okB and okC and okD)


# ---------------------------------------------------------------- E13 2024青浦二模·T21（1）（2）
def e12():
    ok1 = True
    for mm in range(1, 9):
        a = [math.sin(math.pi * n / mm + math.pi / 3) for n in range(1, 200)]
        ok1 = ok1 and all(abs(a[i + 2 * mm] - a[i]) < 1e-12 for i in range(len(a) - 2 * mm))
    check('E12(1) a_(n+2m)=a_n，周期数列', ok1)
    ok2 = True
    for k in range(-3, 4):
        a = k * math.pi
        ok2 = ok2 and abs(math.sin(a)) < 1e-12
    import mpmath as mpm
    mpm.mp.dps = 3000
    random.seed(11)
    for _ in range(60):
        a1 = random.uniform(-20, 20)
        if min(abs(a1 - k * math.pi) for k in range(-8, 9)) < 1e-3:
            continue
        seq = [mpm.mpf(a1)]
        for _ in range(8):                       # 高精度下逐项严格单调
            seq.append(seq[-1] + mpm.sin(seq[-1]))
        diffs = [seq[i + 1] - seq[i] for i in range(len(seq) - 1)]
        ok2 = ok2 and (all(dd > 0 for dd in diffs) or all(dd < 0 for dd in diffs))
    check('E12(2) a1=kπ 时为常数列；否则严格单调，不是周期数列', ok2)


# ---------------------------------------------------------------- 第二种解法的关键结论
def methods():
    # E02 解法二：AB·AC=AD·AE-2DE²（两次极化恒等式），DE²=1+t²-t
    t = sp.symbols('t', positive=True)
    DE2 = 1 + t**2 - t
    expr = t / 2 - 2 * DE2
    ok = sp.simplify(expr - (-2 * t**2 + sp.Rational(5, 2) * t - 2)) == 0
    for tv in (0.3, 0.625, 1.0, 2.7):
        D = np.array([1.0, 0]); E = tv * np.array([0.5, math.sqrt(3) / 2])
        Bp, Cp = 2 * D - E, 2 * E - D
        ok = ok and abs(np.dot(Bp, Cp) - (np.dot(D, E) - 2 * np.dot(E - D, E - D))) < 1e-12
    check('E02 解法二：AB·AC=AD·AE-2DE²=-2t²+5t/2-2', ok)
    # E04 解法二：Q=(-(x1+3)/2,-y1/2) 与 P 都在椭圆上，作差得 x1=1/2
    x1, y1 = sp.symbols('x1 y1', real=True)
    sol = sp.solve([x1**2 / 4 + y1**2 / 3 - 1, (x1 + 3)**2 / 16 + y1**2 / 12 - 1], [x1, y1], dict=True)
    ok = all(s_[x1] == sp.Rational(1, 2) for s_ in sol) and any(sp.simplify(s_[y1] - 3 * sp.sqrt(5) / 4) == 0 for s_ in sol)
    check('E04 解法二：作差得 x_P=1/2，y_P=3√5/4，k=√5/2', ok and sp.simplify(3 * sp.sqrt(5) / 4 / sp.Rational(3, 2) - sp.sqrt(5) / 2) == 0)
    # E06 充分性：-(2x+1)²≤0；顶点在 -1/2 当且仅当 b=-4
    bb, x = sp.symbols('b x', real=True)
    g = -4 * x**2 + bb * x + 1 + bb / 2
    check('E06 2a+b=-4 时 f(-1/2)=0，顶点 x=b/8=-1/2 ⇔ b=-4', sp.simplify(g.subs(x, -sp.Rational(1, 2))) == 0
          and sp.solve(sp.Eq(bb / 8, -sp.Rational(1, 2)), bb) == [-4])
    # E10 解法二：Ω 中 x1 的和为 -1，X 的总和为 -3
    U = list(itertools.product([-2, -1, 1, 2], repeat=3))
    Om = [A for A in U if A != (1, 1, 1)]
    check('E10 解法二：各坐标在 Ω 上的和均为 -1', all(sum(A[i] for A in Om) == -1 for i in range(3)))


if __name__ == '__main__':
    for fn in (e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, methods):
        fn()
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print('\n%d checks, %d failed' % (len(RESULTS), nfail))
    sys.exit(1 if nfail else 0)
