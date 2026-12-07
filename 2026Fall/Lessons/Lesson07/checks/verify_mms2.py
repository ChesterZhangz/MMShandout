#!/usr/bin/env python3
"""第七课 MMS2：例题答案的独立验算。

每一项均由题设出发重新计算（数值扫描、随机取样或符号求解），
不复用讲义中的推导结论；端点、取等与存在性单独检验。
运行：python3 Lessons/Lesson07/checks/verify_mms2.py
"""
import math
import numpy as np
import sympy as sp

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + detail if detail else ''))


def bisect_roots(f, lo, hi, n=20001):
    xs = np.linspace(lo, hi, n)
    fs = [f(x) for x in xs]
    out = []
    for i in range(n - 1):
        if fs[i] == 0:
            out.append(xs[i])
        elif fs[i] * fs[i + 1] < 0:
            a, b = xs[i], xs[i + 1]
            for _ in range(80):
                m = (a + b) / 2
                if f(a) * f(m) <= 0:
                    b = m
                else:
                    a = m
            out.append(a)
    return out


deg = math.pi / 180

# ---------------------------------------------------------------- E01
# （1）2cos(π+A)+sin(π/2+2A)+3/2=0，求 A；（2）c-b=(sqrt3/3)a，证明直角三角形。
F = lambda A: 2 * math.cos(math.pi + A) + math.sin(math.pi / 2 + 2 * A) + 1.5
grid = np.linspace(1e-6, math.pi - 1e-6, 400001)
Fv = np.array([F(t) for t in grid])
zero_pts = grid[np.abs(Fv) < 1e-9]
check('E01(1) 左式在 (0,π) 上非负，零点唯一为 A=π/3',
      Fv.min() > -1e-12 and len(zero_pts) > 0 and np.all(np.abs(zero_pts - math.pi / 3) < 1e-3)
      and abs(F(math.pi / 3)) < 1e-15, f'min={Fv.min():.2e}, 零点附近={zero_pts.min():.6f}..{zero_pts.max():.6f}')
A1 = math.pi / 3
h = lambda C: math.sin(C) - math.sin(math.pi - A1 - C) - math.sqrt(3) / 3 * math.sin(A1)   # 2R=1
rts = bisect_roots(h, 1e-9, math.pi - A1 - 1e-9, 40001)
check('E01(2) 满足 c-b=(sqrt3/3)a 的三角形唯一，且 C=π/2', len(rts) == 1 and abs(rts[0] - math.pi / 2) < 1e-10,
      f'C={rts}')
a_, b_, c_ = math.sin(A1), math.sin(math.pi / 2 - A1), 1.0
check('E01(2) 回代：c-b=(sqrt3/3)a 且 a^2+b^2=c^2',
      abs(c_ - b_ - math.sqrt(3) / 3 * a_) < 1e-12 and abs(a_ ** 2 + b_ ** 2 - c_ ** 2) < 1e-12)

# ---------------------------------------------------------------- E02
# （1）(a+b)^2-c^2=4，C=60°，面积；沿约束曲线取样。
areas = []
for a in np.linspace(0.05, 5, 200):
    # 已知 a、C，求 b 使条件成立：c^2=a^2+b^2-ab
    g = lambda b: (a + b) ** 2 - (a * a + b * b - a * b) - 4
    for b in bisect_roots(g, 1e-6, 50, 2001):
        areas.append(0.5 * a * b * math.sin(60 * deg))
check('E02(1) 面积恒为 sqrt3/3', max(abs(s - math.sqrt(3) / 3) for s in areas) < 1e-9, f'{len(areas)} samples')
# （2）cosC/c=cosA/(3b-a)，以 2R=1 取样：给定 A，求 C。
sinCs = []
for A in np.linspace(0.05, math.pi - 0.1, 300):
    def h(C):
        B = math.pi - A - C
        a, b, c = math.sin(A), math.sin(B), math.sin(C)
        if abs(3 * b - a) < 1e-12:
            return float('nan')
        return math.cos(C) / c - math.cos(A) / (3 * b - a)
    for C in bisect_roots(h, 1e-6, math.pi - A - 1e-6, 3001):
        B = math.pi - A - C
        if abs(h(C)) < 1e-8 and abs(3 * math.sin(B) - math.sin(A)) > 1e-6:
            sinCs.append(math.sin(C))
check('E02(2) sinC=2sqrt2/3', len(sinCs) > 50 and max(abs(s - 2 * math.sqrt(2) / 3) for s in sinCs) < 1e-7,
      f'{len(sinCs)} samples')

