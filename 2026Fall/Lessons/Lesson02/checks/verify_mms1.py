#!/usr/bin/env python3
"""Independent checks for Lesson02 MMS1 (不等式与最值：边界、构造与证明).

Every check recomputes the answer from the problem statement (brute force,
dense sampling, numerical optimisation or exact arithmetic) and compares it
with the value printed in mms1-content.tex.  Run:  python3 verify_mms1.py
"""
from fractions import Fraction
import math
import itertools
import numpy as np


def refine_min(f, box, n=41, rounds=40):
    """Minimise f over a box by repeated grid refinement (no SciPy).
    box: list of (lo, hi). Returns (best value, best point)."""
    box = [list(b) for b in box]
    outer = [tuple(b) for b in box]
    best = (math.inf, None)
    for _ in range(rounds):
        axes = [np.linspace(lo, hi, n) for lo, hi in box]
        for pt in itertools.product(*axes):
            v = f(pt)
            if v < best[0]:
                best = (v, pt)
        box = [[max(o[0], p - (hi - lo) / 8), min(o[1], p + (hi - lo) / 8)]
               for p, (lo, hi), o in zip(best[1], box, outer)]
    return best


def golden_min(f, lo, hi, it=200):
    g = (5 ** .5 - 1) / 2
    a, b = lo, hi
    c, d = b - g * (b - a), a + g * (b - a)
    for _ in range(it):
        if f(c) < f(d):
            b, d = d, c
            c = b - g * (b - a)
        else:
            a, c = c, d
            d = a + g * (b - a)
    x = (a + b) / 2
    return f(x), x

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS' if ok else 'FAIL'), name, detail)


# ---------------------------------------------------------------- E01
# No integer x with (kx-k^2-1)(x-2)<0  <=>  k in [(3-sqrt5)/2,(3+sqrt5)/2].
def no_integer_solution(k):
    xs = np.arange(-60, 61)
    return not np.any((k * xs - k * k - 1) * (xs - 2) < 0)

lo, hi = (3 - 5 ** .5) / 2, (3 + 5 ** .5) / 2
ks = np.linspace(-5, 5, 20001)
good = np.array([no_integer_solution(k) for k in ks])
pred = (ks >= lo - 1e-12) & (ks <= hi + 1e-12)
check('E01 grid agrees with [(3-sqrt5)/2,(3+sqrt5)/2]', np.all(good == pred))
import sympy as sp
def no_int_exact(k):
    return all(sp.simplify((k * x - k ** 2 - 1) * (x - 2)) >= 0 for x in range(-30, 31))
klo, khi = (3 - sp.sqrt(5)) / 2, (3 + sp.sqrt(5)) / 2
check('E01 endpoints included (exact), outside excluded',
      no_int_exact(klo) and no_int_exact(khi)
      and not no_integer_solution(lo - 1e-6) and not no_integer_solution(hi + 1e-6))

# ---------------------------------------------------------------- E02
def roots_ok(a, b, c, distinct):
    d = b * b - 4 * a * c
    if d < 0 or (distinct and d == 0):
        return False
    r1 = (-b - math.sqrt(d)) / (2 * a)
    r2 = (-b + math.sqrt(d)) / (2 * a)
    return abs(r1) < 1 and abs(r2) < 1

best = {}
for distinct in (False, True):
    sols = [(a + b + c, a, b, c) for a in range(1, 40) for b in range(1, 40)
            for c in range(1, 40) if roots_ok(a, b, c, distinct)]
    best[distinct] = min(sols)
check('E02(1) min a+b+c = 9 at (4,4,1)', best[False] == (9, 4, 4, 1), best[False])
check('E02(2) min a+b+c = 11 at (5,5,1)', best[True] == (11, 5, 5, 1), best[True])

# ---------------------------------------------------------------- E03
# f(x)=x+b/x+c has a zero in [1,+inf): minimise b^2+c^2.
# Parametrise by the zero x0>=1 and c; b=-x0^2-c*x0.
def obj(v):
    x0, c = v
    b = -x0 * x0 - c * x0
    return b * b + c * c
m, pt = refine_min(obj, [(1, 6), (-6, 6)], n=31, rounds=30)
check('E03 min b^2+c^2 = 1/2', abs(m - .5) < 1e-7, m)
b, c = -.5, -.5
check('E03 (b,c)=(-1/2,-1/2) gives f(1)=0', abs(1 + b / 1 + c) < 1e-15)
# every value >= 1/2 is attained along b+c+1=0 (continuity): sample large value
b, c = -1 - 10.0, 10.0
check('E03 large values attained', 1 + b + c == 0 and b * b + c * c > 100)

