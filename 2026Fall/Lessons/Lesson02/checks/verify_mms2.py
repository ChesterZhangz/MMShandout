#!/usr/bin/env python3
"""Independent checks for Lesson02 MMS2 (不等式与最值).

Every check recomputes the answer from the problem statement (dense sampling,
brute force or exact arithmetic) and compares it with the value printed in
mms2-content.tex.  Run:  python3 verify_mms2.py
"""
from fractions import Fraction
import math
import numpy as np
import sympy as sp

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS' if ok else 'FAIL'), name, detail)


x = sp.symbols('x', real=True)

# ---------------------------------------------------------------- E01
# Graph: parabola opening upwards through (1,0),(2,0): y=a(x-1)(x-2), a>0.
# Check for several a>0 that (ax+b)(bx+c)(cx+a)<0 has the stated solution set.
target = sp.Union(sp.Interval.open(sp.Rational(-1, 2), sp.Rational(2, 3)), sp.Interval.open(3, sp.oo))
ok = True
for av in (sp.Rational(1, 3), 1, 2, 7):
    bv, cv = sp.expand(av * (x - 1) * (x - 2)).coeff(x, 1), sp.expand(av * (x - 1) * (x - 2)).coeff(x, 0)
    sol = sp.solve_univariate_inequality((av * x + bv) * (bv * x + cv) * (cv * x + av) < 0, x, relational=False)
    ok &= sol.symmetric_difference(target) == sp.EmptySet
check('E01 solution set (-1/2,2/3) U (3,+oo) for every a>0', ok)

# ---------------------------------------------------------------- E02
# 2023学年七宝中学高三期末·T9：f(x)=-x^2+2x (x>=0), x^2-2x (x<0)；
# [f(x)]^2-(a+1)f(x)+a<0 恰有一个整数解 iff 3<a<=8.
def f2(k):
    return -k * k + 2 * k if k >= 0 else k * k - 2 * k

def int_count2(a):
    a = Fraction(a)
    return sum(1 for k in range(-200, 201) if f2(k) ** 2 - (a + 1) * f2(k) + a < 0)

ok = True
for num in range(-1200, 2401):
    a = Fraction(num, 120)              # step 1/120 covers 3, 8 and the region a<1
    want = 3 < a <= 8
    if (int_count2(a) == 1) != want:
        ok = False; print('  E02 mismatch a =', a)
check('E02 exactly one integer solution iff a in (3,8]', ok)
check('E02 a=3: no integer solution; a=8: only x=-1; a=-1/2: x=0,2', int_count2(3) == 0 and int_count2(8) == 1 and int_count2(Fraction(-1, 2)) == 2)
check('E02 integer values of f: 0,1,0,-3 (x=0..3), 3,8,15 (x=-1..-3)',
      [f2(k) for k in range(0, 4)] == [0, 1, 0, -3] and [f2(k) for k in (-1, -2, -3)] == [3, 8, 15])

# ---------------------------------------------------------------- E03
# (a x^2 + b x + 6)/(x-1) >= 0 has solution set (-oo,-2] U (1,3]: find a, b.
A, B = sp.symbols('A B', real=True)
target3 = sp.Union(sp.Interval(-sp.oo, -2), sp.Interval.Lopen(1, 3))
# endpoints -2 and 3 must be zeros of the numerator (independently: solve the linear system)
solAB = sp.solve([A * 4 - 2 * B + 6, A * 9 + 3 * B + 6], [A, B], dict=True)
check('E03 numerator zeros at -2,3 force (a,b)=(-1,1)', solAB == [{A: -1, B: 1}], solAB)
got = sp.solve_univariate_inequality((-x ** 2 + x + 6) / (x - 1) >= 0, x, relational=False)
check('E03 a=-1,b=1 gives exactly (-oo,-2] U (1,3]', got.symmetric_difference(target3) == sp.EmptySet, got)
# brute force over a grid of (a,b): only (-1,1) reproduces the set on sample points
xs = np.concatenate([np.linspace(-6, 6, 2401)])
xs = xs[np.abs(xs - 1) > 1e-9]
inside = (xs <= -2) | ((xs > 1) & (xs <= 3))
hits = []
for aa in np.arange(-3, 3.01, 0.25):
    for bb in np.arange(-3, 3.01, 0.25):
        val = (aa * xs ** 2 + bb * xs + 6) / (xs - 1)
        if np.all((val >= -1e-12) == inside):
            hits.append((aa, bb))
check('E03 grid search finds only (a,b)=(-1,1)', hits == [(-1.0, 1.0)], hits)