# ---------------------------------------------------------------- E03
# f(x)=sin2x，f(A+π/3)=0，a=2，b=3，求 c。
A = sp.symbols('A')
candA = [r for r in sp.solveset(sp.sin(2 * A + 2 * sp.pi / 3), A, sp.Interval.open(0, sp.pi))]
cvals = []
c = sp.symbols('c', positive=True)
for Ar in candA:
    sols = sp.solve(sp.Eq(4, 9 + c ** 2 - 2 * 3 * c * sp.cos(Ar)), c)
    for s in sols:
        s = sp.nsimplify(s)
        # 回代：由 b、c 及夹角 A 作三角形，检验 a=2
        a_back = sp.sqrt(9 + s ** 2 - 6 * s * sp.cos(Ar))
        if s.is_real and s > 0 and sp.simplify(a_back - 2) == 0:
            cvals.append((Ar, sp.simplify(s)))
expected = sorted([(3 * math.sqrt(3) - math.sqrt(7)) / 2, (3 * math.sqrt(3) + math.sqrt(7)) / 2])
got = sorted(float(v) for _, v in cvals)
check('E03 A=π/6，c=(3sqrt3±sqrt7)/2；A=2π/3 无解', len(got) == 2 and all(abs(x - y) < 1e-12 for x, y in zip(got, expected))
      and all(Ar == sp.pi / 6 for Ar, _ in cvals), str(cvals))

# ---------------------------------------------------------------- E04
# b^2+c^2=a^2+bc。（1）sinC=2sinB，b=2，求面积；（2）b+c=1，求 a 的范围。
b, cc = 2, 4      # 由正弦定理 c/b=sinC/sinB=2
a2 = b * b + cc * cc - b * cc
A1 = math.acos((b * b + cc * cc - a2) / (2 * b * cc))
check('E04(1) 面积 2sqrt3', abs(0.5 * b * cc * math.sin(A1) - 2 * math.sqrt(3)) < 1e-12)
avals = []
for bb in np.linspace(1e-6, 1 - 1e-6, 200001):
    c2 = 1 - bb
    a = math.sqrt(bb * bb + c2 * c2 - bb * c2)
    assert abs(bb - c2) < a < bb + c2
    avals.append(a)
avals = np.array(avals)
check('E04(2) a∈[1/2,1)', abs(avals.min() - 0.5) < 1e-12 and avals.max() < 1 and avals.max() > 0.99999,
      f'min={avals.min():.10f}, max={avals.max():.8f}')

# ---------------------------------------------------------------- E05
# a-2c cosB=c。（1）cosB=1/3，c=3，求 b；（2）锐角三角形，sinC 的范围。
a = 3 * (1 + 2 / 3)
bsq = a * a + 9 - 2 * a * 3 / 3
check('E05(1) b=2sqrt6', abs(math.sqrt(bsq) - 2 * math.sqrt(6)) < 1e-12)
sins = []
for C in np.linspace(1e-4, math.pi / 2 - 1e-4, 3001):
    g = lambda B: math.sin(math.pi - B - C) - 2 * math.sin(C) * math.cos(B) - math.sin(C)
    for B in bisect_roots(g, 1e-6, math.pi - C - 1e-6, 2001):
        A = math.pi - B - C
        if max(A, B, C) < math.pi / 2:
            sins.append(math.sin(C))
sins = np.array(sins)
check('E05(2) sinC∈(1/2,sqrt2/2)', sins.min() > 0.5 and sins.max() < math.sqrt(2) / 2
      and sins.min() < 0.5005 and sins.max() > math.sqrt(2) / 2 - 5e-4, f'min={sins.min():.6f}, max={sins.max():.6f}')

# ---------------------------------------------------------------- E06
# AB=3，AC=2，D 在边 BC 上，AB·AD=1，AD·AC=5/3，求 AB·AC。
t, m = sp.symbols('t m', real=True)
sols = sp.solve([9 * (1 - t) + t * m - 1, (1 - t) * m + 4 * t - sp.Rational(5, 3)], [t, m], dict=True)
valid = [s for s in sols if 0 <= s[t] <= 1 and abs(s[m]) <= 6]
check('E06 AB·AC=-3（唯一满足 D 在边 BC 上）', len(valid) == 1 and valid[0][m] == -3, str(sols))
cosA = -3 / 6
Bv = np.array([3.0, 0]); Cv = 2 * np.array([cosA, math.sqrt(1 - cosA ** 2)])
Dv = Bv / 3 + 2 * Cv / 3
check('E06 坐标回代', abs(Bv @ Dv - 1) < 1e-12 and abs(Dv @ Cv - 5 / 3) < 1e-12)