# ---------------------------------------------------------------- E04
xs = np.linspace(1, 2, 2001)
def e04_holds(a):
    return np.all(np.abs(np.abs(xs ** 2 - a) + np.abs(xs + a) - np.abs(xs ** 2 + xs)) < 1e-12)
avals = np.linspace(-3, 3, 6001)
ok = np.array([e04_holds(a) for a in avals])
check('E04 identity holds exactly for a in [-1,1]',
      np.all(ok == ((avals >= -1 - 1e-12) & (avals <= 1 + 1e-12))))

# ---------------------------------------------------------------- E05
# |ax+b|<=1 on [0,1]; minimise (2a+1)(2b+1).  Feasibility tested on a fine x-grid.
xg = np.linspace(0, 1, 401)
A, B = np.meshgrid(np.linspace(-3, 3, 601), np.linspace(-2, 2, 401))
feas = np.ones_like(A, dtype=bool)
for x in xg:
    feas &= np.abs(A * x + B) <= 1 + 1e-12
vals = np.where(feas, (2 * A + 1) * (2 * B + 1), np.inf)
i = np.unravel_index(np.argmin(vals), vals.shape)
check('E05 min (2a+1)(2b+1) = -9 at (a,b)=(-2,1)',
      abs(vals[i] + 9) < 1e-9 and abs(A[i] + 2) < 1e-9 and abs(B[i] - 1) < 1e-9,
      (vals[i], A[i], B[i]))

# ---------------------------------------------------------------- E06
def min_over_b_max(a, t):
    x = np.linspace(t, t + 1, 4001)
    g = np.log2(x) + a * x
    # max_x |g+b| is convex in b; minimise numerically
    val, _ = golden_min(lambda b: np.max(np.abs(g + b)), -50, 50)
    return val

okE6 = True
for a in (0.3, 1.0, 2.7):
    for t in (0.1, 0.2, 0.3, 1 / 3, 0.34, 0.5, 1.0):
        lhs = min_over_b_max(a, t)
        holds = lhs >= a / 2 + 1 - 1e-7
        okE6 &= (holds == (t <= 1 / 3 + 1e-12))
check('E06 condition holds iff t<=1/3 (so t_max=1/3)', okE6)

# ---------------------------------------------------------------- E07
# Exists a with |2x-1|+|x^2-a|<=4 on [0,m]: largest m (choices 1, 3/2, 2, 5/2).
def e07_feasible(mm):
    xs = np.linspace(0, mm, 4001)
    base = np.abs(2 * xs - 1)
    # feasible a must satisfy |x^2-a| <= 4-|2x-1| for all x: intersect intervals
    lo = np.max(xs ** 2 - (4 - base))
    hi = np.min(xs ** 2 + (4 - base))
    return lo <= hi + 1e-12

ms = np.linspace(0.05, 3, 2951)
feas = np.array([e07_feasible(mm) for mm in ms])
mmax = ms[feas].max()
check('E07 largest feasible m = 2 (choice C)', abs(mmax - 2) < 2e-3 and not e07_feasible(2.01), mmax)
xs = np.linspace(0, 2, 200001)
hv = np.abs(2 * xs - 1) + np.abs(xs ** 2 - 3)
check('E07 a=3 works on [0,2], max h = 4 at x=0 and x=2',
      hv.max() <= 4 + 1e-12 and abs(hv[0] - 4) < 1e-12 and abs(hv[-1] - 4) < 1e-12)
check('E07 choice values: only 2 among {1,3/2,2,5/2} is the maximum',
      e07_feasible(1) and e07_feasible(1.5) and e07_feasible(2) and not e07_feasible(2.5))

# ---------------------------------------------------------------- E08
mvals = np.linspace(1e-4, 8 - 1e-4, 400001)
F = (mvals + 1 / mvals) * ((8 - mvals) + 1 / (8 - mvals))
check('E08 min = 2sqrt65-2', abs(F.min() - (2 * 65 ** .5 - 2)) < 1e-6, F.min())
check('E08 unbounded above', F.max() > 1e3)
a0, b0 = 4040.0, 4042.0  # 2020/a+2021/b = 1/2+1/2
check('E08 constraint admits positive a,b with 2021a+2020b=ab', abs(2021 * a0 + 2020 * b0 - a0 * b0) < 1e-6)

