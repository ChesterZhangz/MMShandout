#!/usr/bin/env python3
"""第十六课《参数类型问题》课后作业（MMS1、MMS2）答案的独立验算．

    python3 -I verify_hw.py

每项打印 PASS/FAIL；全部通过时以 0 退出．
"""
import math
import random
import sys

import sympy as sp

random.seed(20261109)
E = math.e
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(('PASS' if cond else 'FAIL'), name)


# ---------------------------------------------------------------- MMS1
# M1-1.1  2021黄浦一模 T11：|a|=5，|b|=1，a·b=3，c=λa+(1-λ)b，
#         对任意 λ，|c+ka|≥2√5  <=>  k≤-6 或 k≥4．
lam, k = sp.symbols('lam k', real=True)
u, v = lam + k, 1 - lam
sq = sp.expand(25 * u**2 + 6 * u * v + v**2)
lam0 = sp.solve(sp.diff(sq, lam), lam)[0]
mn = sp.factor(sq.subs(lam, lam0))
check('M1-1.1 最小值为 4(k+1)^2/5', sp.simplify(mn - sp.Rational(4, 5) * (k + 1)**2) == 0)


def ok_11(kv):
    # 在 λ 的网格与精确最小点上检验 |c+ka|^2 >= 20
    f = sp.lambdify(lam, sq.subs(k, kv))
    pts = [i / 50 for i in range(-1000, 1001)] + [float(lam0.subs(k, kv))]
    return min(f(t) for t in pts) >= 20 - 1e-9


check('M1-1.1 k=4、k=-6 满足，k=3.9、k=-5.9 不满足',
      ok_11(4) and ok_11(-6) and not ok_11(3.9) and not ok_11(-5.9))
sol = sp.solve_univariate_inequality(mn >= 20, k, relational=False)
check('M1-1.1 解集为 (-oo,-6]∪[4,+oo)', sol == sp.Union(sp.Interval(-sp.oo, -6), sp.Interval(4, sp.oo)))

# M1-1.2  2026虹口一模 T11：a=(x+1)^2/e^x，x∈(-∞,-2)∪(0,+∞) 的取值集合为 (0,4/e]∪(e^2,+∞)．
x = sp.symbols('x', real=True)
h = (x + 1)**2 * sp.exp(-x)
check('M1-1.2 h\'(x)=(x+1)(1-x)e^{-x}', sp.simplify(sp.diff(h, x) - (x + 1) * (1 - x) * sp.exp(-x)) == 0)
hv = sp.lambdify(x, h)
right = [hv(0.0001 + i * 0.001) for i in range(60000)]
left = [hv(-2.0001 - i * 0.001) for i in range(30000)]
check('M1-1.2 右支取值 (0,4/e]，最大值 h(1)=4/e',
      abs(max(right) - 4 / E) < 1e-6 and min(right) > 0 and min(right) < 1e-20)
check('M1-1.2 左支取值 (e^2,+oo)，下确界 e^2 取不到',
      min(left) > E**2 and min(left) - E**2 < 1e-2 and max(left) > 1e10)


def has_root_12(a):
    # 方程 lg(x^2+2x)=lg(a e^x-1) 有解 <=> 存在 x 使 x^2+2x>0 且 a e^x-1=x^2+2x
    def F(t):
        return a * math.exp(t) - 1 - (t * t + 2 * t)
    grids = [(-60 + i * 0.01) for i in range(5799)] + [(0.0001 + i * 0.01) for i in range(6000)]
    vals = [(t, F(t)) for t in grids if t * t + 2 * t > 0]
    for (t1, f1), (t2, f2) in zip(vals, vals[1:]):
        if t2 - t1 < 0.02 and (f1 == 0 or f1 * f2 < 0):
            return True
    return any(abs(fv) < 1e-12 for _, fv in vals)


check('M1-1.2 h(1)=4/e 可取到；a=1.2、a=e^2+1 有解',
      has_root_12(1.2) and has_root_12(E**2 + 1) and abs(hv(1.0) - 4 / E) < 1e-15)
check('M1-1.2 a=1.5（∈(4/e,e^2]）、a=e^2、a=-0.1 无解',
      not has_root_12(1.5) and not has_root_12(E**2) and not has_root_12(-0.1))

# M1-2.1  2026长宁一模 T15：直线 y=±tx 与 x^2-y^2/3=1（x≤-1）有公共点 <=> 0<t<√3．答案 A．