# ---------------------------------------------------------------- E07
# 三个单位向量，|a·b|=1/2，|a·c|=sqrt3/2，求 b·c 的全部可能值。
vals = set()
angs = np.linspace(0, 2 * math.pi, 7201)[:-1]
U = np.column_stack([np.cos(angs), np.sin(angs)])
a = np.array([1.0, 0])
B = U[np.abs(np.abs(U @ a) - 0.5) < 1e-9]
Cs = U[np.abs(np.abs(U @ a) - math.sqrt(3) / 2) < 1e-9]
for bvec in B:
    for cvec in Cs:
        vals.add(round(float(bvec @ cvec), 9))
check('E07 集合 {-sqrt3/2,0,sqrt3/2}', vals == {round(-math.sqrt(3) / 2, 9), 0.0, round(math.sqrt(3) / 2, 9)}
      or vals == {round(-math.sqrt(3) / 2, 9), -0.0, round(math.sqrt(3) / 2, 9)}, str(vals))

# ---------------------------------------------------------------- E08
# ∠A=45°，|AB|=|BC|=2，M 为 AB 中点，D 在线段 AC 上，DB·DM 的最小值。
Av = np.array([0.0, 0.0]); Bv = np.array([2.0, 0.0])
# C 在射线 AC（与 AB 成 45°）上且 |BC|=2，C≠A
s = sp.symbols('s', positive=True)
sC = [r for r in sp.solve(sp.Eq((s / sp.sqrt(2) - 2) ** 2 + (s / sp.sqrt(2)) ** 2, 4), s) if r > 0][0]
Cv = float(sC) * np.array([1 / math.sqrt(2), 1 / math.sqrt(2)])
Mv = (Av + Bv) / 2
best = min((Bv - D) @ (Mv - D) for D in (Av + lam * (Cv - Av) for lam in np.linspace(0, 1, 1000001)))
check('E08 最小值 7/8', abs(best - 7 / 8) < 1e-9, f'min={best:.10f}')

# ---------------------------------------------------------------- E09
# 选出不正确的命题：A 若 z=z̄ 则 z 为实数；B 若 z^2<0 则 z 为纯虚数；
# C 若 |z+1|=|z-1| 则 z 为纯虚数；D 若 z^3=1 则 z̄=z^2。
def is_pure_imag(z):
    return abs(z.real) < 1e-12 and abs(z.imag) > 1e-12
rng = np.random.default_rng(5)
zs = list(rng.normal(size=4000) + 1j * rng.normal(size=4000))
zs += list(rng.normal(size=500) + 0j) + list(1j * rng.normal(size=500)) + [0j, 2 + 0j, 3j, -1j]
# A：取满足 z=z̄ 的样本，全部为实数
A_ok = all(abs(z.imag) < 1e-12 for z in zs if abs(z - z.conjugate()) < 1e-12)
# B：z^2 为负实数的样本全部为纯虚数，且纯虚数样本确实出现
B_cases = [z for z in zs if abs((z * z).imag) < 1e-12 and (z * z).real < -1e-12]
B_ok = len(B_cases) > 100 and all(is_pure_imag(z) for z in B_cases)
# C：z=0 满足条件但不是纯虚数
C_false = abs(abs(0j + 1) - abs(0j - 1)) < 1e-15 and not is_pure_imag(0j)
# D：z^3=1 的三个根均满足 z̄=z^2
cube_roots = np.roots([1, 0, 0, -1])
D_ok = all(abs(z.conjugate() - z * z) < 1e-12 for z in cube_roots) and len(cube_roots) == 3
check('E09 A、B、D 为真，C 为假（选 C）', A_ok and B_ok and C_false and D_ok,
      f'B 样本数={len(B_cases)}')

# ---------------------------------------------------------------- E10
# z1+z2=3+4i，conj(z1)-conj(z2)=-2+i，求 |z1^2-z2^2|。
x1, y1, x2, y2 = sp.symbols('x1 y1 x2 y2', real=True)
z1 = x1 + sp.I * y1; z2 = x2 + sp.I * y2
sol = sp.solve([sp.re(z1 + z2) - 3, sp.im(z1 + z2) - 4,
                sp.re(sp.conjugate(z1) - sp.conjugate(z2)) + 2, sp.im(sp.conjugate(z1) - sp.conjugate(z2)) - 1],
               [x1, y1, x2, y2], dict=True)[0]
