#!/usr/bin/env python3
"""第十课 MMS1 例题的独立验算.

每道题按题设条件重新构造坐标（不使用讲义中的结论），再检验讲义中的每一条
平行、垂直、长度、比例与存在性结论．含参问题先由条件解出参数，再与讲义答案
比较，并对参数取值逐点扫描以检验唯一性、端点与解的个数．例题编号与讲义一致．

    python3 Lessons/Lesson10/checks/verify_mms1.py
"""
import itertools
import random

import sympy as sp

R = sp.Rational
sqrt = sp.sqrt
V = lambda *a: sp.Matrix([sp.nsimplify(x) for x in a])
results = []


def check(name, cond):
    ok = bool(cond)
    results.append((name, ok))
    print(('PASS ' if ok else 'FAIL ') + name)


def z(expr):
    return sp.simplify(expr) == 0


def cross(a, b):
    return a.cross(b)


def normal(p, q, r):
    return cross(q - p, r - p)


def in_plane(x, p, q, r):
    return z((x - p).dot(normal(p, q, r)))


def parallel(u, v):
    return all(z(c) for c in cross(u, v))


def line_par_plane(p, d, a, b, c):
    """直线 p+t d 与平面 abc 平行（无公共点）."""
    n = normal(a, b, c)
    return z(d.dot(n)) and not z((p - a).dot(n))


def line_perp_plane(d, a, b, c):
    return parallel(d, normal(a, b, c))


def planes_perp(a1, b1, c1, a2, b2, c2):
    return z(normal(a1, b1, c1).dot(normal(a2, b2, c2)))


def dist_point_plane(x, a, b, c):
    n = normal(a, b, c)
    return sp.simplify(sp.Abs((x - a).dot(n)) / sp.sqrt(n.dot(n)))


# ---------------------------------------------------------------- 正方体（棱长 1）
A, B, C, D = V(1, 0, 0), V(1, 1, 0), V(0, 1, 0), V(0, 0, 0)
A1, B1, C1, D1 = V(1, 0, 1), V(1, 1, 1), V(0, 1, 1), V(0, 0, 1)

# ---------------------------------------------------------------- 例1  2024崇明一模 T15
d1, d2 = A1 - A, C1 - B1
check('例1 AA1 与 B1C1 异面', not z(cross(d1, d2).norm()) and not z((B1 - A).dot(cross(d1, d2))))
random.seed(1)
for _ in range(20):
    M = V(*[R(random.randint(1, 99), 100) for _ in range(3)])
    n = cross(d1, d2)                      # 过 M 且与两直线都平行的平面的法向量（唯一）
    ok1 = not z((A - M).dot(n)) and not z((B1 - M).dot(n))
    # 过 M 与 AA1 相交的直线都在平面 (M, AA1) 内；B1C1 与该平面至多一个公共点
    nM = cross(d1, A - M)
    t = sp.symbols('t')
    sol = sp.solve((B1 + t * d2 - M).dot(nM), t)
    check(f'例1 内点 M={tuple(M)}：所作平面不含两直线，且 B1C1 与平面(M,AA1)至多一个公共点', ok1 and len(sol) <= 1)

# ---------------------------------------------------------------- 例2  2024海淀一模 T17
# (1) 一般梯形：AD∥BC，AD=k·BC（同向）．AM∥平面 CDP 当且仅当 k=1/2．
k = sp.symbols('k', positive=True)
for trial in range(5):
    random.seed(10 + trial)
    Aq = V(0, 0, 0)
    Bq = V(random.randint(1, 5), random.randint(-3, 3), 0)
    BCv = V(random.randint(-2, 2), random.randint(3, 6), 0)
    Cq = Bq + BCv
    Dq = Aq + k * BCv
    Pq = V(random.randint(-2, 2), random.randint(-2, 2), random.randint(2, 5))
    Mq = (Bq + Pq) / 2
    eq = sp.simplify((Mq - Aq).dot(normal(Cq, Dq, Pq)))
    check(f'例2(1) 随机梯形 {trial}：AM∥平面 CDP 当且仅当 BC=2AD', sp.solve(eq, k) == [R(1, 2)])