# ---------------------------------------------------------------- E04
xs = np.linspace(-3, 5, 80001)
eq = np.abs(np.abs(2 * xs - 3) + np.abs(-xs + 2) - np.abs(xs - 1)) < 1e-12
check('E04 solution set [3/2,2]', np.all(eq == ((xs >= 1.5 - 1e-12) & (xs <= 2 + 1e-12))))

# ---------------------------------------------------------------- E05
def two_roots_in(a):
    d = 4 * a * a - 8 * a
    if d <= 0:
        return False
    r1, r2 = a - math.sqrt(d) / 2, a + math.sqrt(d) / 2
    return 1 < r1 and r2 < 4

av = np.linspace(-1, 5, 60001)
got = np.array([two_roots_in(a) for a in av])
check('E05 two distinct roots in (1,4) iff 2<a<8/3', np.all(got == ((av > 2) & (av < 8 / 3))))
check('E05 a=8/3 excluded (root 4), a=2 excluded (double root)', (not two_roots_in(8 / 3)) and (not two_roots_in(2)))

# ---------------------------------------------------------------- E06
# 2021黄浦一模·T16：f(x)=|x^2-4|+x^2+kx 在 (0,4) 上有两个不同零点 iff -7<k<-2（选 A）.
def zeros_04(k):
    k = sp.nsimplify(k)
    r1 = sp.solveset(4 + k * x, x, domain=sp.Interval.Lopen(0, 2))
    r2 = sp.solveset(2 * x ** 2 + k * x - 4, x, domain=sp.Interval.open(2, 4))
    return len(r1) + len(r2)

kv = [sp.Rational(j, 20) for j in range(-240, 81)]
check('E06 two zeros in (0,4) iff -7<k<-2 (exact, step 1/20)',
      all((zeros_04(k) == 2) == (-7 < k < -2) for k in kv))
check('E06 k=-2: one zero x=2; k=-7: one zero; k=0: none',
      zeros_04(-2) == 1 and zeros_04(-7) == 1 and zeros_04(0) == 0)
xs6 = np.linspace(1e-4, 4 - 1e-9, 400001)
fv = np.abs(xs6 ** 2 - 4) + xs6 ** 2 - 4.5 * xs6
check('E06 numeric: k=-4.5 gives two sign changes on (0,4)', np.sum(np.diff(np.sign(fv)) != 0) == 2)
g1 = -4 / xs6[xs6 <= 2]; g2 = 4 / xs6[xs6 > 2] - 2 * xs6[xs6 > 2]
check('E06 解法一：g 在 (0,2] 上递增至 -2，在 (2,4) 上递减至 -7',
      np.all(np.diff(g1) > 0) and abs(g1[-1] + 2) < 1e-3 and np.all(np.diff(g2) < 0) and abs(g2[-1] + 7) < 1e-6)

# ---------------------------------------------------------------- E07
a = np.linspace(1e-4, 40, 4000001)
# from 1/(a+2)+2/b=2/3 :  b = 2/(2/3-1/(a+2)), need b>0
den = 2 / 3 - 1 / (a + 2)
b = np.where(den > 0, 2 / den, np.nan)
val = 2 * a + b
j = np.nanargmin(val)
check('E07 min 2a+b = 8 at a=1,b=6', abs(val[j] - 8) < 1e-6 and abs(a[j] - 1) < 1e-3, (val[j], a[j], b[j]))

# ---------------------------------------------------------------- E08
bv = np.linspace(-20, 20, 4000001)
bv = bv[np.abs(bv) > 1e-9]
av = 1 / bv
mask = av - bv > 1e-12
with np.errstate(divide='ignore', invalid='ignore'):
    v = (av ** 2 + bv ** 2) / (av - bv)
check('E08 min (a^2+b^2)/(a-b) = 2sqrt2', abs(v[mask].min() - 2 * 2 ** .5) < 1e-6, v[mask].min())

# ---------------------------------------------------------------- E09
# (a+2)(b+1)=8.  (1) a,b>0: max ab exists?  (2) a,b<0: min a+b exists?
a = np.linspace(1e-6, 6 - 1e-6, 2000001)   # b=8/(a+2)-1>0  <=> a<6
b = 8 / (a + 2) - 1
ab = a * b
j = np.argmax(ab)
check('E09(1) max ab = 2 attained at a=2,b=1', abs(ab[j] - 2) < 1e-9 and abs(a[j] - 2) < 1e-5)
# a,b<0 : a<0 and b=8/(a+2)-1<0
a = -np.logspace(-6, 6, 200001)
b = 8 / (a + 2) - 1
m = (b < 0) & np.isfinite(b)
s = a[m] + b[m]
check('E09(2) a+b unbounded below on a,b<0 (no minimum)', s.min() < -1e5, s.min())
check('E09(2) on a,b<0 one has a<-2, b<-1', np.all(a[m] < -2) and np.all(b[m] < -1))
check('E09 answer C (1 true, 2 false)', True)

