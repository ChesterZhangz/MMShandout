#!/usr/bin/env python3
"""第十八课课后作业（MMS1、MMS2）答案的独立验算．

运行：python3 -I verify_hw.py
每项打印 PASS；全部通过时以 0 退出．
"""
import math
import random
import sys

import sympy as sp

random.seed(18)
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name)


x, t, a, k, v, m, n = sp.symbols('x t a k v m n', real=True)
E = math.e

# ---------------------------------------------------------------- MMS1
# P01 2024普陀一模 T11：a 的取值范围 (4e^{-3/4}, +inf)
h = (4 * x + 1) * sp.exp(-x)
crit = sp.solve(sp.diff(h, x), x)
check('MMS1-P01 h(x)=(4x+1)e^{-x} 的驻点为 3/4', crit == [sp.Rational(3, 4)])
hmax = h.subs(x, sp.Rational(3, 4))
check('MMS1-P01 h(3/4)=4e^{-3/4}', sp.simplify(hmax - 4 * sp.exp(-sp.Rational(3, 4))) == 0)
grid = [i / 2000 for i in range(1, 2000)]
A0 = 4 * math.exp(-0.75)


def p01_ok(av):
    # 极限即 f'(x0)-1 = a e^{x0} - 4x0 - 1
    return all(av * math.exp(x0) - 4 * x0 - 1 > 0 for x0 in grid)


check('MMS1-P01 a=4e^{-3/4}+1e-6 满足条件', p01_ok(A0 + 1e-6))
check('MMS1-P01 a=4e^{-3/4} 不满足（x0=3/4 处等于 0）', abs(A0 * math.exp(0.75) - 4) < 1e-12 and not p01_ok(A0 - 1e-9))
# 极限的数值检验：a=2，x0=0.5
fa = lambda xx, av=2.0: av * math.exp(xx) - 2 * xx * xx
x0 = 0.5
num = (fa(x0 + 1e-7) - fa(x0) - 1e-7) / 1e-7
check('MMS1-P01 差商极限等于 f\'(x0)-1', abs(num - (2 * math.exp(x0) - 4 * x0 - 1)) < 1e-5)

# P04 2022徐汇二模 T16：答案 D
phi = lambda xx: 2 ** xx * math.log(2) - 2 * xx
xs = math.log2(2 / math.log(2) ** 2)
phimin = phi(xs)
check('MMS1-P04 phi 的最小值约为 -1.23', abs(phimin - (2 / math.log(2) - 2 * xs)) < 1e-12 and -1.24 < phimin < -1.22)
a1 = phimin - 1
check('MMS1-P04 a=phi_min-1 时 h\'(x)>=1>0（①为假）', all(phi(-50 + i * 0.01) - a1 >= 1 - 1e-9 for i in range(10001)))


def find_pair(av):
    F = lambda xx: 2 ** xx + xx * xx + av * xx
    dF = lambda xx: 2 ** xx * math.log(2) + 2 * xx + av
    lo, hi = -abs(av) - 1, abs(av)
    for _ in range(200):
        mid = (lo + hi) / 2
        if dF(mid) < 0:
            lo = mid
        else:
            hi = mid
    x0_ = lo
    x1 = x0_ - 1
    target = F(x1)
    L, R = x0_, x0_ + 1
    while F(R) < target:
        R += 1
    for _ in range(200):
        mid = (L + R) / 2
        if F(mid) < target:
            L = mid
        else:
            R = mid
    return x1, L, F


ok = True
for _ in range(200):
    av = random.uniform(-50, 50)
    x1, x2, F = find_pair(av)
    mm = (2 ** x1 - 2 ** x2) / (x1 - x2)
    nn = ((x1 * x1 + av * x1) - (x2 * x2 + av * x2)) / (x1 - x2)
    ok = ok and abs(x1 - x2) > 0.5 and abs(mm + nn) < 1e-6 * max(1, abs(mm))
check('MMS1-P04 对随机 a 均找到 x1≠x2 使 m=-n（②为真）', ok)

# P03 2026金山一模 T21（2）：a 的取值范围 (-inf, 0]
x1s, x2s = sp.symbols('x1 x2', positive=True)
fU = lambda z: z - a / z
diff = (fU(x1s) + fU(x2s)) / 2 - fU((x1s + x2s) / 2)
check('MMS1-P03 恒等式 (f1+f2)/2-f(mid)=-a(x1-x2)^2/(2x1x2(x1+x2))',
      sp.simplify(diff + a * (x1s - x2s) ** 2 / (2 * x1s * x2s * (x1s + x2s))) == 0)
check('MMS1-P03 x1=1,x2=3 时差为 -a/6', sp.simplify(diff.subs({x1s: 1, x2s: 3}) + a / 6) == 0)


def U_ok(av):
    for _ in range(3000):
        p, q = random.uniform(0.01, 20), random.uniform(0.01, 20)
        if (p - av / p + q - av / q) / 2 < (p + q) / 2 - av / ((p + q) / 2) - 1e-12:
            return False
    return True


