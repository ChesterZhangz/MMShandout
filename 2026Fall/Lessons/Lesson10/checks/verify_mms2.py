#!/usr/bin/env python3
"""第十课 MMS2 例题的独立验算.

每道题按题设条件重新构造坐标，再检验讲义中的每一条平行、垂直、长度、比例
与存在性结论；判断题对每个选项分别构造实例或反例．

    python3 Lessons/Lesson10/checks/verify_mms2.py
"""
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


def normal(p, q, r):
    return (q - p).cross(r - p)


def in_plane(x, p, q, r):
    return z((x - p).dot(normal(p, q, r)))


def parallel(u, v):
    return all(z(c) for c in u.cross(v))


def line_par_plane(p, d, a, b, c):
    n = normal(a, b, c)
    return z(d.dot(n)) and not z((p - a).dot(n))


def line_perp_plane(d, a, b, c):
    return parallel(d, normal(a, b, c))


def planes_perp(a1, b1, c1, a2, b2, c2):
    return z(normal(a1, b1, c1).dot(normal(a2, b2, c2)))


def planes_par(a1, b1, c1, a2, b2, c2):
    return parallel(normal(a1, b1, c1), normal(a2, b2, c2)) and not in_plane(a1, a2, b2, c2)


# 正方体（棱长 1）
A, B, C, D = V(1, 0, 0), V(1, 1, 0), V(0, 1, 0), V(0, 0, 0)
A1, B1, C1, D1 = V(1, 0, 1), V(1, 1, 1), V(0, 1, 1), V(0, 0, 1)

# ---------------------------------------------------------------- 例1  2025松江一模 T18
As, Ds, Cs = V(0, 0, 0), V(2, 0, 0), V(1, sqrt(3), 0)       # 等边三角形 ACD，AD=2
Bs = V(0, 0, 1)                                               # AB⊥平面 ACD，AB=1
Es = Ds + V(0, 0, 2)                                          # DE∥AB，DE=2，与 B 同侧
Fs = (Cs + Ds) / 2
Hs = (Cs + Es) / 2
check('例1 FH=AB 且同向，ABHF 为平行四边形，AF∥平面 BCE',
      Hs - Fs == Bs - As and line_par_plane(As, Fs - As, Bs, Cs, Es))
Es2 = Ds - V(0, 0, 2)
check('例1 若 B、E 在平面 ACD 异侧，则 AF 与平面 BCE 不平行（同侧条件不可删）',
      not z((Fs - As).dot(normal(Bs, Cs, Es2))))
# 例1 解法二：F 为原点，FA、FD、Fz 为坐标轴，AB=1；n=(0,1,-1)，n·FA=0，n·CA=1
F1, A1s, C1s, D1s = V(0, 0, 0), V(sqrt(3), 0, 0), V(0, -1, 0), V(0, 1, 0)
B1s, E1s = A1s + V(0, 0, 1), D1s + V(0, 0, 2)
n1s = V(0, 1, -1)
check('例1 解法二：坐标满足 △ACD 等边、AD=DE=2AB，n=(0,1,-1) 为平面 BCE 的法向量，n·FA=0，n·CA=1',
      z((A1s - C1s).norm() - 2) and z((A1s - D1s).norm() - 2) and z((C1s - D1s).norm() - 2)
      and z(n1s.dot(B1s - C1s)) and z(n1s.dot(E1s - C1s)) and z(n1s.dot(A1s - F1)) and z(n1s.dot(A1s - C1s) - 1))

# ---------------------------------------------------------------- 例2  改编自 2025北京 T17
ok = True
for trial in range(6):
    random.seed(600 + trial)
    Ab = V(0, 0, 0)
    cy = random.randint(2, 6)
    Cb = V(0, cy, 0)
    Bb = V(random.randint(1, 5), 0, 0)                         # AB⊥AC
    Db = V(-random.randint(1, 5), R(cy, 2), 0)                 # DA=DC，D 与 B 在 AC 两侧
    Pb = V(random.randint(-2, 2), random.randint(0, cy), random.randint(1, 5))
    Eb = (Bb + Cb) / 2
    Fb, Gb = (Pb + Db) / 2, (Pb + Eb) / 2
    ok &= z((Db - Ab).norm() - (Db - Cb).norm()) and z((Eb - Ab).norm() - (Eb - Cb).norm())
    ok &= z((Eb - Db).dot(Cb - Ab)) and parallel(Eb - Db, Bb - Ab) and parallel(Gb - Fb, Bb - Ab)
    ok &= line_par_plane(Fb, Gb - Fb, Pb, Ab, Bb)