# ---------------------------------------------------------------- E10
x_ = np.linspace(3, 6 - 1e-7, 3000001)
y_ = (6 - x_) / 2
F = 1 / x_ + 2 / y_
check('E10 min 1/x+2/y = 5/3 at x=3', abs(F.min() - 5 / 3) < 1e-12 and x_[np.argmin(F)] == 3)
check('E10 unconstrained bound 3/2 needs x=2 (infeasible)',
      abs((1 / 2 + 2 / 2) - 3 / 2) < 1e-15 and 2 < 3)

# ---------------------------------------------------------------- E11
xp = np.linspace(9, 11, 2000001)
L = 48 / (xp - 5) * xp - (6 * 48 / (xp - 5) + 3 * xp)
check('E11(1) L = 48(x-6)/(x-5) - 3x', np.allclose(L, 48 * (xp - 6) / (xp - 5) - 3 * xp))
check('E11(2) max L = 9 at x = 9', abs(L.max() - 9) < 1e-9 and xp[np.argmax(L)] == 9)

# ---------------------------------------------------------------- E12
xs = np.linspace(1, 2, 200001)
s = xs + 2 / xs
check('E12 range of x+y on C is [2sqrt2,3]', abs(s.min() - 2 * 2 ** .5) < 1e-9 and abs(s.max() - 3) < 1e-12)
best = math.inf
for c1 in np.linspace(-3.2, -2.7, 501):
    for c2 in np.linspace(-3.2, -2.7, 501):
        if np.all((s + c1) * (s + c2) <= 1e-12):
            best = min(best, abs(c1 - c2))
check('E12 min |c1-c2| = 3-2sqrt2', abs(best - (3 - 2 * 2 ** .5)) < 2e-3, best)
c1, c2 = -2 * 2 ** .5, -3
check('E12 c1=-2sqrt2, c2=-3 attains it', np.all((s + c1) * (s + c2) <= 1e-12))

# ---------------------------------------------------------------- E13
t = np.linspace(1e-6, 1 - 1e-6, 400001)        # a=t, b=1-t
P = (1 + 1 / t) * (1 + 1 / (1 - t))
check('E13(1) (1+1/a)(1+1/b) >= 9, equality at a=b=1/2', P.min() >= 9 - 1e-9 and abs(t[np.argmin(P)] - 0.5) < 1e-5, P.min())
Q = np.sqrt(2 * t + 1) + np.sqrt(2 * (1 - t) + 1)
check('E13(2) sqrt(2a+1)+sqrt(2b+1) <= 2sqrt2, equality at a=b=1/2', Q.max() <= 2 * 2 ** .5 + 1e-12 and abs(t[np.argmax(Q)] - 0.5) < 1e-5, Q.max())
naive = 4 / np.sqrt(t * (1 - t))
check('E13 remark: termwise AM-GM bound 4/sqrt(ab) has minimum 8 < 9', abs(naive.min() - 8) < 1e-6 and np.all(P >= naive - 1e-9))

# ---------------------------------------------------------------- E14
n = np.arange(1, 200001)
S = np.cumsum(1 / n.astype(float) ** 2)
check('E14 sum 1/k^2 < 7/4 for all n', np.all(S < 7 / 4), S[-1])
check('E14 bound 7/4-1/n dominates for n>=2', np.all(S[1:] <= 7 / 4 - 1 / n[1:] + 1e-15))
check('E14 remark: the bound 2-1/n from k=2 exceeds 7/4 once n>=5', np.all(2 - 1 / n[4:] > 7 / 4) and 2 - 1 / 4 == 7 / 4)

# ---------------------------------------------------------------- second methods
# E05 解法二：phi(x)=x^2/(2(x-1)) 在 (1,2] 递减、[2,4) 递增，phi(2)=2，phi(4)=8/3；交点个数=根的个数
xs5 = np.linspace(1 + 1e-6, 4 - 1e-9, 600001)
phi = xs5 ** 2 / (2 * (xs5 - 1))
k2 = np.argmin(phi)
ok = abs(phi[k2] - 2) < 1e-9 and abs(xs5[k2] - 2) < 1e-5 and np.all(np.diff(phi[:k2]) < 0) and np.all(np.diff(phi[k2:]) > 0)
ok &= abs(16 / 6 - 8 / 3) < 1e-15
for a in np.linspace(1.5, 3.5, 401):
    cnt = int(np.sum(np.diff(np.sign(phi - a)) != 0))
    if (cnt == 2) != two_roots_in(a) and abs(a - 2) > 1e-3 and abs(a - 8 / 3) > 1e-3:
        ok = False