val = sp.Abs(sp.expand((z1 ** 2 - z2 ** 2).subs(sol)))
check('E10 |z1^2-z2^2|=5sqrt5', sp.simplify(val - 5 * sp.sqrt(5)) == 0, f'z1={z1.subs(sol)}, z2={z2.subs(sol)}')

# ---------------------------------------------------------------- E11
# z 为实系数方程 x^2+px+q=0 的虚根，|z-1|=2，z 对应点在 y^2=4x 上，求 p。
u, v = sp.symbols('u v', real=True)
sols = sp.solve([(u - 1) ** 2 + v ** 2 - 4, v ** 2 - 4 * u], [u, v], dict=True)
ps = set()
for s in sols:
    if s[v] != 0:
        z = s[u] + sp.I * s[v]
        p = -(z + sp.conjugate(z))
        q = z * sp.conjugate(z)
        # 回代：z 为 x^2+px+q=0 的根，且 p、q 为实数
        assert sp.simplify(z ** 2 + p * z + q) == 0 and p.is_real and sp.simplify(q).is_real
        ps.add(sp.simplify(p))
check('E11 p=-2', ps == {-2}, str(sols))

# ---------------------------------------------------------------- E12
# |z1-1+i|<=sqrt2，|z2|=|z2+1-i|，求 |z1-z2| 的最小值。
# z2 的集合：到 0 与 -1+i 距离相等的点；z1 在圆面内。网格取样求距离最小值。
best = 1e9
for ang in np.linspace(0, 2 * math.pi, 721):
    for rho in np.linspace(0, math.sqrt(2), 121):
        z1 = complex(1, -1) + rho * complex(math.cos(ang), math.sin(ang))
        # 对固定 z1，z2 在直线上：参数化直线，求最小距离
        for s in np.linspace(-3, 3, 241):
            z2 = complex(-0.5, 0.5) + s * complex(1, 1) / math.sqrt(2)
            assert abs(abs(z2) - abs(z2 + 1 - 1j)) < 1e-9
            best = min(best, abs(z1 - z2))
check('E12 最小值 sqrt2/2', abs(best - math.sqrt(2) / 2) < 1e-6, f'min={best:.8f}')

# ---------------------------------------------------------------- E13
# 锐角△，CD 为 CA 在 CB 上的投影向量，2c sinB=sqrt5|CD|；（1）cosC；（2）b=sqrt3，a=3c cosB，求周长。
cosCs = []
for B in np.linspace(0.05, math.pi / 2 - 0.05, 60):
    def g(C):
        A = math.pi - B - C
        a, b, c = math.sin(A), math.sin(B), math.sin(C)   # 2R=1
        CA = np.array([b * math.cos(C), b * math.sin(C)]); CB = np.array([a, 0.0])
        CD = (CA @ CB) / (CB @ CB) * CB
        return 2 * c * math.sin(B) - math.sqrt(5) * np.linalg.norm(CD)
    for C in bisect_roots(g, math.pi / 2 - B + 1e-6, math.pi / 2 - 1e-6, 2001):
        cosCs.append(math.cos(C))
check('E13(1) 满足条件的 C 均有 cosC=2/3', len(cosCs) > 0 and max(abs(x - 2 / 3) for x in cosCs) < 1e-9,
      f'{len(cosCs)} samples, range=[{min(cosCs):.4f},{max(cosCs):.4f}]')
a_, c_ = sp.symbols('a c', positive=True)
bS = sp.sqrt(3); cosC = sp.Rational(2, 3)
eqs = [sp.Eq(c_ ** 2, a_ ** 2 + bS ** 2 - 2 * a_ * bS * cosC),
       sp.Eq(a_, 3 * c_ * (a_ ** 2 + c_ ** 2 - bS ** 2) / (2 * a_ * c_))]
sol = sp.solve(eqs, [a_, c_], dict=True)
ok = False
for s in sol:
    av, cv = sp.nsimplify(s[a_]), sp.nsimplify(s[c_])
    angs = [sp.acos((bS ** 2 + cv ** 2 - av ** 2) / (2 * bS * cv)), sp.acos((av ** 2 + cv ** 2 - bS ** 2) / (2 * av * cv))]
    angs.append(sp.pi - angs[0] - angs[1])
    acute = all(float(x) < math.pi / 2 for x in angs)
    per = sp.simplify(av + bS + cv)
    if acute and sp.simplify(per - (2 * sp.sqrt(3) + sp.sqrt(2))) == 0:
        ok = True