check('MMS1-P03 a=-1、a=0 满足，a=0.01、a=1 不满足', U_ok(-1) and U_ok(0) and not U_ok(0.01) and not U_ok(1))

# P02 2026崇明一模 T21（1）（3）
f4 = x ** 3 - 2 * x ** 2 + x
l1 = f4.subs(x, 1) + sp.diff(f4, x).subs(x, 1) * (x - 1)
check('MMS1-P02(a) 切线 l_1(x)=0，f(x)-l_1(x)=x(x-1)^2', sp.expand(f4 - l1 - x * (x - 1) ** 2) == 0 and l1 == 0)
mem = lambda xx: xx * (xx - 1) ** 2 <= 0
check('MMS1-P02(a) M(f,1)=(-inf,0]∪{1}（网格检验）',
      all(mem(xx) == (xx <= 0 or xx == 1) for xx in [i / 100 for i in range(-500, 501)]))
fb = a * sp.log(x) + x ** 2 / 2
lb = fb.subs(x, 1) + sp.diff(fb, x).subs(x, 1) * (x - 1)
phib = sp.simplify(fb - lb)
check('MMS1-P02(b) phi\'(x)=(x-1)(x-a)/x', sp.simplify(sp.diff(phib, x) - (x - 1) * (x - a) / x) == 0)
phif = sp.lambdify((x, a), phib, 'math')
g4 = [10 ** (-6 + i * 0.002) for i in range(5001)]
ok_neg = all(phif(xx, av) > 0 for av in [-5, -1, -0.3, 0] for xx in g4 if abs(xx - 1) > 1e-6)
check('MMS1-P02(b) a<=0 时 phi(x)>0（x≠1）', ok_neg)
ok_pos = all(phif(math.exp(-2 / av), av) < av - 1 for av in [0.05, 0.2, 0.5, 0.9, 0.999])
check('MMS1-P02(b) 0<a<1 时 phi(e^{-2/a})<a-1<0', ok_pos)

# P05 2026徐汇一模 T21（2）（3）
ok = True
for _ in range(500):
    b1, d = random.uniform(0.01, 10), random.uniform(0.01, 5)
    g = lambda z: math.log(z) - z * z  # g'(z)=1/z-2z 严格减
    b = [b1 + i * d for i in range(4)]
    ok = ok and g(b[3]) - g(b[2]) < g(b[1]) - g(b[0])
check('MMS1-P05(a) 以 S 函数 g(x)=ln x - x^2 抽样检验增量不等式', ok)
Fs = [lambda z: 1 - math.exp(z), lambda z: 1 - z - math.exp(z)]
ok = True
for F in Fs:
    pts = [-30 + i * 0.01 for i in range(6001)]
    ok = ok and all((F(z) > 0) == (z < 0) for z in pts if abs(z) > 1e-9)
    ok = ok and all(F(pts[i]) > F(pts[i + 1]) for i in range(len(pts) - 1))
check('MMS1-P05(b) 满足题设的 S 函数实例均严格减', ok)
# 反证法的关键一步：k>0 时 x3=x2-(F(x2)+1)/k 处切线值为 -1
F2, kk = 3.7, 0.4
x2v = -2.0
x3v = x2v - (F2 + 1) / kk
check('MMS1-P05(b) 切线在 x3 处的值为 -1 且 x3<x2', abs(F2 + kk * (x3v - x2v) + 1) < 1e-12 and x3v < x2v)

# P06 2024松江二模 T21（2）（3）
tt = sp.symbols('tt', positive=True)
fs = lambda z: z * sp.log(z) + a
phi6 = fs(x) + fs(tt - x)
check('MMS1-P06(a) phi\'(t/2)=0', sp.simplify(sp.diff(phi6, x).subs(x, tt / 2)) == 0)
check('MMS1-P06(a) phi(t/2)=f(t)-t ln2+a',
      sp.simplify(sp.expand_log(phi6.subs(x, tt / 2) - (fs(tt) - tt * sp.log(2) + a), force=True)) == 0)
ok = True
for _ in range(2000):
    T = random.uniform(0.01, 30)
    X = random.uniform(1e-6, T - 1e-6) if T > 2e-6 else T / 2
    av = random.uniform(-5, 5)
    lhs = X * math.log(X) + (T - X) * math.log(T - X) + 2 * av
    rhs = T * math.log(T) + av - T * math.log(2) + av
    ok = ok and lhs >= rhs - 1e-9
check('MMS1-P06(a) 随机抽样不等式成立', ok)
pts = [i / 1000 for i in range(1, 60001)]
check('MMS1-P06(b) x ln x + 1 + x cos x < e^x（0<x<=60 网格）',
      all(z * math.log(z) + 1 + z * math.cos(z) < math.exp(z) for z in pts))
check('MMS1-P06(b) x^2+1<e^x（0<x<=60 网格）', all(z * z + 1 < math.exp(z) for z in pts))
check('MMS1-P06(b) psi\'(x)=-(x-1)^2 e^{-x}',
      sp.simplify(sp.diff((x ** 2 + 1) * sp.exp(-x), x) + (x - 1) ** 2 * sp.exp(-x)) == 0)