# ---------------------------------------------------------------- E09
vals = []
for a in np.linspace(-2.5, 2.5, 50001):
    d = a * a - 4 * (a * a - 3)
    if d >= 0:
        bb = (-a + d ** .5) / 2
        cc = -a - bb
        assert abs(a * a - bb * cc - 3) < 1e-9
        vals.append(a * bb * cc)
check('E09 range of abc is [-2,2]', abs(min(vals) + 2) < 1e-9 and abs(max(vals) - 2) < 1e-9,
      (min(vals), max(vals)))

# ---------------------------------------------------------------- E10
a = np.linspace(1e-6, 2 - 1e-6, 2000001)
b = 3 - 1.5 * a
L = b + np.sqrt(a * a + b * b - 2 * b + 1)
j = np.argmin(L)
check('E10 min = 29/13 at (24/13,3/13)', abs(L[j] - 29 / 13) < 1e-9 and abs(a[j] - 24 / 13) < 1e-5,
      (L[j], a[j], b[j]))

# ---------------------------------------------------------------- E11
th = np.linspace(1e-6, math.pi / 2 - 1e-6, 2000001)
x, y = np.cos(th), np.sin(th)
G = (1 / x + 1 / y + 1) * (x + y + 1)
check('E11 inf of (sum 1/a)(sum a) = 5+3sqrt2 (attained at a1=a2)',
      abs(G.min() - (5 + 3 * 2 ** .5)) < 1e-9 and abs(th[np.argmin(G)] - math.pi / 4) < 1e-5, G.min())

# ---------------------------------------------------------------- E12
xg = np.concatenate([np.linspace(-60, 1, 300001), np.linspace(1 + 1e-9, 60, 300001)])
fx = np.where(xg <= 1, xg ** 2 - xg + 3, xg + 2 / xg)
def e13_ok(a):
    return np.all(fx - np.abs(xg / 2 + a) >= -1e-9)
check('E12 a=2 and a=-47/16 admissible', e13_ok(2) and e13_ok(-47 / 16))
check('E12 slightly outside fails', (not e13_ok(2 + 1e-4)) and (not e13_ok(-47 / 16 - 1e-4)))
check('E12 interior sample admissible', all(e13_ok(a) for a in np.linspace(-47 / 16, 2, 50)))

# ---------------------------------------------------------------- E13
# a,b>0, a^3+b^3=16.  Parametrise by b in (0, 16^(1/3)), a=(16-b^3)^(1/3).
c16 = 16 ** (1 / 3)
bs = np.concatenate([np.logspace(-8, -1, 400), np.linspace(0.1, c16 - 1e-9, 20000)])
as_ = np.cbrt(16 - bs ** 3)
prod = (as_ + bs) * (as_ ** 5 + bs ** 5)
check('E13(1) (a+b)(a^5+b^5) >= 256, min attained at a=b=2',
      prod.min() >= 256 - 1e-6 and abs((2 + 2) * (2 ** 5 + 2 ** 5) - 256) == 0, prod.min())
ssum = as_ + bs
check('E13(2) a+b <= 4, equality at a=b=2', ssum.max() <= 4 + 1e-12 and abs(ssum.max() - 4) < 1e-6, ssum.max())
check('E13(3) inf(a+b) = 16^(1/3) = 2*2^(1/3), not attained',
      ssum.min() > c16 and ssum.min() - c16 < 1e-7 and abs(c16 - 2 * 2 ** (1 / 3)) < 1e-12, ssum.min())
# the construction in the solution: for m'>c16, b=min(1,(m'-c16)/2) gives a+b<m'
okc = True
for mp in [c16 + 1e-3, c16 + 0.1, c16 + 0.5, 3.0, 4.0]:
    bb = min(1.0, (mp - c16) / 2)
    aa = np.cbrt(16 - bb ** 3)
    okc &= aa > 0 and abs(aa ** 3 + bb ** 3 - 16) < 1e-9 and aa + bb < mp
check('E13(3) every m\'>2*2^(1/3) has a counterexample (construction in the solution)', okc)

# ---------------------------------------------------------------- E14
n = np.arange(1, 200001)
Sroot = np.cumsum(1 / np.sqrt(n))
lower = 2 * np.sqrt(n + 1) - 2
upper = 2 * np.sqrt(n) - 1
check('E14(1) 2sqrt(n+1)-2 < S_n <= 2sqrt n-1, equality only n=1',
      np.all(Sroot > lower) and np.all(Sroot[1:] < upper[1:]) and abs(Sroot[0] - upper[0]) < 1e-15)