check('E13(2) 周长 2sqrt3+sqrt2', ok, str(sol))

# ---------------------------------------------------------------- E14
# a 与 b 夹角 θ，b-a 与 a 夹角 3θ，θ∈(0,π/3)，|a|=1，x、y 为 a、b-a 在 b 上的数量投影，求 x(y+sinθ) 的范围。
def angle(u, v):
    return math.acos(max(-1, min(1, u @ v / np.linalg.norm(u) / np.linalg.norm(v))))
vals = []
a = np.array([1.0, 0.0])
for th in np.linspace(1e-4, math.pi / 3 - 1e-4, 4001):
    d = np.array([math.cos(th), math.sin(th)])
    g = lambda r: angle(r * d - a, a) - 3 * th
    rs = bisect_roots(g, 1e-6, 10, 4001)
    for r in rs:
        bvec = r * d
        if abs(g(r)) > 1e-8:
            continue
        x = a @ bvec / np.linalg.norm(bvec)
        y = (bvec - a) @ bvec / np.linalg.norm(bvec)
        vals.append(x * (y + math.sin(th)))
vals = np.array(vals)
lo_exact = (math.sqrt(3) - 1) / 4
check('E14 范围 ((sqrt3-1)/4, sqrt2/2]', vals.min() > lo_exact and vals.min() < lo_exact + 1e-3
      and abs(vals.max() - math.sqrt(2) / 2) < 1e-6, f'min={vals.min():.6f}, max={vals.max():.8f}')


# ---------------------------------------------------------------- 第二种解法中的关键结论
# E04 解法二：a=1/(2sin(C+π/6))，C∈(0,2π/3)。
ok = True
for C in np.linspace(0.01, 2 * math.pi / 3 - 0.01, 200):
    B = 2 * math.pi / 3 - C
    k = 1 / (math.sin(B) + math.sin(C))          # 2R，使 b+c=1
    ok &= abs(k * math.sin(math.pi / 3) - 1 / (2 * math.sin(C + math.pi / 6))) < 1e-12
check('E04(2) 解法二 a=1/(2sin(C+π/6))', ok)
# E03 解法二：c=4sinC=(3sqrt3±sqrt7)/2。
ok = all(abs(4 * (0.5 * s * math.sqrt(7) / 4 + math.sqrt(3) / 2 * 0.75) - (3 * math.sqrt(3) + s * math.sqrt(7)) / 2) < 1e-12
         for s in (1, -1))
check('E03 解法二 c=4sinC', ok)
# E07 解法二：β-γ 为 π/6 的奇数倍，cos 值集合 {±sqrt3/2,0}。
vals = {round(math.cos(math.radians(b - g)), 9) for b in (60, 120, 240, 300) for g in (30, 150, 210, 330)}
check('E07 解法二 cos(β-γ) 的取值集合', vals == {round(math.sqrt(3) / 2, 9), 0.0, round(-math.sqrt(3) / 2, 9)})
# E08 解法二：DB·DM=2s^2-3s+2，s∈[0,2] 上最小值 7/8 于 s=3/4。
ss = np.linspace(0, 2, 200001); vv = 2 * ss ** 2 - 3 * ss + 2
check('E08 解法二 坐标法最小值 7/8', abs(vv.min() - 7 / 8) < 1e-10 and abs(ss[vv.argmin()] - 0.75) < 1e-4)
# E10 解法二：z1^2-z2^2=-2-11i。
z1 = 0.5 + 1.5j; z2 = 2.5 + 2.5j
check('E10 解法二 z1^2-z2^2=-2-11i', abs(z1 ** 2 - z2 ** 2 - (-2 - 11j)) < 1e-12)
# E13(2) 解法二：a^2+3c^2=9 与 c^2=a^2+3-(4sqrt3/3)a 联立得 a=sqrt3，c^2=2。
a = math.sqrt(3); c2 = a * a + 3 - 4 * math.sqrt(3) / 3 * a
check('E13(2) 解法二 a=sqrt3，c^2=2', abs(c2 - 2) < 1e-12 and abs(a * a + 3 * c2 - 9) < 1e-12)

print()
n_fail = sum(1 for _, ok in RESULTS if not ok)
print(f'{len(RESULTS)} checks, {n_fail} failed')
raise SystemExit(1 if n_fail else 0)
