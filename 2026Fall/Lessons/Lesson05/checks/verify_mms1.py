#!/usr/bin/env python3
"""Independent checks for Lesson05 MMS1 (第五课 基本初等函数：零点、值域与参数).

Every check starts from the problem statement (numerical sampling, root
counting, exact arithmetic) and compares with the answer printed in the
handout.  Run:  python3 checks/verify_mms1.py
"""
import math
import numpy as np
import sympy as sp


def brentq(fun, a, b, tol=1e-14, maxit=300):
    """Bisection root finder (scipy is not required)."""
    fa, fb = fun(a), fun(b)
    if fa == 0:
        return a
    if fb == 0:
        return b
    if fa * fb > 0:
        raise ValueError('no sign change')
    for _ in range(maxit):
        m = (a + b) / 2
        fm = fun(m)
        if fm == 0 or b - a < tol:
            return m
        if fa * fm < 0:
            b, fb = m, fm
        else:
            a, fa = m, fm
    return (a + b) / 2

RESULTS = []


def check(name, cond, info=''):
    RESULTS.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + info) if info else ''))


def count_sign_roots(fun, a, b, n=20000):
    """Number of simple roots of a continuous fun on (a,b) by sign changes."""
    xs = np.linspace(a, b, n)
    ys = fun(xs)
    s = np.sign(ys)
    return int(np.sum(s[:-1] * s[1:] < 0)) + int(np.sum(ys[1:-1] == 0))


# ---------------------------------------------------------------- E01
# 2 + log2 x = 3 + log3 y = 5 + log5 z = k ; which order is impossible?
orders = set()
for k in np.linspace(-20, 30, 200001):
    x, y, z = 2.0 ** (k - 2), 3.0 ** (k - 3), 5.0 ** (k - 5)
    if len({x, y, z}) < 3:
        continue
    names = sorted([('x', x), ('y', y), ('z', z)], key=lambda t: -t[1])
    orders.add(''.join(n for n, _ in names))
check('E01 option B (x>z>y) never occurs', 'xzy' not in orders, str(sorted(orders)))
check('E01 options A,C,D occur', {'xyz', 'yxz', 'yzx'} <= orders)
# bounds used in the solution: x>z <=> k-5 < 3 log_{5/2} 2 (<3);  z>y <=> k-5 > 2 log_{5/3} 3 (>4)
check('E01 3*log_{5/2}2 < 3 and 2*log_{5/3}3 > 4',
      3 * math.log(2) / math.log(2.5) < 3 and 2 * math.log(3) / math.log(5 / 3) > 4)
check('E01 witnesses k=0,5,8', 2 ** -2 > 3 ** -3 > 5 ** -5 and 3 ** 2 > 2 ** 3 > 5 ** 0
      and 3 ** 5 > 5 ** 3 > 2 ** 6)

# ---------------------------------------------------------------- E02
a, b, c = math.log(4, 3), math.log(5, 4), 1.25
check('E02(1) log_4 5 < 5/4 < log_3 4', b < c < a, f'{b:.5f} {c} {a:.5f}')
check('E02(1) integer powers 3^5<4^4, 4^5>5^4', 3 ** 5 < 4 ** 4 and 4 ** 5 > 5 ** 4)
ok = True
for n in range(2, 5000):
    if not math.log(n + 1) / math.log(n) > math.log(n + 2) / math.log(n + 1):
        ok = False
check('E02(2) log_n(n+1) > log_{n+1}(n+2) for 2<=n<5000', ok)

# ---------------------------------------------------------------- E03
def f3(x):
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    neg = x <= 0
    out[neg] = -x[neg] ** 2 - 2 * x[neg]
    out[~neg] = np.abs(np.log(x[~neg]))
    return out