def meets_left_branch(t):
    # 代入 y=tx：x^2(1-t^2/3)=1
    if 1 - t * t / 3 <= 0:
        return False
    xx = -1 / math.sqrt(1 - t * t / 3)
    P = (xx, t * xx)
    return abs(math.dist(P, (2, 0)) - math.dist(P, (-2, 0)) - 2) < 1e-9


check('M1-2.1 t∈(0,√3) 时存在 P，t≥√3 时不存在（答案 A）',
      all(meets_left_branch(t) for t in [0.01, 0.5, 1, 1.7, 1.732]) and
      not any(meets_left_branch(t) for t in [1.7321, 1.75, 3, 10]) and
      sp.solve(sp.Eq(x**2 * (1 - sp.Integer(3) / 3), 1), x) == [])

# M1-2.2  2026普陀一模 T12：(e^x-kx)(x^2+(k-2)x+1/4)≥0 对一切 x 成立 <=> k∈[1,e]．


def ok_22(kv):
    for i in range(-40000, 40001):
        t = i / 4000
        if (math.exp(t) - kv * t) * (t * t + (kv - 2) * t + 0.25) < -1e-12:
            return False
    return True


check('M1-2.2 k=1、2、e 满足', ok_22(1) and ok_22(2) and ok_22(E))
check('M1-2.2 k=0.99、e+0.01、-0.5、0 不满足',
      not ok_22(0.99) and not ok_22(E + 0.01) and not ok_22(-0.5) and not ok_22(0))
check('M1-2.2 k=e 时 g 的判别式 (e-2)^2-1<0', (E - 2)**2 - 1 < 0)

# M1-2.3  2026虹口一模 T21（2）：f(x)=x^3-3x，D=[-1,+∞)，g(x)=f(x+a)-f(x)>0 恒成立 <=> a>3．
a = sp.symbols('a', real=True)
g = sp.expand((x + a)**3 - 3 * (x + a) - (x**3 - 3 * x))
check('M1-2.3 g(x)=a(3x^2+3ax+a^2-3)', sp.expand(g - a * (3 * x**2 + 3 * a * x + a**2 - 3)) == 0)


def ok_23(av):
    lo = max(-1.0, -1.0 - av)
    for i in range(0, 200001):
        t = lo + i * 0.0005
        if (t + av)**3 - 3 * (t + av) - (t**3 - 3 * t) <= 0:
            return False
    return True


check('M1-2.3 a=3.01、4、10 满足', ok_23(3.01) and ok_23(4) and ok_23(10))
check('M1-2.3 a=3、2、1、0、-0.5、-1 不满足',
      not any(ok_23(av) for av in [3, 2, 1, 0, -0.5, -1]))

# M1-3.1  2026浦东一模 T19（1）（2）
p = sp.symbols('p', positive=True)
three = p**2 + 2 * p**2 * (1 - p)
check('M1-3.1(a) p=0.4 时三局两胜获胜概率 0.352<0.4', three.subs(p, sp.Rational(2, 5)) == sp.Rational(44, 125))
fp = sum(sp.binomial(n - 1, 2) * p**3 * (1 - p)**(n - 3) for n in (3, 4, 5))
# 独立核对：五局全打时至少赢三局的概率
fp2 = sum(sp.binomial(5, j) * p**j * (1 - p)**(5 - j) for j in (3, 4, 5))
check('M1-3.1(b) f(p)=6p^5-15p^4+10p^3（两种算法一致）',
      sp.expand(fp - (6 * p**5 - 15 * p**4 + 10 * p**3)) == 0 and sp.expand(fp - fp2) == 0)
check('M1-3.1(b) f\'(p)=30p^2(1-p)^2，f(1/2)=1/2',
      sp.expand(sp.diff(fp, p) - 30 * p**2 * (1 - p)**2) == 0 and fp.subs(p, sp.Rational(1, 2)) == sp.Rational(1, 2))
sim_p, wins, N = 0.4, 0, 200000
for _ in range(N):
    w = l = 0
    while w < 3 and l < 3:
        if random.random() < sim_p:
            w += 1
        else:
            l += 1
    wins += (w == 3)
check('M1-3.1(b) 模拟 p=0.4：f(0.4)≈0.31744', abs(wins / N - float(fp.subs(p, sp.Rational(2, 5)))) < 0.005)

# ---------------------------------------------------------------- MMS2
# M2-1.1  2026嘉定一模 T15：1+2^x=3^y=5^z，不可能为 x>z>y（答案 D）．


def xyz(t):
    return math.log2(t - 1), math.log(t, 3), math.log(t, 5)