check('例2 随机四棱锥：EA=EC，DE⊥AC，DE∥AB，FG∥AB，FG∥平面 PAB', ok)

# ---------------------------------------------------------------- 例3  2024房山一模 T16（Ⅰ）
ok = True
for trial in range(5):
    random.seed(300 + trial)
    Af, Bf, Cf, Df = V(0, 0, 0), V(0, 4, 0), V(-2, 4, 0), V(-2, 0, 0)    # 矩形 ABCD
    Ef = V(R(random.randint(-30, 10), 10), R(random.randint(0, 20), 10), random.randint(1, 4))
    # F 在平面 ABE 与平面 CDE 的交线上（五面体的两个侧面）
    dline = normal(Af, Bf, Ef).cross(normal(Cf, Df, Ef))
    ok &= parallel(dline, Bf - Af)
check('例3 平面 ABE 与平面 CDE 的交线（含 EF）总平行于 AB', ok)

# ---------------------------------------------------------------- 例4  2023长宁二模 T18
Bl, Al, Cl = V(0, 0, 0), V(1, 0, 0), V(0, 2, 0)       # AB⊥BC，AB=1，BC=2
Dl = Al + V(0, 1, 0)                                    # AD∥BC，AD=AB=1
for trial in range(3):
    random.seed(400 + trial)
    Pl = V(random.randint(-2, 3), random.randint(-1, 3), random.randint(1, 4))
    El, Fl = (Bl + Cl) / 2, (Bl + Pl) / 2
    check(f'例4 随机顶点 {trial}：AE∥DC，EF∥PC，平面 AEF∥平面 DCP',
          parallel(El - Al, Cl - Dl) and parallel(Fl - El, Cl - Pl) and planes_par(Al, El, Fl, Dl, Cl, Pl))

# ---------------------------------------------------------------- 例5  2025金山一模 T18
Aj, Bj, Dj, Pj = V(0, 0, 0), V(2, 0, 0), V(0, 1, 0), V(0, 0, 1)
Cj = Dj + V(1, 0, 0)                                    # DC=1，DC∥AB
Qj, Kj = (Pj + Bj) / 2, (Aj + Bj) / 2
check('例5 CK∥AD，KQ∥AP，平面 CKQ∥平面 PAD，CQ∥平面 PAD',
      parallel(Kj - Cj, Dj - Aj) and parallel(Qj - Kj, Pj - Aj) and planes_par(Cj, Kj, Qj, Pj, Aj, Dj)
      and line_par_plane(Cj, Qj - Cj, Pj, Aj, Dj))
# 例5 解法二：n=AB=(2,0,0) 为平面 PAD 的法向量，n·CQ=0，n·AC=2
check('例5 解法二：AB⊥平面 PAD，AB·CQ=0，AB·AC=2≠0',
      line_perp_plane(Bj - Aj, Pj, Aj, Dj) and z((Bj - Aj).dot(Qj - Cj)) and z((Bj - Aj).dot(Cj - Aj) - 2))

# ---------------------------------------------------------------- 例6  2025嘉定二模 T17
Ad, Bd, Cd, Pd = V(0, 0, 0), V(sqrt(3), 0, 0), V(sqrt(3), 1, 0), V(0, 0, 2)
check('例6 AB=√3，BC=1，AC=2，PA=2', (Bd - Ad).norm() == sqrt(3) and (Cd - Bd).norm() == 1
      and (Cd - Ad).norm() == 2)
dx, dy = sp.symbols('dx dy', real=True)
Dd = V(dx, dy, 0)
cond = sp.expand((Dd - Ad).dot(normal(Pd, Bd, Cd)))   # AD∥平面 PBC
check('例6 AD∥平面 PBC 当且仅当 D 在过 A 且平行于 BC 的直线上', sp.solve(cond, dx) == [0])
Dd = V(0, dy, 0)
check('例6 此时 AD⊥PB，且 AD⊥平面 PAB', z((Dd - Ad).dot(Bd - Pd)) and parallel(V(0, 1, 0), normal(Pd, Ad, Bd)))