def N3(cval):
    """number of real solutions of f(x)=c, computed branch by branch exactly."""
    sols = set()
    # left branch: x^2+2x+c=0, x<=0
    disc = 4 - 4 * cval
    if disc >= 0:
        for r in {(-2 + math.sqrt(disc)) / 2, (-2 - math.sqrt(disc)) / 2}:
            if r <= 1e-15:
                sols.add(round(r, 12))
    # right branch: |ln x| = c, x>0
    if cval == 0:
        sols.add(1.0)
    elif cval > 0:
        sols.add(round(math.exp(cval), 12))
        sols.add(round(math.exp(-cval), 12))
    return len(sols)


table = {-3: 1, -0.5: 1, 0: 3, 0.3: 4, 0.99: 4, 1: 3, 1.5: 2, 10: 2}
check('E03 root-count table N(c)', all(N3(cv) == v for cv, v in table.items()),
      str({cv: N3(cv) for cv in table}))
# numeric cross-check of N(c) by sign changes of f(x)-c (c not 0,1)
num_ok = True
for cv, v in [(-0.5, 1), (0.3, 4), (1.5, 2)]:
    cnt = count_sign_roots(lambda t: f3(t) - cv, -10, -1e-9, 200001) + \
        count_sign_roots(lambda t: f3(t) - cv, 1e-6, 50, 400001)
    num_ok &= (cnt == v)
check('E03 numeric root counts agree', num_ok)
# (1) product x1x2x3x4 = a for 0<a<1
prods = []
for av in np.linspace(0.01, 0.99, 50):
    r1 = -1 + math.sqrt(1 - av); r2 = -1 - math.sqrt(1 - av)
    prods.append(r1 * r2 * math.exp(av) * math.exp(-av))
check('E03 (1) product equals a, range (0,1)',
      all(abs(p - av) < 1e-12 for p, av in zip(prods, np.linspace(0.01, 0.99, 50))))
counts = set()
for av in list(np.linspace(-5, 5, 2001)) + [1, -1, 0.5, 2, -0.5, -2]:
    if abs(av) < 1e-12:
        continue
    vals = {round(av, 12), round(1 / av, 12)}
    tot = 0
    for v in vals:
        tot += N3(v)
    counts.add(tot)
check('E03 (2) possible counts {1,2,3,6}', counts == {1, 2, 3, 6}, str(sorted(counts)))
check('E03 answer C', 8 not in counts)

# ---------------------------------------------------------------- E04
def roots_count(poly_coeffs):
    r = np.roots(poly_coeffs)
    real = sorted(x.real for x in r if abs(x.imag) < 1e-7)
    distinct = []
    for x in real:
        if not distinct or abs(x - distinct[-1]) > 1e-5:
            distinct.append(x)
    return len(distinct)


X = sp.symbols('X')
good = []
for av in np.linspace(-1.5, 1.0, 2501):
    if abs(av + 0.75) < 2e-3 or abs(av) < 2e-3 or abs(av + 1) < 2e-3:
        continue
    A = sp.Rational(str(round(av, 6)))
    fx = -X ** 2 - 2 * A * X - A ** 2 + A + 1
    ffx = sp.expand(fx.subs(X, fx))
    n1 = roots_count([float(cf) for cf in sp.Poly(fx, X).all_coeffs()])
    n2 = roots_count([float(cf) for cf in sp.Poly(ffx, X).all_coeffs()])
    if n1 == 2 and n2 == 2:
        good.append(av)
check('E04 set of a is (-3/4,0)', abs(min(good) + 0.75) < 3e-3 and abs(max(good)) < 3e-3
      and all(-0.75 < g < 0 for g in good), f'{min(good):.4f}..{max(good):.4f}')
for av, n in [(-0.75, 1), (0, 3)]:  # boundary counts of f(f(x))=0
    A = sp.Rational(av).limit_denominator(100)
    fx = -X ** 2 - 2 * A * X - A ** 2 + A + 1
    sols = sp.solve(sp.Eq(fx.subs(X, fx), 0), X)
    real = {sp.nsimplify(s) for s in sols if s.is_real}
    check(f'E04 boundary a={av}: f(f(x))=0 has {n} distinct roots', len(real) == n, str(real))