Ssq = np.cumsum(1 / n.astype(float) ** 2)
check('E14(2) sum 1/k^2 < 5/3 for all n', np.all(Ssq < 5 / 3), Ssq[-1])
check('E14(2) telescoping bound 1+2(1/3-1/(2n+1)) dominates',
      np.all(Ssq[1:] < 1 + 2 * (1 / 3 - 1 / (2 * n[1:] + 1))))

# ---------------------------------------------------------------- second methods
# E01 解法二：x=3 的必要条件与充分性
kk = np.linspace(-5, 5, 20001)
nec = 3 * kk - kk ** 2 - 1 >= 0
check('E01 解法二：x=3 处的必要条件 k^2-3k+1<=0 与答案一致', np.all(nec == pred))
okE1 = True
for k in np.linspace(lo, hi, 2001)[1:-1]:   # 端点已在 E01 中精确检验
    r = k + 1 / k
    okE1 &= (2 - 1e-12 <= r <= 3 + 1e-12) and no_integer_solution(k)
check('E01 解法二：k 在范围内时 2<=r<=3 且无整数解', okE1)

# E02 解法二：c·f(-1)=a^2·(-x1)(1+x1)(-x2)(1+x2) <= a^2/16
okE2 = True
for a in range(1, 30):
    for b in range(1, 40):
        for c in range(1, 30):
            if roots_ok(a, b, c, False):
                d = b * b - 4 * a * c
                x1 = (-b - math.sqrt(d)) / (2 * a); x2 = (-b + math.sqrt(d)) / (2 * a)
                lhs = c * (a - b + c)
                okE2 &= abs(lhs - a * a * (-x1) * (1 + x1) * (-x2) * (1 + x2)) < 1e-6 and lhs <= a * a / 16 + 1e-9
                okE2 &= a >= 4 and (d == 0 or a >= 5)
check('E02 解法二：c·f(-1)<=a^2/16，故 a>=4，两根不等时 a>=5', okE2)

# E03 解法一：根的分布给出的区域 {b+c+1<=0} ∪ {b+c+1>0, c<-2, c^2>=4b} 与“在 [1,+∞) 上有零点”一致，
# 且区域上 b^2+c^2 的最小值为 1/2
def has_zero(b, c):
    d = c * c - 4 * b
    if d < 0:
        return False
    return (-c + math.sqrt(d)) / 2 >= 1 - 1e-12
okE3 = True; mn = math.inf
for b in np.linspace(-6, 6, 241):
    for c in np.linspace(-6, 6, 241):
        reg = (b + c + 1 <= 1e-12) or (b + c + 1 > 0 and c < -2 and c * c >= 4 * b)
        okE3 &= (reg == has_zero(b, c))
        if reg:
            mn = min(mn, b * b + c * c)
check('E03 解法一：根的分布区域与有零点等价，区域上 b^2+c^2 的最小值 1/2', okE3 and abs(mn - .5) < 1e-9, mn)

# E04 解法二：|a-p|+|a-q|=|p-q| ⇔ a 在 p、q 之间
okE4 = True
for x in np.linspace(1, 2, 41):
    for a in np.linspace(-3, 5, 801):
        eq = abs(abs(a - x * x) + abs(a + x) - abs(x * x + x)) < 1e-12
        okE4 &= (eq == (-x - 1e-12 <= a <= x * x + 1e-12))
check('E04 解法二：等式成立 ⇔ -x<=a<=x^2', okE4)

# E05 解法二：p,q∈[-1,1] 上 (2q-2p+1)(2p+1) 的最小值 -9 于 (p,q)=(1,-1)；2p+1<0 时最小值 -5
P, Q = np.meshgrid(np.linspace(-1, 1, 801), np.linspace(-1, 1, 801))
G = (2 * Q - 2 * P + 1) * (2 * P + 1)
i = np.unravel_index(np.argmin(G), G.shape)
neg = G[2 * P + 1 < 0]
check('E05 解法二：最小值 -9 于 p=1,q=-1；2p+1<0 部分最小值 -5',
      abs(G[i] + 9) < 1e-9 and abs(P[i] - 1) < 1e-9 and abs(Q[i] + 1) < 1e-9 and abs(neg.min() + 5) < 1e-9)