# (2)(3) 等腰梯形 AD=AB=CD=1，BC=2
Ah = V(0, 0, 0); Bh = V(1, 0, 0)
Ch = V(0, sqrt(3), 0)                       # AB⊥AC，AC=√3（由余弦定理）
Dh = Ah + (Ch - Bh) / 2
check('例2 等腰梯形数据：AD=1，CD=1，BC=2，AD∥BC，AC=√3',
      z((Dh - Ah).norm() - 1) and z((Ch - Dh).norm() - 1) and z((Ch - Bh).norm() - 2)
      and parallel(Dh - Ah, Ch - Bh) and z((Ch - Ah).norm() - sqrt(3)))
th = sp.symbols('theta', real=True)
Ph = Ah + sp.cos(th) * V(0, 1, 0) + sp.sin(th) * V(0, 0, 1)   # PA=1 且 PA⊥AB 的全部位置
check('例2(3) PA⊥AB、PA=1 时 AB⊥PC 恒成立', z((Bh - Ah).dot(Ch - Ph)))
eqBD = sp.simplify((Bh - Ph).norm() ** 2 - (Dh - Ph).norm() ** 2)
sols = [sv for sv in sp.solve(eqBD, th) if 0 < sv < sp.pi]
check('例2(2) BP=DP 时 θ=π/2，即 PA⊥平面 ABCD', sols == [sp.pi / 2])
Pc = Ph.subs(th, sp.pi / 3)
check('例2(3) 反例 ∠PAC=60°：PA=1，PA⊥AB，AB⊥PC，但 PA 与 AC 不垂直，且 AM∥平面 CDP',
      z((Pc - Ah).norm() - 1) and z((Pc - Ah).dot(Bh - Ah)) and z((Bh - Ah).dot(Ch - Pc))
      and not z((Pc - Ah).dot(Ch - Ah)) and line_par_plane(Ah, (Bh + Pc) / 2 - Ah, Ch, Dh, Pc))
# 例2（1）解法二：以 AB、AD、AP 为基底，AM=x·DC+y·DP 当且仅当 t=2（BC=t·AD）
tt2, xx, yy = sp.symbols('tt2 xx yy')
AB_, AD_, AP_ = V(1, 0, 0), V(R(1, 3), 1, 0), V(R(1, 5), R(2, 7), 1)    # 不共面的基底
AM_ = (AB_ + AP_) / 2
DC_ = AB_ + (tt2 - 1) * AD_
DP_ = AP_ - AD_
sol2 = sp.solve(list(AM_ - xx * DC_ - yy * DP_), [xx, yy, tt2], dict=True)
check('例2(1) 解法二：基底表示的系数方程解为 x=y=1/2，t=2', sol2 == [{xx: R(1, 2), yy: R(1, 2), tt2: 2}])

# ---------------------------------------------------------------- 例3  改编自 2022新高考Ⅱ卷 T20
for trial in range(5):
    random.seed(200 + trial)
    Ao = V(0, 0, 0)
    Bo = V(2 * random.randint(1, 4), 0, 0)      # AB 在 x 轴上
    Co = V(0, random.randint(2, 6), 0)          # AB⊥AC
    Oo = V(Bo[0] / 2, R(random.randint(1, 9), 3), 0)   # OA=OB：O 在 AB 的垂直平分线上
    Po = Oo + V(0, 0, random.randint(2, 6))     # PO⊥平面 ABC
    check(f'例3 随机位置 {trial}：PA=PB', z((Po - Ao).norm() - (Po - Bo).norm()))
    lam = sp.symbols('lam')
    Eo = Po + lam * (Bo - Po)
    eq = sp.simplify((Eo - Oo).dot(normal(Po, Ao, Co)))
    sol = sp.solve(eq, lam)
    check(f'例3 随机位置 {trial}：OE∥平面 PAC 当且仅当 E 为 PB 中点',
          sol == [R(1, 2)] and line_par_plane(Oo, Eo.subs(lam, R(1, 2)) - Oo, Po, Ao, Co))
    s1, s2 = sp.symbols('s1 s2')
    so = sp.solve(list(Bo + s1 * (Oo - Bo) - s2 * Co)[:2], [s1, s2])
    Do = s2 * Co
    check(f'例3 随机位置 {trial}：BO 交 AC 于 D，O 为 BD 中点', so[s2] != 0 and Oo == ((Bo + Do) / 2).subs(s2, so[s2]))