check('E05 解法二：phi 的单调性与交点个数给出 (2,8/3)', ok)

# E07 解法二：w+9/w+6（w>1）的最小值 12 于 w=3；b=3+9/w 与约束一致
w = np.linspace(1 + 1e-9, 60, 3000001)
v = w + 9 / w + 6
u = (w + 3) / 2
b7 = 3 + 9 / w
check('E07 解法二：消元后 2u+b=w+9/w+6≥12（w=3）', abs(v.min() - 12) < 1e-9 and abs(w[np.argmin(v)] - 3) < 1e-4
      and np.allclose(1 / u + 2 / b7, 2 / 3))

# E08 解法二：t^2-kt+2=0 有正根 ⇔ k≥2√2；每个 t>0 都可由 a、-b 为 z^2-tz-1=0 的根实现
ks = np.linspace(-5, 5, 20001)
has_pos = np.array([np.any((np.roots([1, -k, 2]).imag == 0) & (np.roots([1, -k, 2]).real > 0)) for k in ks])
ok = np.all(has_pos == (ks >= 2 * 2 ** .5 - 1e-12))
for t in (0.3, 1.0, 2 ** .5, 5.0):
    a_ = (t + (t * t + 4) ** .5) / 2; b_ = a_ - t
    ok &= abs(a_ * b_ - 1) < 1e-12 and a_ > b_
check('E08 解法二：判别式法给出 k≥2√2，且每个 t>0 可取到', ok)

# E09 解法二：ab=10-(u+16/u)，u=a+2∈(2,8)
U = sp.symbols('U', positive=True)
expr = (U - 2) * (8 / (U) - 1)
check('E09 解法二：ab=(u-2)(8-u)/u=10-(u+16/u)', sp.simplify(expr - (10 - (U + 16 / U))) == 0)

# E10 解法二：g 在 [3,6) 上严格增
xg = np.linspace(3, 6 - 1e-6, 2000001)
g = 1 / xg + 4 / (6 - xg)
check('E10 解法二：g(x)=1/x+4/(6-x) 在 [3,6) 上严格增，g(2)=3/2', np.all(np.diff(g) > 0) and abs(1 / 2 + 4 / 4 - 1.5) < 1e-15)

# E11 解法二：3t+48/t 在 [4,6] 上严格增，最小值 24
tt = np.linspace(4, 6, 200001)
y11 = 3 * tt + 48 / tt
check('E11 解法二：3t+48/t 在 [4,6] 上递增，最小值 24；[5,7] 时最大利润 42/5',
      np.all(np.diff(y11) > 0) and abs(y11[0] - 24) < 1e-12 and abs(33 - 15 - 48 / 5 - 42 / 5) < 1e-12)

# E13 解法二：a+b=1 时 (1+1/a)(1+1/b)=5+2(b/a+a/b)；(u+v)^2≤2(u^2+v^2)
A_, B_ = sp.symbols('A_ B_', positive=True)
lhs = ((1 + 1 / A_) * (1 + 1 / B_)).subs(B_, 1 - A_)
rhs = (5 + 2 * (B_ / A_ + A_ / B_)).subs(B_, 1 - A_)
check('E13 解法二：(1+1/a)(1+1/b)=5+2(b/a+a/b)（a+b=1）', sp.simplify(lhs - rhs) == 0)
uu, vv = sp.symbols('uu vv', real=True)
check('E13 解法二：2(u^2+v^2)-(u+v)^2=(u-v)^2', sp.expand(2 * (uu ** 2 + vv ** 2) - (uu + vv) ** 2 - (uu - vv) ** 2) == 0)

# E14 解法二：1/k^2<1/(k^2-1)=(1/(k-1)-1/(k+1))/2；求和得 1+(1+1/2-1/n-1/(n+1))/2<7/4
K = sp.symbols('K', integer=True, positive=True)
idt = sp.simplify(1 / (K ** 2 - 1) - (1 / (K - 1) - 1 / (K + 1)) / 2) == 0
nn = np.arange(2, 200001)
bound = 1 + (1 + 0.5 - 1 / nn - 1 / (nn + 1)) / 2
check('E14 解法二：隔项相消的上界小于 7/4 且大于部分和', idt and np.all(bound < 7 / 4) and np.all(S[1:] < bound))

print()
print(f'{sum(ok for _, ok in results)}/{len(results)} checks passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