ok_y_gt_z = all(xyz(t)[1] > xyz(t)[2] for t in [1.0001 + i * 0.01 for i in range(100000)])
X, Y, Z = xyz(9)
A_ok = X > Y > Z
X, Y, Z = xyz(2)
B_ok = Y > Z > X
X, Y, Z = xyz(1 + 2**0.75)
C_ok = Y > X > Z
check('M2-1.1 恒有 y>z，故 D 不可能；A、B、C 分别由 t=9、2、1+2^(3/4) 实现',
      ok_y_gt_z and A_ok and B_ok and C_ok)
check('M2-1.1 t=1+2^(3/4) 时 t^4>27 且 t^4<125', 27 < (1 + 2**0.75)**4 < 125)

# M2-1.2  2023金山二模 T11：∀x1∈[1,√2] ∃x2∈[-3,0]，x1|x1^2-a|<√(-x2^2-4x2) <=> a∈(2-√2,3)．
fmax = max(math.sqrt(max(0.0, -t * t - 4 * t)) for t in [-3 + i * 0.0005 for i in range(6001)])
check('M2-1.2 f 在 [-3,0] 上的最大值为 2', abs(fmax - 2) < 1e-9)


def ok_12(av):
    return all(t * abs(t * t - av) < 2 for t in [1 + i * (math.sqrt(2) - 1) / 20000 for i in range(20001)])


check('M2-1.2 a=2-√2+0.001、2、2.999 满足', ok_12(2 - math.sqrt(2) + 0.001) and ok_12(2) and ok_12(2.999))
check('M2-1.2 a=2-√2、3、0.5、3.5 不满足',
      not ok_12(2 - math.sqrt(2)) and not ok_12(3) and not ok_12(0.5) and not ok_12(3.5))

# M2-1.3  2026嘉定一模 T19（2）：x^3+ax+1 在 (0,+∞) 上有零点，a 的最大值为 -3∛2/2．
amax = -3 * 2**(1 / 3) / 2
hmin = min(t * t + 1 / t for t in [0.001 + i * 0.0001 for i in range(50000)])
check('M2-1.3 x^2+1/x 在 (0,+oo) 上的最小值为 3∛2/2', abs(hmin - (-amax)) < 1e-6)
x0 = 2**(-1 / 3)
check('M2-1.3 a=-3∛2/2 时 x=2^(-1/3) 为零点', abs(x0**3 + amax * x0 + 1) < 1e-12)
check('M2-1.3 a=-3∛2/2+0.01 时 (0,+oo) 上无零点',
      min(t**3 + (amax + 0.01) * t + 1 for t in [0.0001 + i * 0.0001 for i in range(100000)]) > 0)

# M2-2.1  2024长宁二模 T8：奇函数，x>0 时 f(x)=log2 x，f(a)>1 <=> a∈(-1/2,0)∪(2,+∞)．


def f21(t):
    if t > 0:
        return math.log2(t)
    if t < 0:
        return -math.log2(-t)
    return 0.0


grid = [i / 1000 for i in range(-5000, 5001)]
check('M2-2.1 解集为 (-1/2,0)∪(2,+oo)',
      all((f21(t) > 1) == ((-0.5 < t < 0) or t > 2) for t in grid))

# M2-2.2  2026青浦一模 T11：e^{x-1}-ax+a<0 的整数解唯一 <=> a∈(e,e^2/2]．


def int_sols(av):
    return [n for n in range(-50, 60) if math.exp(n - 1) - av * n + av < 0]


check('M2-2.2 a=e+0.001、e^2/2 时整数解为 {2}', int_sols(E + 0.001) == [2] and int_sols(E**2 / 2) == [2])
check('M2-2.2 a=e 时无整数解，a=e^2/2+0.001 时整数解为 {2,3}',
      int_sols(E) == [] and int_sols(E**2 / 2 + 0.001) == [2, 3])
check('M2-2.2 e^t/t（t≥1 的整数）严格递增',
      all(math.exp(t + 1) / (t + 1) > math.exp(t) / t for t in range(1, 50)))

# M2-3.1  2026松江一模 T19（3）：0<p<1/2 时一局定胜负更有利．
diff = sp.factor(p - (p**2 + 2 * p**2 * (1 - p)))
check('M2-3.1 p-(3p^2-2p^3)=p(1-p)(1-2p)', sp.expand(diff - p * (1 - p) * (1 - 2 * p)) == 0)
check('M2-3.1 p∈(0,1/2) 时差为正',
      all(float(diff.subs(p, sp.Rational(i, 1000))) > 0 for i in range(1, 500)))

print()
bad = [n for n, ok in results if not ok]
print(f'{len(results) - len(bad)}/{len(results)} PASS')
sys.exit(1 if bad else 0)