# 例3 解法二：A 为原点，B(2c,0,0)，C(0,b,0)，O(c,s,0)，P(c,s,h)，n=(h,0,-c)，n·OE=ch(2λ-1)
bb, cc, hh3, ss3, lm3 = sp.symbols('bb cc hh3 ss3 lm3', positive=True)
A3, B3, C3 = V(0, 0, 0), sp.Matrix([2 * cc, 0, 0]), sp.Matrix([0, bb, 0])
O3, P3 = sp.Matrix([cc, ss3, 0]), sp.Matrix([cc, ss3, hh3])
E3 = P3 + lm3 * (B3 - P3)
n3_ = sp.Matrix([hh3, 0, -cc])
check('例3 解法二：n=(h,0,-c) 为平面 PAC 的法向量，n·OE=ch(2λ-1)，n·AO=ch≠0',
      z(n3_.dot(C3 - A3)) and z(n3_.dot(P3 - A3)) and z(n3_.dot(E3 - O3) - cc * hh3 * (2 * lm3 - 1))
      and z(n3_.dot(O3 - A3) - cc * hh3) and z((P3 - A3).norm() - (P3 - B3).norm()))

# ---------------------------------------------------------------- 例4  改编自 2023全国甲卷理 T18
# A1C⊥底面，∠ACB=90°，AA1=4：AC=a（0<a<4），A1C=√(16−a²)，BC=b 任取．
a3, b3 = sp.symbols('a3 b3', positive=True)
h3 = sp.sqrt(16 - a3 ** 2)
Cp = V(0, 0, 0)
Ap = sp.Matrix([a3, 0, 0])
Bp = sp.Matrix([0, b3, 0])
A1p = sp.Matrix([0, 0, h3])
C1p = Cp + (A1p - Ap)
check('例4 AA1=4，A1C⊥AC，A1C⊥BC', z((A1p - Ap).dot(A1p - Ap) - 16) and z((A1p - Cp).dot(Ap - Cp)) and z((A1p - Cp).dot(Bp - Cp)))
check('例4(1) 平面 ACC1A1⊥平面 BCC1B1', planes_perp(Ap, Cp, C1p, Bp, Cp, C1p))
n3 = normal(Bp, Cp, C1p)
dd = sp.simplify(((A1p - Cp).dot(n3)) ** 2 / n3.dot(n3))          # d²
check('例4(2) d=A1C·AC/4（与 BC 无关）', z(dd - (a3 * h3 / 4) ** 2))
s3 = sp.symbols('s3')
H3 = Cp + s3 * (C1p - Cp)
sH = sp.solve(sp.expand((A1p - H3).dot(C1p - Cp)), s3)[0]
H3 = H3.subs(s3, sH)
check('例4(2) A1 在 CC1 上的垂足 H 满足 A1H⊥平面 BCC1B1，且 A1H=d',
      line_perp_plane(A1p - H3, Bp, Cp, C1p) and z((A1p - H3).dot(A1p - H3) - dd))
check('例4(2) 4−d²=(16−2a²)²/64≥0，故 d≤2，且 d=2 当且仅当 a=2√2（A1C=AC）',
      z(4 - dd - (16 - 2 * a3 ** 2) ** 2 / 64) and sp.solve(4 - dd, a3) == [2 * sqrt(2)])
ok = all(float(dd.subs(a3, R(k, 10))) <= 4 + 1e-12 for k in range(1, 40))
check('例4(2) 扫描 a=0.1,…,3.9：d≤2', ok)
# 例4 解法二：C 为原点，A(a,0,0)，B(0,b,0)，A1(0,0,h)，n=(h,0,a)，d=ah/4
hA = sp.sqrt(16 - a3 ** 2)
n4_ = sp.Matrix([hA, 0, a3])
check('例4(2) 解法二：n=(h,0,a) 为平面 BCC1B1 的法向量，且 |CA1·n|/|n| 的平方等于 d²',
      z(n4_.dot(Bp - Cp)) and z(n4_.dot(C1p - Cp)) and z(((A1p - Cp).dot(n4_)) ** 2 / n4_.dot(n4_) - dd))