# ---------------------------------------------------------------- 例7  改编自 2022浙江 T19
th = sp.symbols('th', positive=True)                       # ∠BCF，F 不在底面内：0<th<π
Cz, Dz, Bz, Az = V(0, 0, 0), V(0, 3, 0), V(2, 0, 0), V(2, 5, 0)
Fz = sp.Matrix([2 * sp.cos(th), 0, 2 * sp.sin(th)])        # CF⊥DC，CF=2
Ez = Fz + V(0, 1, 0)
Nz = (Bz + Cz) / 2
cosang = lambda P, Q, R_: sp.simplify((Q - P).dot(R_ - P) / sp.sqrt((Q - P).dot(Q - P) * (R_ - P).dot(R_ - P)))
check('例7 数据：AB=5，DC=3，EF=1，AB∥DC∥EF，BC⊥AB，CF⊥DC，CF⊥EF',
      (Bz - Az).norm() == 5 and (Dz - Cz).norm() == 3 and z((Ez - Fz).dot(Ez - Fz) - 1)
      and parallel(Bz - Az, Dz - Cz) and parallel(Ez - Fz, Dz - Cz) and z((Cz - Bz).dot(Az - Bz))
      and z((Fz - Cz).dot(Dz - Cz)) and z((Fz - Cz).dot(Ez - Fz)))
check('例7 数据：∠BAD=∠CDE=45°（对任意 th）', z(cosang(Az, Bz, Dz) - sqrt(2) / 2) and z(cosang(Dz, Cz, Ez) - sqrt(2) / 2))
ths = [x for x in sp.solve((Fz - Bz).dot(Fz - Bz) - 4, th) if 0 < x < sp.pi]
check('例7 BF=2 当且仅当 ∠BCF=π/3（唯一）', ths == [sp.pi / 3])
Fz, Ez = Fz.subs(th, sp.pi / 3), Ez.subs(th, sp.pi / 3)
check('例7 CB=CF=BF=2，F 不在底面内，FN⊥BC，DC⊥平面 BCF', (Bz - Cz).norm() == 2 and z((Fz - Cz).norm() - 2)
      and z((Fz - Bz).norm() - 2) and not z(Fz[2])
      and z((Fz - Nz).dot(Cz - Bz)) and z((Dz - Cz).dot(Bz - Cz)) and z((Dz - Cz).dot(Fz - Cz)))
check('例7 FN⊥平面 ABCD，FN⊥AD', line_perp_plane(Fz - Nz, Az, Bz, Cz) and z((Fz - Nz).dot(Dz - Az)))
check('例7 仅 CB=CF 时 FN 不一定垂直于 BC（th=π/2 反例）', not z((sp.Matrix([0, 0, 2]) - Nz).dot(Cz - Bz)))

# ---------------------------------------------------------------- 例8 2023浦东一模 T18
Cp, Ap, Bp = V(0, 0, 0), V(1, 0, 0), V(0, sqrt(3), 0)     # 斜边 AB=2，∠ABC=30°
check('例8 AB=2，∠ABC=30°', (Bp - Ap).norm() == 2 and z((Ap - Bp).dot(Cp - Bp) - 2 * sqrt(3) * sqrt(3) / 2))
Op = (Ap + Bp) / 2
hh = sp.symbols('hh', positive=True)
# 平面 PAB⊥底面且 PA=PB：P 在过 AB 的竖直平面内，且在 AB 的中垂面上
x_, y_ = sp.symbols('x_ y_', real=True)
Pgen = Op + x_ * (Bp - Ap) + V(0, 0, hh)
xs = sp.solve((Pgen - Ap).dot(Pgen - Ap) - (Pgen - Bp).dot(Pgen - Bp), x_)
Pp = Pgen.subs(x_, xs[0])
check('例8 PA=PB 且平面 PAB⊥底面推出 P 在底面的射影为 O', xs == [0])
Ep = (Op + Cp) / 2
check('例8 △AOC 为正三角形，AE⊥OC，PC⊥AE',
      z((Op - Ap).norm() - (Cp - Ap).norm()) and z((Op - Cp).norm() - (Cp - Ap).norm())
      and z((Ep - Ap).dot(Cp - Op)) and z((Ep - Ap).dot(Cp - Pp)))
# 例8 解法二：C 为原点，A(1,0,0)，B(0,√3,0)，P(1/2,√3/2,h)，E(1/4,√3/4,0)，AE·CP=0（与 h 无关）
check('例8 解法二：AE·CP=-3/8+3/8=0（任意 h）',
      z((Ep - Ap).dot(Pp - Cp)) and z((Ep - Ap).dot(V(R(1, 2), sqrt(3) / 2, 0)) - 0))