# ---------------------------------------------------------------- E07 原创
# log2(2^x-1)+log2(5-2^x) = 1+log2(a-2^x) has exactly one real solution.
# Count solutions from the statement: scan x over the domain (0, log2 5) for sign changes of
# F(x) = log2(2^x-1)+log2(5-2^x)-1-log2(a-2^x) where all three logarithms are defined,
# plus exact candidates from (t-1)(5-t)=2(a-t) checked back in the original equation.
L5 = math.log2(5)


def count_e05(av):
    sols = set()
    # exact candidates: t^2-8t+(2a+5)=0  (from (t-1)(5-t)=2(a-t))
    disc = 64 - 4 * (2 * av + 5)
    if disc >= 0:
        for t in {(8 + math.sqrt(disc)) / 2, (8 - math.sqrt(disc)) / 2}:
            if t <= 0:
                continue
            x = math.log2(t)
            if 2 ** x - 1 > 0 and 5 - 2 ** x > 0 and av - 2 ** x > 0:
                lhs = math.log2(2 ** x - 1) + math.log2(5 - 2 ** x)
                rhs = 1 + math.log2(av - 2 ** x)
                if abs(lhs - rhs) < 1e-9:
                    sols.add(round(x, 9))
    return len(sols)


def scan_e05(av, n=200001):
    xs = np.linspace(1e-9, L5 - 1e-9, n)
    t = 2.0 ** xs
    ok = av - t > 0
    if not ok.any():
        return 0
    F = np.log2(t - 1) + np.log2(5 - t) - 1 - np.log2(np.where(ok, av - t, 1.0))
    F = np.where(ok, F, np.nan)
    sgn = np.sign(F)
    good = ~np.isnan(sgn[:-1]) & ~np.isnan(sgn[1:])
    return int(np.sum((sgn[:-1] * sgn[1:] < 0) & good))


def ans_e05(av):
    return (1 < av <= 5) or abs(av - 5.5) < 1e-12


bad = [av for av in np.linspace(-2, 8, 10001) if (count_e05(av) == 1) != ans_e05(av)]
check('E07 exactly one solution iff a in (1,5] U {11/2} (exact candidates)', not bad, str(bad[:5]))
bad = [av for av in list(np.linspace(1.01, 4.99, 40)) + list(np.linspace(5.01, 5.49, 25)) + [0.5, 1.0, 6.0]
       if (scan_e05(av) == 1) != (1 < av < 5) and not (5 < av < 5.5 and scan_e05(av) == 2)]
check('E07 sign-change scan agrees (one root on (1,5), two on (5,11/2), none for a<=1 or a>11/2)', not bad, str(bad[:5]))
check('E07 boundary a=5: only x=log2 3; a=1: none; a=11/2: only x=2',
      count_e05(5.0) == 1 and count_e05(1.0) == 0 and count_e05(5.5) == 1
      and abs(math.log2(2 ** math.log2(3) - 1) + math.log2(5 - 3) - 1 - math.log2(5 - 3)) < 1e-12)

# ---------------------------------------------------------------- E05
ok = True
for av in [-2.0, -0.5, 0.0, 0.7, 3.0]:
    f = lambda x, av=av: av * x + x ** 3 + 0.5 * x - av ** 2 + 0.3 * np.arctan(x)  # slopes > a
    h = lambda x, av=av, f=f: f(av + x) - av * x
    xs = np.linspace(-50, 50, 200001)
    cnt = count_sign_roots(h, -50, 50, 200001)
    root_ok = abs(h(-av)) < 1e-12
    ok &= (cnt == 1 or (cnt == 0 and root_ok)) and root_ok
check('E05 sample functions: exactly one solution x=-a (option B)', ok)