# ---------------------------------------------------------------- 例5 2024房山一模 T15：P∈AC1（不含端点）
lam = sp.symbols('lam')
P = A + lam * (C1 - A)
cond = sp.simplify(normal(A1, D, P).dot(normal(A, A1, C1)))
sol = sp.solve(cond, lam)
check('例5 平面 A1DP⊥平面 AA1C1 当且仅当 AP:AC1=1/3（AP:PC1=1:2）', sol == [R(1, 3)])
O = (A + C) / 2
check('例5 O=AC∩BD 在 A1P 上，且 DO⊥平面 AA1C1C',
      parallel(P.subs(lam, R(1, 3)) - A1, O - A1) and line_perp_plane(O - D, A, A1, C1))
# 例5 解法二：D 为原点，P(1-λ,λ,λ)，n1=(1,1,0)，n2=(λ,2λ-1,-λ)，n1·n2=3λ-1
n1_ = V(1, 1, 0)
n2_ = sp.Matrix([lam, 2 * lam - 1, -lam])
check('例5 解法二：n1 为平面 AA1C1C 的法向量，n2 为平面 A1DP 的法向量，n1·n2=3λ-1',
      parallel(n1_, normal(A, A1, C1)) and z(n2_.dot(A1 - D)) and z(n2_.dot(P - D)) and z(n1_.dot(n2_) - (3 * lam - 1)))

# ---------------------------------------------------------------- 例6  2022杨浦一模 T15：M∈AA1，N∈CC1
m, n_ = sp.symbols('m n', real=True)
M = A + m * (A1 - A)
N = C + n_ * (C1 - C)
cond1 = sp.expand((N - M).dot(B - C1))
sols = [(mv, nv) for mv in [R(k, 20) for k in range(21)] for nv in [R(k, 20) for k in range(21)]
        if cond1.subs({m: mv, n_: nv}) == 0]
check('例6 MN⊥C1B（M、N 在棱上）当且仅当 M=A1、N=C', sols == [(1, 0)] and sp.solve(cond1, m) == [n_ + 1])
nplane = normal(C1, B, D)
sols2 = [(mv, nv) for mv in [R(k, 20) for k in range(21)] for nv in [R(k, 20) for k in range(21)]
         if parallel((N - M).subs({m: mv, n_: nv}), nplane)]
check('例6 MN⊥平面 C1BD 当且仅当 M=A1、N=C，故为充要条件', sols2 == [(1, 0)])
Mp = B + m * (B1 - B)   # M 在侧面 BCC1B1 内的射影
check('例6 MM′⊥平面 BCC1B1，且 MN⊥BC1 与 M′N⊥BC1 等价（三垂线定理）',
      line_perp_plane(Mp - M, B, C, C1) and z(sp.expand((N - M).dot(C1 - B) - (N - Mp).dot(C1 - B))))
check('例6 A1C⊥BD 且 A1C⊥BC1', z((C - A1).dot(D - B)) and z((C - A1).dot(C1 - B)))
# 例6 解法二：MN·C1B=m-n-1，(-1,1,-1) 为平面 C1BD 的法向量
check('例6 解法二：MN·C1B=m-n-1，n=(-1,1,-1) 为平面 C1BD 的法向量',
      z(cond1 - (m - n_ - 1)) and parallel(V(-1, 1, -1), normal(C1, B, D)))

# ---------------------------------------------------------------- 例7 原创：PQ⊥QD，Q∈BC
a_, x_, hP = sp.symbols('a x hP', positive=True)
Ar, Br = V(0, 0, 0), sp.Matrix([a_, 0, 0])
Cr, Dr = sp.Matrix([a_, 2, 0]), V(0, 2, 0)
Pr = sp.Matrix([0, 0, hP])
Qr = Br + x_ / 2 * (Cr - Br)                  # BQ=x
check('例7 PQ·QD 与 AQ·QD 相等（三垂线定理及其逆定理），且等于 −(x²−2x+a²)',
      z((Qr - Pr).dot(Dr - Qr) - (Qr - Ar).dot(Dr - Qr))
      and z((Qr - Ar).dot(Dr - Qr) + (x_ ** 2 - 2 * x_ + a_ ** 2)))