# ---------------------------------------------------------------- 例9 改编自 2023新高考Ⅱ卷 T20
Dt, Bt, Ct = V(0, 0, 0), V(2, 0, 0), V(0, 2, 0)          # DB=DC=2，BD⊥CD
ax, ay, az_ = sp.symbols('ax ay az', real=True)
At = sp.Matrix([ax, ay, az_])
cond = [At.dot(At) - 4, At.dot(Bt) - 2 * 2 * R(1, 2), At.dot(Ct) - 2 * 2 * R(1, 2)]   # DA=2，∠ADB=∠ADC=60°
solsA = sp.solve(cond, [ax, ay, az_], dict=True)
check('例9 满足条件的 A 只有关于底面对称的两个位置', len(solsA) == 2)
Et = (Bt + Ct) / 2
ok = True
for sd in solsA:
    Av = At.subs(sd)
    ok &= z((Av - Bt).norm() - 2) and z((Av - Ct).norm() - 2)
    ok &= z((Ct - Bt).dot(Av - Dt))                                   # BC⊥DA
    ok &= z((Av - Et).norm() - sqrt(2)) and z((Et - Dt).norm() - sqrt(2))
    ok &= line_perp_plane(Av - Et, Bt, Ct, Dt) and planes_perp(Av, Bt, Ct, Bt, Ct, Dt)
check('例9 AB=AC=2，BC⊥DA，AE=DE=√2，AE⊥平面 BCD，平面 ABC⊥平面 BCD', ok)
# 例9（1）解法二：DA·BC=DA·DC-DA·DB=2·2cos60°-2·2cos60°=0
ok9 = True
for sd in solsA:
    Av = At.subs(sd)
    ok9 &= z((Av - Dt).dot(Ct - Dt) - 2) and z((Av - Dt).dot(Bt - Dt) - 2)
check('例9(1) 解法二：DA·DC=DA·DB=2，故 DA·BC=0', ok9)

# ---------------------------------------------------------------- 例10 2025青浦一模 T18
Cq, Aq, Bq = V(0, 0, 0), V(2 * sqrt(6), 0, 0), V(0, 2 * sqrt(3), 0)
check('例10 AB=6，BC=2√3，AC=2√6，∠ACB=90°', (Aq - Bq).norm() == 6 and z((Aq - Cq).dot(Bq - Cq)))
Dq = Aq + R(2, 3) * (Bq - Aq)
Eq = Cq + R(2, 3) * (Bq - Cq)
check('例10 DE∥AC，DE∥平面 PAC（任取 P）', parallel(Eq - Dq, Cq - Aq)
      and line_par_plane(Dq, Eq - Dq, V(1, 1, 5), Aq, Cq))
check('例10 AC²=AD·AB，CD⊥AB', z((Aq - Cq).dot(Aq - Cq) - (Dq - Aq).norm() * (Bq - Aq).norm()) and z((Dq - Cq).dot(Bq - Aq)))
w = sp.symbols('w', real=True)
Pq = Aq + w * (Bq - Aq) + V(0, 0, 3)          # 平面 PAB⊥底面：P 在过 AB 的竖直平面内
ws = sp.solve((Pq - Dq).dot(Cq - Aq), w)
check('例10 PD⊥AC 推出 P 的射影为 D，PD⊥平面 ABC', ws == [R(2, 3)] and line_perp_plane(Pq.subs(w, ws[0]) - Dq, Aq, Bq, Cq))

# ---------------------------------------------------------------- 例11 2025长宁一模 T18
Ok_ = V(0, 0, 0)
Ak, Bk, Ck, Dk = V(-1, 0, 0), V(0, -1, 0), V(1, 0, 0), V(0, 1, 0)     # 正方形边长 √2
hk = sp.symbols('hk', positive=True)
A1k = V(0, 0, hk)
hv = sp.solve((A1k - Ak).dot(A1k - Ak) - 2, hk)
A1k = A1k.subs(hk, hv[0])
B1k = Bk + (A1k - Ak)
D1k = Dk + (A1k - Ak)
check('例11 AB=√2，OA1=1', (Bk - Ak).norm() == sqrt(2) and hv == [1])
check('例11 A1C⊥BD，A1C⊥BB1，A1C⊥平面 BDD1B1',
      z((Ck - A1k).dot(Dk - Bk)) and z((Ck - A1k).dot(B1k - Bk)) and line_perp_plane(Ck - A1k, Bk, Dk, D1k))