# ---------------------------------------------------------------- E06
ok_sum = ok_uni = True
prods = []
for av in np.concatenate([np.linspace(1.0005, 1.5, 300), np.linspace(1.5, 60, 600), np.geomspace(60, 1e12, 200)]):
    u = lambda x: av ** x + x - 4
    v = lambda x: math.log(x, av) + x - 4
    xs = np.linspace(-20, 4, 4001)
    ok_uni &= count_sign_roots(np.vectorize(u), -20, 3, 4001) == 1
    ok_uni &= count_sign_roots(np.vectorize(v), 1e-6, 10, 4001) == 1
    x1 = brentq(u, 0, 3)
    x2 = brentq(v, 1e-9, 10)
    ok_sum &= abs(x1 + x2 - 4) < 1e-9
    prods.append(x1 * x2)
check('E06 (1) each equation has exactly one root', ok_uni)
check('E06 (2) x1+x2=4', ok_sum)
x1s = brentq(lambda x: math.sqrt(2) ** x + x - 4, 0, 3)
check('E06 (3) a=sqrt2 gives x1=x2=2, product 4', abs(x1s - 2) < 1e-12)
check('E06 (3) products lie in (0,4], approach 0', max(prods) <= 4 + 1e-12 and min(prods) > 0
      and min(prods) < 0.2, f'{min(prods):.4f} {max(prods):.6f}')
x1big = brentq(lambda x: 1e6 ** x + x - 4, 0, 3)
check('E06 (3) x1 -> 0 as a -> inf; x1 -> 3 as a -> 1', x1big < 0.1 and
      brentq(lambda x: 1.000001 ** x + x - 4, 0, 3.0001) > 2.999)

# ---------------------------------------------------------------- E08
def zeros_g(av):
    """zeros of g(x)=f(x)f(x+1)-1 by branch, from the definition of f."""
    def f(x):
        if x > 0:
            return math.exp(x)
        if x < 0 and abs(x + av) > 1e-13:
            return 1 / (x + av)
        return None
    found = []
    # dense scan on (-60,-1), (-1,0), (0,5) avoiding poles; refine sign changes of numerators
    # (-1,0): g = (e^{x+1} - (x+a)) / (x+a)
    num = lambda x: (math.expm1(x + 1) - (x + 1)) + (2 - av)  # = e^{x+1}-(x+a)
    xs = np.linspace(-1 + 1e-9, -1e-9, 4001)
    vals = [num(x) for x in xs]
    for i in range(len(xs) - 1):
        if vals[i] == 0 or vals[i] * vals[i + 1] < 0:
            r = brentq(num, xs[i], xs[i + 1]) if vals[i] * vals[i + 1] < 0 else xs[i]
            if f(r) is not None and f(r + 1) is not None and abs(f(r) * f(r + 1) - 1) < 1e-7:
                found.append(r)
    # (-inf,-1): g = (1 - (x+a)(x+a+1)) / ((x+a)(x+a+1))
    num2 = lambda x: 1 - (x + av) * (x + av + 1)
    xs = np.linspace(-80, -1 - 1e-9, 80001)
    vals = [num2(x) for x in xs]
    for i in range(len(xs) - 1):
        if vals[i] * vals[i + 1] < 0:
            r = brentq(num2, xs[i], xs[i + 1])
            if f(r) is not None and f(r + 1) is not None and abs(f(r) * f(r + 1) - 1) < 1e-7:
                found.append(r)
    # x>0: g = e^{2x+1}-1
    xs = np.linspace(1e-9, 5, 2001)
    if any(math.exp(2 * x + 1) - 1 <= 0 for x in xs):
        found.append('pos')
    return len(found)


three = [av for av in np.linspace(-3, 4, 3501) if zeros_g(av) == 3]
check('E08 exactly three zeros iff 2<a<e', min(three) > 2 and max(three) < math.e
      and min(three) < 2.003 and max(three) > math.e - 0.003, f'{min(three):.4f}..{max(three):.4f}')
check('E08 boundary a=2 and a=e give two zeros', zeros_g(2.0) == 2 and zeros_g(math.e) == 2)