def count_Q(av):
    xs = sp.solve(x_ ** 2 - 2 * x_ + av ** 2, x_)
    return len([xv for xv in xs if xv.is_real and 0 <= xv <= 2])
check('例7 a=1/2 时有两个点，a=1 时一个点（BC 中点），a=6/5 时没有',
      count_Q(R(1, 2)) == 2 and count_Q(1) == 1 and sp.solve(x_ ** 2 - 2 * x_ + 1, x_) == [1] and count_Q(R(6, 5)) == 0)
ok = all(count_Q(R(k, 20)) == (2 if k < 20 else 1 if k == 20 else 0) for k in range(1, 41))
check('例7 扫描 a=k/20（k=1,…,40）：0<a<1 两个点，a=1 一个点，a>1 没有', ok)

# ---------------------------------------------------------------- 例8  改编自 2021全国甲卷理 T19
ang = sp.symbols('ang', real=True)
Bp = V(0, 0, 0)
Ap = V(sp.cos(ang), sp.sin(ang), 0)          # AB=1，∠ABC 未知
Cp = V(0, 2, 0)                               # BC=2
h = V(0, 0, 2)                                # 正方形 BCC1B1：BB1=BC=2
A1p, B1p, C1p = Ap + h, Bp + h, Cp + h
Fp = (Cp + C1p) / 2
eq = sp.simplify((Fp - Bp).dot(B1p - A1p))
check('例8(1) BF⊥A1B1 当且仅当 AB⊥BC', z(eq.subs(ang, 0)) and sp.solve(eq, ang) == [0, sp.pi])
Ap0 = Ap.subs(ang, 0); A1p0 = A1p.subs(ang, 0)
Ep = (Ap0 + Cp) / 2
tt = sp.symbols('tt')
Dp = A1p0 + tt * (B1p - A1p0)
check('例8(2) 对 A1B1 上任意 D，BF·DE=0', z((Fp - Bp).dot(Ep - Dp)))
G = (Bp + Cp) / 2
check('例8 解法二：EG∥A1B1，B1G⊥BF，BF⊥平面 A1B1GE',
      parallel(G - Ep, B1p - A1p0) and z((G - B1p).dot(Fp - Bp)) and z((Fp - Bp).dot(B1p - A1p0)))

# ---------------------------------------------------------------- 例9  原创：四面体对棱
a1, a2, a3, b1, b2, b3, c1, c2, c3 = sp.symbols('a1 a2 a3 b1 b2 b3 c1 c2 c3', real=True)
At, Bt, Ct, Dt = V(0, 0, 0), sp.Matrix([a1, a2, a3]), sp.Matrix([b1, b2, b3]), sp.Matrix([c1, c2, c3])
sq = lambda P, Q: (Q - P).dot(Q - P)
check('例9(1) 恒等式 AB²+CD²−AC²−BD²=2·AD·CB（一般四面体）',
      z(sq(At, Bt) + sq(Ct, Dt) - sq(At, Ct) - sq(Bt, Dt) - 2 * (Dt - At).dot(Bt - Ct)))
# (2) 构造满足 AB⊥CD、AC⊥BD 的四面体：A 在底面 BCD 的射影为垂心
ok = True
for trial in range(6):
    random.seed(500 + trial)
    Bq = V(random.randint(-4, 4), random.randint(-4, 4), 0)
    Cq = V(random.randint(-4, 4), random.randint(-4, 4), 0)
    Dq = V(random.randint(-4, 4), random.randint(-4, 4), 0)
    if z(normal(Bq, Cq, Dq).norm()):
        continue
    hx, hy = sp.symbols('hx hy')
    Hq = sp.Matrix([hx, hy, 0])
    sh = sp.solve([(Hq - Bq).dot(Dq - Cq), (Hq - Cq).dot(Dq - Bq)], [hx, hy], dict=True)[0]
    Aq = Hq.subs(sh) + V(0, 0, random.randint(1, 5))
    ok &= z((Bq - Aq).dot(Dq - Cq)) and z((Cq - Aq).dot(Dq - Bq))          # AB⊥CD，AC⊥BD
    ok &= z((Dq - Aq).dot(Cq - Bq))                                          # AD⊥BC
    ok &= z(sq(Aq, Bq) + sq(Cq, Dq) - sq(Aq, Cq) - sq(Bq, Dq)) and z(sq(Aq, Cq) + sq(Bq, Dq) - sq(Aq, Dq) - sq(Bq, Cq))