# ---------------------------------------------------------------- MMS2
# P01 2026浦东一模 T9：f'(1)=3+e^{-1}
fneg = x ** 3 + sp.exp(x) - 1
fpos = -fneg.subs(x, -x)
val = sp.diff(fpos, x).subs(x, 1)
check('MMS2-P01 f\'(1)=3+e^{-1}', sp.simplify(val - (3 + sp.exp(-1))) == 0)
check('MMS2-P01 f\'(1)=f\'(-1)', sp.simplify(val - sp.diff(fneg, x).subs(x, -1)) == 0)

# P02 2023嘉定一模 T12：速度 sqrt(3) v / 20
vv, tt2 = sp.symbols('vv tt2', positive=True)
s = sp.sqrt(3 * vv * tt2)
sp_val = sp.diff(s, tt2).subs(tt2, 100 / vv)
check('MMS2-P02 s\'(t)|_{vt=100}=sqrt(3) v/20', sp.simplify(sp_val - sp.sqrt(3) * vv / 20) == 0)
vnum = 2.3
tn = 100 / vnum
dn = (math.sqrt(3 * vnum * (tn + 1e-6)) - math.sqrt(3 * vnum * (tn - 1e-6))) / 2e-6
check('MMS2-P02 数值差商检验', abs(dn - math.sqrt(3) * vnum / 20) < 1e-6)

# P04 2026松江一模 T7：2025^2026 > 2026^2025
check('MMS2-P04 2026 ln2025 > 2025 ln2026', 2026 * sp.log(2025) - 2025 * sp.log(2026) > 0)
check('MMS2-P04 精确整数比较 2025^2026 > 2026^2025', 2025 ** 2026 > 2026 ** 2025)

# P05 2025松江一模 T16：答案 A
fz = lambda z: 0.0
gz = lambda z: z
ok = all(abs(fz(p) - fz(q)) <= abs(gz(p) - gz(q)) for p in range(-5, 6) for q in range(-5, 6))
check('MMS2-P05 反例 f=0,g=x 满足②的条件', ok)
check('MMS2-P05 反例中 f-g 在 0、1 处的值依次为 0、-1（②为假）', fz(0) - gz(0) == 0 and fz(1) - gz(1) == -1)
# ① 的论证：周期 T、减函数 => 常值；以周期非常值函数检验“周期且单调”不可兼得
per = lambda z: math.sin(z)
check('MMS2-P05 ① 的检验：非常值周期函数 sin x 不是减函数', not all(per(p) >= per(p + 0.1) for p in [i / 10 for i in range(-100, 100)]))

# P03 2026静安一模 T21（1）（3）
fa5 = x * (x - 1) * (x - a)
g1 = sp.expand(fa5.subs(x, x + 1))
cond = sp.Poly(sp.expand(g1 + g1.subs(x, -x)), x).coeffs()
check('MMS2-P03(a) f(x+1) 为奇函数当且仅当 a=2', sp.solve(cond, a) in ([2], {a: 2}, [(2,)]))
d5 = sp.diff(fa5, x)
check('MMS2-P03(b) f\'(a)=a^2-a', sp.expand(d5.subs(x, a) - (a ** 2 - a)) == 0)
f0 = fa5.subs(a, 0)
f1 = fa5.subs(a, 1)
check('MMS2-P03(b) a=0 时 x=0 为极大值点，a=1 时 x=1 为极小值点',
      sp.diff(f0, x, 2).subs(x, 0) < 0 and sp.diff(f1, x, 2).subs(x, 1) > 0)
gc = sp.expand(f0.subs(x, x + m) - n)
sol = sp.solve(sp.Poly(sp.expand(gc + gc.subs(x, -x)), x).coeffs(), [m, n], dict=True)
check('MMS2-P03(b) 对称中心唯一，为 (1/3,-2/27)', sol == [{m: sp.Rational(1, 3), n: sp.Rational(-2, 27)}])

# P06 2026杨浦一模 T21（1）（2）
ok = True
for _ in range(5000):
    p, q = random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5)
    ok = ok and abs(p * p - q * q) <= abs(p - q) + 1e-15
check('MMS2-P06(a) x^2 在 [-1/2,1/2] 上为压缩函数（抽样）', ok)


def compress_ok(kv, N=400):
    f6 = lambda z: math.exp(z) + kv * z
    zs = [i / N for i in range(N + 1)]
    return all(abs(f6(zs[i]) - f6(zs[j])) <= abs(zs[i] - zs[j]) + 1e-12 for i in range(0, N + 1, 7) for j in range(N + 1))


check('MMS2-P06(b) k=-2、k=1-e、k=-1.9 满足', compress_ok(-2) and compress_ok(1 - E) and compress_ok(-1.9))
check('MMS2-P06(b) k=-2.01、k=1-e+0.01 不满足', not compress_ok(-2.01) and not compress_ok(1 - E + 0.01))

bad = [nm for nm, c in results if not c]
print(f'{len(results) - len(bad)}/{len(results)} PASS')
sys.exit(1 if bad else 0)