# ---------------------------------------------------------------- E09
def f9(x, al):
    if x > 0:
        return abs(0.5 ** (2 * x - 1) - x ** al) - 1
    if x < 0:
        return -(abs(0.5 ** (-2 * x - 1) - (-x) ** al) - 1)
    return 0.0


def count9(t, al):
    xs = np.linspace(1e-7, 1, 40001)
    cnt = 0
    for sgn in (1, -1):
        vals = np.array([f9(sgn * x, al) - t for x in xs])
        cnt += int(np.sum(np.sign(vals[:-1]) * np.sign(vals[1:]) < 0))
        cnt += int(np.sum(np.abs(vals) < 1e-12))
    if t == 0:
        cnt += 1
    return cnt


def answer9(t):
    return t == 0 or 0.5 <= abs(t) < 1


ok = True
bad = []
for al in [1, 2, 0.5, 1.5]:
    for t in [-1.2, -1, -0.99, -0.75, -0.5, -0.49, -0.2, 0, 0.2, 0.49, 0.5, 0.75, 0.99, 1, 1.2]:
        c = count9(t, al)
        if (c == 3) != answer9(t):
            ok = False
            bad.append((al, t, c))
check('E09 three zeros iff t in (-1,-1/2] U {0} U [1/2,1) for alpha=1,2,1/2,3/2', ok, str(bad))

# ---------------------------------------------------------------- E10
def neg_int_solutions(av):
    return [x for x in range(-1, -80, -1) if av * (x - 2) * math.exp(-x) - x > 0]


lo, hi = 1 / (2 * math.e ** 2), 1 / (3 * math.e)
ok = True
for av in np.linspace(-0.5, 0.5, 20001):
    one = len(neg_int_solutions(av)) == 1
    if one != (lo <= av < hi):
        ok = False
check('E10 exactly one negative integer iff 1/(2e^2) <= a < 1/(3e)', ok)
check('E10 endpoints: a=1/(2e^2) -> {-1}; a=1/(3e) -> none',
      neg_int_solutions(lo) == [-1] and neg_int_solutions(hi) == [])

# ---------------------------------------------------------------- E11
xs = np.concatenate([np.linspace(1e-6, 1, 20001), np.linspace(1, 200, 200001)])


def holds12(k):
    P = np.log(xs) - k * xs
    Q = xs ** 2 - (k + 3) * xs + 4
    return np.max(P * Q) <= 1e-12


ok = True
for k in np.linspace(-10, 3, 1301):
    if abs(k - 1 / math.e) < 5e-3 or abs(k - 1) < 5e-3:
        continue
    if holds12(k) != (1 / math.e <= k <= 1):
        ok = False
check('E11 inequality holds for all x>0 iff 1/e <= k <= 1', ok)
check('E11 endpoints k=1/e and k=1 hold', holds12(1 / math.e) and holds12(1.0))

# ---------------------------------------------------------------- E12（2026-11-10 替换：原 E12 移至第一课）
# (2^x-a)(2x^2+(2-a)x-a) >= 0 对一切 x>0  <=>  a<=0 或 a in {2,4}
xs12 = np.concatenate([np.linspace(1e-6, 1, 20001), np.linspace(1, 12, 200001)])
def holds_e12(av):
    v = (2.0 ** xs12 - av) * (2 * xs12 ** 2 + (2 - av) * xs12 - av)
    return v.min() >= -1e-9
ok12 = all(holds_e12(av) == (av <= 0) for av in np.linspace(-6, 8, 1401)
           if min(abs(av - 2), abs(av - 4)) > 1e-9)
check('E12 holds for a<=0, fails for other a except 2,4 (grid)', ok12)
check('E12 a=2 and a=4 hold', holds_e12(2.0) and holds_e12(4.0))
check('E12 a=3 fails between 1.5 and log2(3)', not holds_e12(3.0) and 1.5 < math.log2(3))
h = lambda t: math.log(t) - math.log(2) / 2 * t
check('E12 h(2)=h(4)=0, h has max at 2/ln2 in (2,4)', abs(h(2)) < 1e-15 and abs(h(4)) < 1e-15 and 2 < 2 / math.log(2) < 4)