check('例9(2) 随机四面体：AB⊥CD、AC⊥BD 推出 AD⊥BC，三组对棱平方和相等', ok)
Aq2 = V(1, 2, 3)
check('例9(1) 反例检查：一般位置四面体 AD 与 BC 不垂直时两组平方和不等',
      not z(sq(Aq2, B) + sq(C, D) - sq(Aq2, C) - sq(B, D)) and not z((D - Aq2).dot(C - B)))

# ---------------------------------------------------------------- 例10  改编自 2012浙江理 T10（翻折）
Af, Bf, Cf, Df = V(0, 0, 0), V(2, 0, 0), V(2, 1, 0), V(0, 1, 0)        # AB=2，BC=1
s4 = sp.symbols('s4')
Ef = Bf + s4 * (Df - Bf); Ef = Ef.subs(s4, sp.solve((Af - Ef).dot(Df - Bf), s4)[0])
Ff = Bf + s4 * (Df - Bf); Ff = Ff.subs(s4, sp.solve((Cf - Ff).dot(Df - Bf), s4)[0])
check('例10(1) BE=4/√5，BF=1/√5，E≠F', z((Ef - Bf).norm() - 4 / sqrt(5)) and z((Ff - Bf).norm() - 1 / sqrt(5)) and Ef != Ff)
phi = sp.symbols('phi', real=True)
rr = (Af - Ef).norm()
w = (Af - Ef) / rr
Pf = Ef + rr * (sp.cos(phi) * w + sp.sin(phi) * V(0, 0, 1))          # 全部翻折位置
check('例10 翻折不变量：PB=2，PD=1，PB⊥PD，P 在 BD 上的垂足为 E',
      z((Pf - Bf).norm() ** 2 - 4) and z((Pf - Df).norm() ** 2 - 1) and z((Pf - Bf).dot(Pf - Df))
      and z((Pf - Ef).dot(Df - Bf)))
check('例10(1) PC·BD 恒为 −3，PC 与 BD 不垂直', z((Cf - Pf).dot(Df - Bf) + 3))
sol4 = [x for x in sp.solve(sp.simplify((Df - Pf).dot(Cf - Bf)), phi)]
ok = len(sol4) > 0
for x in sol4:
    Pv = Pf.subs(phi, x)
    ok &= z((Pv - Cf).norm() ** 2 - 3) and not z(Pv[2])
check('例10(2) PD⊥BC 的位置存在（P 不在底面内），且此时 PC=√3', ok)
# 构造：在过 CD 且垂直于底面的平面 y=1 内取 P0，P0D=1，P0C=√3
x0, z0 = sp.symbols('x0 z0', real=True)
P0 = V(x0, 1, z0)
s0 = sp.solve([(P0 - Df).dot(P0 - Df) - 1, (P0 - Cf).dot(P0 - Cf) - 3], [x0, z0], dict=True)
ok = len(s0) == 2
for sd in s0:
    Pv = P0.subs(sd)
    ok &= z((Pv - Bf).norm() - 2) and z((Pv - Df).dot(Cf - Bf)) and not z(Pv[2])
check('例10(2) 构造的 P0：P0B=2，P0D=1，P0D⊥BC', ok)
check('例10(2) PB·CD=−(4cosφ+16)/5≠0，PB⊥CD 不能成立',
      z((Bf - Pf).dot(Df - Cf) + (4 * sp.cos(phi) + 16) / 5))

# ---------------------------------------------------------------- 例11  2024金山一模 T15
s, u = sp.symbols('s u')
E = B + s * (D1 - B)
F = B + u * (D - B)
check('例11 A：E∈BD1，F∈BD 时 EF⊥AC', z((F - E).dot(C - A)))
check('例11 B：平面 BEF（E、F 异于 B）即平面 BB1D1D，且与平面 A1BC1 垂直',
      parallel(normal(B, E, F).subs({s: R(1, 3), u: R(1, 2)}), normal(B, B1, D1))
      and planes_perp(B, B1, D1, A1, B, C1))