# E07 解法二：max L <= min U ⇔ m<=2；min U=3；m=2 时 max L=3
def LU(mm):
    xs = np.linspace(0, mm, 20001)
    L = xs ** 2 + np.abs(2 * xs - 1) - 4
    U = xs ** 2 - np.abs(2 * xs - 1) + 4
    return L.max(), U.min()
okE7 = all((LU(mm)[0] <= LU(mm)[1] + 1e-9) == (mm <= 2 + 1e-12) for mm in np.linspace(.1, 3, 291))
okE7 &= abs(LU(2)[0] - 3) < 1e-9 and abs(LU(2)[1] - 3) < 1e-9
check('E07 解法二：L 的最大值不超过 U 的最小值 ⇔ m<=2，且 m=2 时 a=3 唯一', okE7)

# E09 解法二：a=2cosθ 时 a^3-3a=2cos3θ
th = np.linspace(0, math.pi, 100001)
aa = 2 * np.cos(th)
check('E09 解法二：a^3-3a=2cos3θ，值域 [-2,2]',
      np.max(np.abs(aa ** 3 - 3 * aa - 2 * np.cos(3 * th))) < 1e-12 and abs((aa ** 3 - 3 * aa).min() + 2) < 1e-9
      and abs((aa ** 3 - 3 * aa).max() - 2) < 1e-9)

# E10 解法二：13·sqrt(a^2+(b-1)^2) >= 12a+5(1-b)，下界恒为 29/13，等号于 (24/13,3/13)
av = np.linspace(1e-6, 2 - 1e-6, 200001)
bv = 3 - 1.5 * av
lowb = bv + (12 * av + 5 - 5 * bv) / 13
check('E10 解法二：数量积下界恒等于 29/13，等号于 (24/13,3/13)',
      np.max(np.abs(lowb - 29 / 13)) < 1e-12
      and np.all(13 * np.sqrt(av ** 2 + (bv - 1) ** 2) >= 12 * av + 5 * (1 - bv) - 1e-12)
      and abs(13 * math.hypot(24 / 13, 3 / 13 - 1) - (12 * 24 / 13 + 5 * (1 - 3 / 13))) < 1e-12)

# E11 解法二：四个不等式在弧上成立，等号同时于 x=y=√2/2
th = np.linspace(1e-4, math.pi / 2 - 1e-4, 200001)
x, y = np.cos(th), np.sin(th)
i1 = x / y + y / x >= 2 - 1e-12
i2 = x + 1 / (2 * x) >= 2 ** .5 - 1e-12
i3 = y + 1 / (2 * y) >= 2 ** .5 - 1e-12
i4 = (1 / (2 * x) + 1 / (2 * y) >= 1 / np.sqrt(x * y) - 1e-12) & (1 / np.sqrt(x * y) >= 2 ** .5 - 1e-12)
Fx = (1 / x + 1 / y + 1) * (x + y + 1)
expand = 3 + (x / y + y / x) + (x + y) + (1 / x + 1 / y)
s2 = 2 ** .5 / 2
check('E11 解法二：展开式与四个基本不等式成立，等号同时于 x=y=√2/2',
      np.all(i1 & i2 & i3 & i4) and np.max(np.abs(Fx - expand)) < 1e-9
      and abs(s2 + 1 / (2 * s2) - 2 ** .5) < 1e-12 and abs(1 / s2 - 2 ** .5) < 1e-12)

# E13 解法二：(a+b)(a^5+b^5)>=(a^3+b^3)^2（数量积不等式）；(a+b)^3<=16+3/4(a+b)^3
okE13 = np.all(prod >= (as_ ** 3 + bs ** 3) ** 2 - 1e-6) and np.all(as_ * bs <= ((as_ + bs) / 2) ** 2 + 1e-12)
check('E13 解法二：数量积不等式与 ab<=((a+b)/2)^2 的放缩', okE13)

# E14 解法二：1/k^2<1/(k^2-1)，保留前两项后的上界 5/4+(1/2)(1/2+1/3-1/n-1/(n+1)) 在 n>=3 时控制 T_n 且小于 5/3
nn = n[2:]
bound = 5 / 4 + .5 * (1 / 2 + 1 / 3 - 1 / nn - 1 / (nn + 1))
check('E14(2) 解法二：隔项裂项的上界控制 T_n 且小于 5/3', np.all(Ssq[2:] < bound) and np.all(bound < 5 / 3))

print()
print(f'{sum(ok for _, ok in results)}/{len(results)} checks passed')
raise SystemExit(0 if all(ok for _, ok in results) else 1)