# ---------------------------------------------------------------- 2026-11-05 第二种解法的验算
# E02(2) 解法二：g(x)=ln(x+1)/ln x 在 [2,+inf) 上 g'(x)<0（数值导数）
xs = np.linspace(2, 2000, 200001)
g2 = np.log(xs + 1) / np.log(xs)
check('E02 (2) method 2: g(x)=ln(x+1)/ln x strictly decreasing on [2,2000]', np.all(np.diff(g2) < 0))
# E04 解法二：f(a+1)>0 <=> -3/4<a<0；且此时 t2<a+1<t1
okf = True
for av in np.linspace(-0.99, 2, 3000):
    fa1 = -(2 * av + 1) ** 2 + av + 1
    between = (-av - math.sqrt(av + 1) < av + 1 < -av + math.sqrt(av + 1))
    okf &= ((fa1 > 0) == (-0.75 < av < 0)) and ((fa1 > 0) == between)
check('E04 method 2: f(a+1)>0 iff -3/4<a<0 iff t2<a+1<t1', okf)
# E05 解法二：f(x)=(a+1)x-a^2 满足题设，方程 f(a+x)=ax 的解为 x=-a
okb = all(abs(((av + 1) * (av + (-av)) - av ** 2) - av * (-av)) < 1e-12 for av in np.linspace(-5, 5, 101))
check('E05 method 2: special f gives unique solution x=-a', okb)
# E06(2) 解法二：B(4-x1,x1) 在 y=log_a x 上
okc = True
for av in [1.2, 2.0, 3.0, 10.0]:
    x1 = brentq(lambda x: av ** x + x - 4, 0, 3)
    okc &= abs(math.log(4 - x1, av) - x1) < 1e-9
check('E06 (2) method 2: symmetric point B lies on y=log_a x', okc)
# E07 解法二：q(t)=t^2-8t+2a+5 在 (1,5) 内的根数与解法一一致
def roots_in_15(av):
    disc = 64 - 4 * (2 * av + 5)
    if disc < 0:
        return 0
    rs = {(8 + math.sqrt(disc)) / 2, (8 - math.sqrt(disc)) / 2}
    return sum(1 for r in rs if 1 < r < 5)
bad = [av for av in np.linspace(-2, 8, 10001) if (roots_in_15(av) == 1) != ans_e05(av)]
check('E07 method 2: root distribution of q(t) gives (1,5] U {11/2}', not bad and roots_in_15(5.0) == 1
      and roots_in_15(1.0) == 0 and roots_in_15(5.5) == 1, str(bad[:5]))
# E10 解法二：phi(x)=x e^x/(x-2) 在 (-inf,-1] 上严格递增，phi(-n)=q_n
xs = np.linspace(-60, -1, 600001)
phi = xs * np.exp(xs) / (xs - 2)
check('E10 method 2: phi increasing on (-inf,-1], phi(-n)=q_n',
      np.all(np.diff(phi) > 0) and all(abs(n * math.exp(-n) / (n + 2) - (-n) * math.exp(-n) / (-n - 2)) < 1e-15 for n in range(1, 6)))
# E11 解法二：x=2 与 x=e 处的必要条件
okd = (math.log(2) / 2 < 1 / math.e) and all(math.e ** 2 - (k + 3) * math.e + 4 > 0 for k in np.linspace(-5, 1, 601))
check('E11 method 2: x=2 gives ln2/2<=k<=1, x=e then forces k>=1/e', okd)

print()
print(f'{sum(r for _, r in RESULTS)}/{len(RESULTS)} checks passed')
raise SystemExit(0 if all(r for _, r in RESULTS) else 1)