E = A + s * (C - A)
F = C + u * (D1 - C)
nA1BC1 = normal(A1, B, C1)
ok = True
for sv, uv in itertools.product([R(k, 4) for k in range(5)], repeat=2):
    Ev, Fv = E.subs(s, sv), F.subs(u, uv)
    if Ev == Fv:
        continue
    ok &= z((Fv - Ev).dot(nA1BC1)) and not in_plane(Ev, A1, B, C1)
check('例11 C：E∈AC，F∈CD1（不重合）时 EF∥平面 A1BC1', ok)
check('例11 D：反例 E=A，F=C 时 EF 与 AD1 不平行', not parallel(C - A, D1 - A))

# ---------------------------------------------------------------- 例12 改编自 2023全国乙卷理 T19
Bt = V(0, 0, 0); At = V(0, sqrt(2), 0); Ct = V(2, 0, 0)
check('例12 AB⊥BC，AB=√2，BC=2', z((At - Bt).dot(Ct - Bt)) and (At - Bt).norm() == sqrt(2))
Ot = (Bt + Ct) / 2
yv, zv = sp.symbols('yv zv', real=True)
Pt = V(1, yv, zv)                              # PB=PC：P 在 BC 的中垂面 x=1 上
Dt = (Bt + Pt) / 2
eqs = [(Pt - Bt).norm() ** 2 - 3, (Dt - At).norm() ** 2 - 5 * (Dt - Ot).norm() ** 2]
sols = sp.solve(eqs, [yv, zv], dict=True)
sols = [sd for sd in sols if sd[zv].is_positive]
check('例12 满足 PB=PC=√3、AD=√5·DO 的点 P 存在', len(sols) == 1)
Pt = Pt.subs(sols[0])
Dt, Et = (Bt + Pt) / 2, (At + Pt) / 2
check('例12 PC=√3，DO=√3/2，AO=√3，AD²=AO²+DO²', z((Pt - Ct).norm() - sqrt(3)) and z((Dt - Ot).norm() - sqrt(3) / 2)
      and z((At - Ot).norm() - sqrt(3)) and z((Dt - At).norm() ** 2 - (At - Ot).norm() ** 2 - (Dt - Ot).norm() ** 2))
lt = sp.symbols('lt')
Ft = At + lt * (Ct - At)
sl = sp.solve((Ft - Bt).dot(Ot - At), lt)
check('例12 BF⊥AO 时 F 为 AC 中点', sl == [R(1, 2)])
Ft = Ft.subs(lt, R(1, 2))
check('例12 EF∥平面 ADO', line_par_plane(Et, Ft - Et, At, Dt, Ot))
check('例12 AO⊥平面 BEF，平面 ADO⊥平面 BEF',
      line_perp_plane(Ot - At, Bt, Et, Ft) and planes_perp(At, Dt, Ot, Bt, Et, Ft))
# 例12（1）解法二：tan∠BAO=tan∠BCA=1/√2，FA=FB=FC
At2, Bt2, Ct2 = V(0, sqrt(2)), V(0, 0), V(2, 0)
Ot2, Ft2 = (Bt2 + Ct2) / 2, (At2 + Ct2) / 2
check('例12(1) 解法二：tan∠BAO=BO/AB=tan∠BCA=AB/BC=1/√2，F 为中点时 FA=FB=FC，且 BF⊥AO',
      z((Ot2 - Bt2).norm() / (At2 - Bt2).norm() - 1 / sqrt(2)) and z((At2 - Bt2).norm() / (Ct2 - Bt2).norm() - 1 / sqrt(2))
      and z((Ft2 - At2).norm() - (Ft2 - Bt2).norm()) and z((Ft2 - Bt2).norm() - (Ft2 - Ct2).norm())
      and z((Ft2 - Bt2).dot(Ot2 - At2)))

print()
print(f'{sum(ok for _, ok in results)}/{len(results)} checks passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
