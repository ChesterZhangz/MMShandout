#!/usr/bin/env python3
"""Independent check of every answer of ExerciseVIII set 04.

Run: python3 Exercises/Set04/checks/verify.py   (needs sympy)
Each check recomputes the answer from the data of the stem, by a route
different from the written solution where one is available (enumeration,
exact fractions, numerical scans or coordinates).
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb, isclose, sqrt, sin, cos, tan, acos, atan2, pi, exp, log
import random
import sympy as sp

ok = []


def check(name, cond):
    ok.append((name, bool(cond)))


x, k = sp.symbols('x k', real=True)
random.seed(4)

# 1. A={0,...,5}, B={x : |x-2|<=1}.
check('T1 {1,2,3}', {a for a in range(6) if abs(a - 2) <= 1} == {1, 2, 3})

# 2. imaginary part of 2i(1-i).
check('T2 2', sp.im(sp.expand(2 * sp.I * (1 - sp.I))) == 2)

# 3. x in the third quadrant with cos x=-1/3: x = pi + arccos(1/3).
x3 = pi + acos(1 / 3)
check('T3 quadrant', cos(x3) < 0 and sin(x3) < 0 and isclose(cos(x3), -1 / 3))
check('T3 -4sqrt2/7', isclose(tan(2 * x3), -4 * sqrt(2) / 7, rel_tol=1e-12))

# 4. f(n)=1/(n+1)+...+1/(2n): difference by exact fractions, and the inequality.
f4 = lambda n: sum(F(1, n + i) for i in range(1, n + 1))
check('T4 f(k+1)-f(k)', all(f4(kk + 1) - f4(kk) == F(1, 2 * kk + 1) - F(1, 2 * kk + 2) for kk in range(1, 40)))
check('T4 inequality true from n=2', f4(1) < F(13, 24) and all(f4(n) > F(13, 24) for n in range(2, 60)))

# 5. f(x)=lg|a+4/(2-x)|+b odd: scan a, b on a grid of rationals; the domain
#    must be symmetric and f(-x)=-f(x) at sample points.
def odd5(a, b):
    g = lambda s: a + F(4) / (2 - s) if s != 2 else None
    pts = [F(p_, 7) for p_ in range(-40, 41)]
    for s_ in pts:
        in1 = g(s_) not in (None, 0)
        in2 = g(-s_) not in (None, 0)
        if in1 != in2:
            return False
        if in1 and not isclose(log(abs(float(g(s_))), 10) + b, -(log(abs(float(g(-s_))), 10) + b), abs_tol=1e-12):
            return False
    return True


sols5 = [(a, b) for a in [F(p_, 4) for p_ in range(-16, 17)] for b in [F(p_, 4) for p_ in range(-8, 9)] if odd5(a, b)]
check('T5 a+b=-1', sols5 == [(F(-1), F(0))])

# 6. C(n,2)=C(n,3) gives n=5; expand (2x-1)^5 in powers of t=x-1 and add.
n6 = [n for n in range(3, 50) if comb(n, 2) == comb(n, 3)]
t = sp.symbols('t')
poly = sp.Poly(sp.expand((2 * (t + 1) - 1) ** 5), t)
check('T6 n=5', n6 == [5])
check('T6 243', sum(poly.all_coeffs()) == 243)

# 7. regular square pyramid, all eight edges 2: base (+-1,+-1,0), apex (0,0,h);
#    solve |PA|=2 for h>0, then add the volumes of the tetrahedra PABC and PACD
#    (triple products), a route without the formula V=Sh/3.
h7 = sp.symbols('h7', positive=True)
A7, B7, C7, D7 = [sp.Matrix(v) for v in ([1, 1, 0], [-1, 1, 0], [-1, -1, 0], [1, -1, 0])]
hv = sp.solve(sp.Eq(sum(c ** 2 for c in (sp.Matrix([0, 0, h7]) - A7)), 4), h7)
P7 = sp.Matrix([0, 0, hv[0]])
edges7 = [P7 - A7, P7 - B7, P7 - C7, P7 - D7, B7 - A7, C7 - B7, D7 - C7, A7 - D7]
tet = lambda a, b, c: abs(sp.Matrix.hstack(a - P7, b - P7, c - P7).det()) / 6
check('T7 all edges 2', all(sp.simplify(e.norm() - 2) == 0 for e in edges7))
check('T7 4sqrt2/3', sp.simplify(tet(A7, B7, C7) + tet(A7, C7, D7) - 4 * sp.sqrt(2) / 3) == 0)

# 8. enumerate all ordered sequences of the 8 people, days = consecutive pairs.
people = range(8)
same = total = 0
for perm in permutations(people):
    days = [frozenset(perm[2 * i:2 * i + 2]) for i in range(4)]
    total += 1
    same += any({0, 1} == d for d in days)
check('T8 1/7', F(same, total) == F(1, 7))

# 9. a1=-9d/2 with d=2 (any d!=0 scales S_n), count distinct S_1..S_2022.
d9 = 2
a19 = F(-9 * d9, 2)
S = [n * a19 + F(n * (n - 1), 2) * d9 for n in range(1, 2023)]
check('T9 S10=0', S[9] == 0)
check('T9 2018', len(set(S)) == 2018)
check('T9 independent of d', len({n * F(-9 * 7, 2) + F(n * (n - 1), 2) * 7 for n in range(1, 2023)}) == 2018)

# 10. a_{n+1}=(n+1)a_n/n with a_5=5 gives a_n; build b with b1=b4=a1, b2=a2,
#     and search b3 so that S5=a10, then check the defining property.
a10 = {5: F(5)}
for n in range(5, 12):
    a10[n + 1] = a10[n] * (n + 1) / n
for n in range(5, 1, -1):
    a10[n - 1] = a10[n] * (n - 1) / n
check('T10 a_n=n', all(a10[n] == n for n in range(1, 13)))


def recurrent(first, length):
    # b_m=b_n forces b_{m+1}=b_{n+1}: once a value repeats, the sequence copies itself.
    b = list(first)
    while len(b) < length:
        i = len(b) - 1
        j = next(j for j in range(i) if b[j] == b[i])
        b.append(b[j + 1])
    return b


cands = []
for b3 in [F(v, 2) for v in range(-40, 41)]:
    b = recurrent([a10[1], a10[2], b3, a10[1]], 2023)
    if sum(b[:5]) == a10[10]:
        cands.append(b)
check('T10 unique b3', len(cands) == 1 and cands[0][2] == 4)
b = cands[0]
check('T10 definition holds', all(b[m + 1] == b[n + 1] for m in range(200) for n in range(200) if m != n and b[m] == b[n]))
check('T10 4719', sum(b[:2023]) == 4719)

# 11. coordinates: A at the origin on the sea plane z=0; C on the x-axis,
#     B at angle th in the plane; solve th from angle MAN=45 degrees.
AC = 100 * sqrt(3) / tan(pi / 3)
AB = 50 * sqrt(2) / tan(pi / 6)


def ang_MAN(th):
    M = (AC, 0, 100 * sqrt(3))
    N = (AB * cos(th), AB * sin(th), 50 * sqrt(2))
    dot = sum(p * q for p, q in zip(M, N))
    return acos(dot / sqrt(sum(p * p for p in M)) / sqrt(sum(q * q for q in N)))


lo, hi = 0.0, pi
for _ in range(200):
    mid = (lo + hi) / 2
    if ang_MAN(mid) < pi / 4:
        lo = mid
    else:
        hi = mid
th = lo
M11 = (AC, 0, 100 * sqrt(3)); N11 = (AB * cos(th), AB * sin(th), 50 * sqrt(2))
MN = sqrt(sum((p - q) ** 2 for p, q in zip(M11, N11)))
check('T11 100sqrt2', isclose(MN, 100 * sqrt(2), rel_tol=1e-9))

# 13. random pairs a>b: which inequalities fail somewhere.
fails = {o: False for o in 'ABCD'}
for _ in range(20000):
    a, bb = sorted((random.uniform(-5, 5), random.uniform(-5, 5)), reverse=True)
    if a == bb or a == 0 or bb == 0:
        continue
    fails['A'] |= not (a * a > bb * bb)
    fails['B'] |= not (a ** 3 > bb ** 3)
    fails['C'] |= not (abs(a) > abs(bb))
    fails['D'] |= not (1 / a > 1 / bb)
check('T13 B', [o for o in 'ABCD' if not fails[o]] == ['B'])

# 14. product space of two independent events with probabilities p, q.
bad14 = set()
for p, q in [(F(1, 2), F(1, 2)), (F(1, 3), F(3, 4)), (F(2, 5), F(1, 7))]:
    P = {(i, j): (p if i else 1 - p) * (q if j else 1 - q) for i in (0, 1) for j in (0, 1)}
    pr = lambda ev: sum(v for w, v in P.items() if ev(w))
    A_ = lambda w: w[0] == 1; B_ = lambda w: w[1] == 1
    if pr(lambda w: A_(w) and B_(w)) != pr(A_) * pr(B_): bad14.add('A')
    if pr(lambda w: not A_(w) and B_(w)) != (1 - pr(A_)) * pr(B_): bad14.add('B')
    if pr(lambda w: A_(w) or B_(w)) != pr(A_) + pr(B_): bad14.add('C')
    if pr(lambda w: not A_(w) and not B_(w)) != (1 - pr(A_)) * (1 - pr(B_)): bad14.add('D')
check('T14 C', bad14 == {'C'})

# 15. harmonic: S_n/n < S_{n+1}/(n+1) for all n (checked on the first 300 terms).
harm = lambda seq: all(sum(seq[:n]) * (n + 1) < sum(seq[:n + 1]) * n for n in range(1, len(seq)))
#     (1) random strictly increasing sequences are harmonic.
c1 = all(harm([F(v) for v in sorted(random.sample(range(-500, 500), 60))]) for _ in range(200))
#     (2) harmonic arithmetic sequences: every sampled one has d>0 and S_n has a minimum.
c2 = True
for a1 in range(-6, 7):
    for d in range(-4, 5):
        seq = [F(a1 + i * d) for i in range(300)]
        if harm(seq):
            Sn = [sum(seq[:n]) for n in range(1, 300)]
            c2 &= d > 0 and min(Sn) == min(Sn[:50])
#     (3) a1<0, q=-1/4 is harmonic; q=-1/2 fails at n=2 (equality).
c3 = all(harm([F(a1) * F(-1, 4) ** i for i in range(120)]) for a1 in (-1, -3, F(-1, 2)))
c3_neg = not harm([F(-1) * F(-1, 2) ** i for i in range(10)])
check('T15 three true, D', c1 and c2 and c3 and c3_neg)

# 17. chi-square and the conditional probability by listing ordered draws.
a, b_, c, d = 174, 76, 108, 142
n17 = a + b_ + c + d
chi = F(n17 * (a * d - b_ * c) ** 2, (a + b_) * (c + d) * (a + c) * (b_ + d))
check('T17(1) 0.696 and 0.432', F(a, a + b_) == F(696, 1000) and F(c, c + d) == F(432, 1000))
check('T17(2) 35.428 > 10.828', round(float(chi), 3) == 35.428 and chi > F(10828, 1000))
num = den = F(0)
for good in (8, 9):
    items = ['G'] * good + ['Q'] * (50 - good)
    pairs = [(items[i], items[j]) for i in range(50) for j in range(50) if i != j]
    w = F(1, 2) / len(pairs)
    den += w * sum(1 for p1, _ in pairs if p1 == 'G')
    num += w * sum(1 for p1, p2 in pairs if p1 == 'G' and p2 == 'Q')
check('T17(3) 705/833', num / den == F(705, 833) and round(float(num / den), 3) == 0.846)

# 18. coordinates: O origin, A(r,0,0), B(0,r,0), C(-r,0,0), D(0,-r,0), r=sqrt2.
r = sp.sqrt(2); hh = sp.symbols('h', positive=True)
A8 = sp.Matrix([r, 0, 0]); B8 = sp.Matrix([0, r, 0]); C8 = sp.Matrix([-r, 0, 0]); D8 = sp.Matrix([0, -r, 0])
P8 = sp.Matrix([0, 0, hh])
check('T18 AB=2', sp.simplify((A8 - B8).norm() - 2) == 0)
n_pac = (A8 - P8).cross(C8 - P8); n_pbd = (B8 - P8).cross(D8 - P8)
check('T18(1) planes perpendicular', sp.simplify(n_pac.dot(n_pbd)) == 0)
n_pbc = (B8 - P8).cross(C8 - P8)
cos_side = sp.Abs(n_pbc[2]) / n_pbc.norm()
hsol = [s for s in sp.solve(sp.Eq(cos_side ** 2, sp.Rational(1, 2)), hh)]
check('T18(2) PO=1', hsol == [1])
P8 = P8.subs(hh, 1)
u = (B8 - P8) / (B8 - P8).norm()
E8 = P8 + u * ((A8 - P8).dot(u))
E8c = P8 + u * ((C8 - P8).dot(u))
cosAEC = (A8 - E8).dot(C8 - E8) / ((A8 - E8).norm() * (C8 - E8).norm())
check('T18(2) same foot E', sp.simplify((E8 - E8c).norm()) == 0)
check('T18(2) 2pi/3', sp.simplify(cosAEC + sp.Rational(1, 2)) == 0)

# 19. (1) sign of the derivative on a grid, extrema values.
phi = lambda s: (sin(s) + cos(s)) / exp(s)
grid = [-pi + 1e-3 + i * (4 * pi - 2e-3) / 40000 for i in range(40001)]
vals = [phi(s) for s in grid]
ext = [(grid[i], vals[i], 'max' if vals[i] > vals[i - 1] else 'min')
       for i in range(1, len(grid) - 1) if (vals[i] - vals[i - 1]) * (vals[i + 1] - vals[i]) < 0]
check('T19(1) extrema at 0, pi, 2pi', len(ext) == 3 and all(isclose(e[0], z, abs_tol=1e-3) for e, z in zip(ext, (0, pi, 2 * pi)))
      and [e[2] for e in ext] == ['max', 'min', 'max'])
check('T19(1) values', isclose(ext[0][1], 1, abs_tol=1e-6) and isclose(ext[1][1], -exp(-pi), abs_tol=1e-6)
      and isclose(ext[2][1], exp(-2 * pi), abs_tol=1e-6))
#     (2) scan F(x)=e^x+sin x+cos x-ax-2 on [0,30].
xs = [i * 30 / 300000 for i in range(300001)]
holds = lambda a: min(exp(s) + sin(s) + cos(s) - a * s - 2 for s in xs) >= -1e-12
check('T19(2) boundary a=2', holds(2) and holds(-10) and holds(1.99) and not holds(2.01) and not holds(3))

# 20. (1) and (2).
per = [sqrt((sqrt(2) * cos(s) + 1) ** 2 + sin(s) ** 2) + sqrt((sqrt(2) * cos(s) - 1) ** 2 + sin(s) ** 2) + 2
       for s in (0.3, 1.1, 2.0, 4.0, 5.5)]
check('T20(1) 2sqrt2+2', all(isclose(v, 2 * sqrt(2) + 2) for v in per))


def chord(kk):
    # intersections of y=k(x-1) with x^2/2+y^2=1
    A_ = 1 + 2 * kk * kk; B_ = -4 * kk * kk; C_ = 2 * kk * kk - 2
    disc = sqrt(B_ * B_ - 4 * A_ * C_)
    return [(xx, kk * (xx - 1)) for xx in ((-B_ + disc) / (2 * A_), (-B_ - disc) / (2 * A_))]


good = []
for kk in (sqrt(14) / 2, -sqrt(14) / 2):
    P1, P2 = chord(kk)
    for Ap, Bp in ((P1, P2), (P2, P1)):
        if isclose(1 - Ap[0], 2 * (Bp[0] - 1), abs_tol=1e-9) and isclose(-Ap[1], 2 * Bp[1], abs_tol=1e-9):
            good.append(kk)
check('T20(2) +-sqrt14/2', sorted(good) == sorted([sqrt(14) / 2, -sqrt(14) / 2]))
#     no other slope works: scan the ratio y_A/y_B=-2 over slopes.
ratios = []
for i in range(1, 4000):
    kk = i / 400
    P1, P2 = chord(kk)
    ratios.append((abs(P1[1] / P2[1] + 2) if P2[1] else 9, abs(P2[1] / P1[1] + 2) if P1[1] else 9, kk))
near = [kk for r1, r2, kk in ratios if min(r1, r2) < 2e-3]
check('T20(2) only |k|=sqrt14/2', near and all(isclose(kk, sqrt(14) / 2, abs_tol=0.01) for kk in near))


#     (3) for each h, find every slope whose line meets E in exactly one point:
#     tangent slopes from the discriminant by bisection, and slopes of lines
#     through the removed points (+-sqrt2,0); count common points numerically.
def common_points(kk, h):
    A_ = 1 + 2 * kk * kk; B_ = 4 * kk * h; C_ = 2 * h * h - 2
    D_ = B_ * B_ - 4 * A_ * C_
    if D_ < -1e-9:
        return 0
    D_ = max(D_, 0)
    r1, r2 = (-B_ + sqrt(D_)) / (2 * A_), (-B_ - sqrt(D_)) / (2 * A_)
    xs_ = [r1] if abs(r1 - r2) < 1e-6 else [r1, r2]
    return sum(1 for xx in xs_ if abs(kk * xx + h) > 1e-6)


def one_point_slopes(h):
    disc = lambda kk: (4 * kk * h) ** 2 - 4 * (1 + 2 * kk * kk) * (2 * h * h - 2)
    out = []
    ks = [-20 + i * 0.01 for i in range(4001)]
    for k1, k2 in zip(ks, ks[1:]):
        if disc(k1) == 0:
            out.append(k1)
        elif disc(k1) * disc(k2) < 0:
            lo_, hi_ = k1, k2
            for _ in range(100):
                m_ = (lo_ + hi_) / 2
                if disc(lo_) * disc(m_) <= 0:
                    hi_ = m_
                else:
                    lo_ = m_
            out.append((lo_ + hi_) / 2)
    for xr in (sqrt(2), -sqrt(2)):
        out.append(-h / xr)
    return [kk for kk in out if common_points(kk, h) == 1]


def perpendicular_pair(h):
    sl = one_point_slopes(h)
    return min((abs(a * b + 1) for a, b in combinations(sl, 2)), default=9)


targets = [sqrt(2), sqrt(3), sqrt((1 + sqrt(17)) / 2)]
check('T20(3) the three values work', all(perpendicular_pair(h) < 1e-6 for h in targets))
scan = [i / 200 for i in range(1, 801)]
hits = [h for h in scan if perpendicular_pair(h) < 2e-2]
check('T20(3) no other value', hits and all(min(abs(h - t_) for t_ in targets) < 0.03 for h in hits))
check('T20(3) h in (0,1] fails', all(perpendicular_pair(h) > 0.4 for h in (0.2, 0.5, 0.8, 1.0)))

bad = [n_ for n_, c_ in ok if not c_]
for n_, c_ in ok:
    print(('PASS ' if c_ else 'FAIL ') + n_)
print(f'{len(ok) - len(bad)}/{len(ok)} passed')
raise SystemExit(1 if bad else 0)