check('例11 侧棱 AA1 与底面不垂直（不能作坐标轴）', not parallel(A1k - Ak, V(0, 0, 1)))
# 例11 解法二：A1C=√2，AA1²+A1C²=AC²，AA1⊥A1C；BD⊥平面 AA1C
check('例11 解法二：A1C=√2，AA1⊥A1C，BD⊥A1O，BD⊥AC',
      z((Ck - A1k).norm() - sqrt(2)) and z((A1k - Ak).dot(Ck - A1k)) and z((Dk - Bk).dot(A1k - Ok_)) and z((Dk - Bk).dot(Ck - Ak)))

# ---------------------------------------------------------------- 例12 改编自 2024浦东二模 T18
Ae, De = V(-2, 0, 0), V(2, 0, 0)
Be, Ce = V(-1, 2 * sqrt(2), 0), V(1, 2 * sqrt(2), 0)
check('例12 等腰梯形：AD=4，BC=2，AB=CD=3，AD∥BC',
      (De - Ae).norm() == 4 and (Ce - Be).norm() == 2 and (Be - Ae).norm() == 3 and (Ce - De).norm() == 3
      and parallel(De - Ae, Ce - Be))
pz = sp.symbols('pz', positive=True)
px, py = sp.symbols('px py', real=True)
# 平面 PAD⊥底面：P 在过 AD 的竖直平面 y=0 内；PA=PD=2√3
Pe = V(px, 0, pz)
sol = sp.solve([(Pe - Ae).dot(Pe - Ae) - 12, (Pe - De).dot(Pe - De) - 12], [px, pz], dict=True)
Pe = Pe.subs(sol[0])
check('例12 P 的射影为 AD 中点 O，PO=2√2', Pe == V(0, 0, 2 * sqrt(2)))
lam = sp.symbols('lam')
Ee = Pe + lam * (De - Pe)
ls = sp.solve((Ce - Ee).dot(normal(Pe, Ae, Be)), lam)
check('例12 EC∥平面 PAB 当且仅当 PE:PD=1/2', ls == [R(1, 2)])
check('例12 法向量 n=(−2√2,1,2)，C 不在平面 PAB 内',
      parallel(normal(Pe, Ae, Be), V(-2 * sqrt(2), 1, 2)) and not in_plane(Ce, Pe, Ae, Be))
# 例12 解法二：E、F 为 PD、PA 中点，FE=BC，BCEF 为平行四边形，EC∥BF
Em, Fm = (Pe + De) / 2, (Pe + Ae) / 2
check('例12 解法二：E、F 为中点时 FE=BC，EC∥BF，且 EF=AD/2',
      Em - Fm == Ce - Be and parallel(Ce - Em, Fm - Be) and z((Em - Fm).norm() - (De - Ae).norm() / 2))

# ---------------------------------------------------------------- 例13  2023青浦一模 T14
# A：α=平面 ABCD 与 β=平面 ABB1A1 相交于 AB；α 内的 CD 与 AB 平行，且 CD∥β
check('例13 A 错：α、β 相交时 α 内存在与 β 平行的直线（CD∥平面 ABB1A1）',
      not planes_par(A, B, C, A, B, B1) and line_par_plane(C, D - C, A, B, B1))
Ehalf, Fhalf = (B + B1) / 2, (C + C1) / 2
check('例13 B 对：A1B1 与 EF（BB1、CC1 中点连线）都平行于底面且异面',
      line_par_plane(A1, B1 - A1, A, B, C) and line_par_plane(Ehalf, Fhalf - Ehalf, A, B, C)
      and not z((Ehalf - A1).dot((B1 - A1).cross(Fhalf - Ehalf))))
check('例13 C 对：垂直于同一平面的两直线方向平行', parallel(A1 - A, C1 - C))
check('例13 D 对：平面 ABB1A1、ADD1A1 都垂直于底面且相交于 AA1',
      planes_perp(A, B, B1, A, B, C) and planes_perp(A, D, D1, A, B, C) and not planes_par(A, B, B1, A, D, D1))

print()
print(f'{sum(ok for _, ok in results)}/{len(results)} checks passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
