#!/usr/bin/env python3
"""Independent checks for Exercise 04 (统计：最小二乘与相关系数): exact fractions and enumeration."""
from fractions import Fraction as F
from itertools import permutations
import random

random.seed(4)
passed = 0


def check(cond, msg):
    global passed
    assert cond, msg
    passed += 1


def mean(v):
    return sum(v, F(0)) / len(v)


def var(v):
    m = mean(v)
    return sum((t - m) ** 2 for t in v) / len(v)


def S(u, v):
    mu, mv = mean(u), mean(v)
    return sum((a - mu) * (b - mv) for a, b in zip(u, v))


def rdata(n, lo=-9, hi=9, den=1):
    return [F(random.randint(lo, hi), den) for _ in range(n)]


# Example 1(1): sum (x_i - c)^2 = n s^2 + n (xbar - c)^2
for _ in range(200):
    x = rdata(random.randint(1, 7))
    c = F(random.randint(-20, 20), 3)
    n = len(x)
    check(sum((t - c) ** 2 for t in x) == n * var(x) + n * (mean(x) - c) ** 2, "E1 identity")

# Example 1(2): variance of x_i + y_i = s_x^2 + s_y^2 + (2/n) S_xy
for _ in range(300):
    n = random.randint(1, 7)
    x, y = rdata(n), rdata(n, den=2)
    z = [a + b for a, b in zip(x, y)]
    check(var(z) == var(x) + var(y) + 2 * S(x, y) / n, "E1(2) identity")
    check((var(z) > var(x) + var(y)) == (S(x, y) > 0), "E1(2) sign of cross term")
    k = F(random.randint(-9, 9), 2)
    check(var([a + k for a in x]) == var(x), "E1(2) constant shift")
for _ in range(100):
    x = rdata(random.randint(1, 6))
    grid = [F(k, 6) for k in range(-60, 61)] + [mean(x)]
    vals = {c: sum((t - c) ** 2 for t in x) for c in grid}
    m = min(vals.values())
    check({c for c in grid if vals[c] == m} == {mean(x)} and m == len(x) * var(x), "E1(1) unique minimizer xbar")

# Example 2: least squares line through the origin
for _ in range(300):
    n = random.randint(1, 7)
    x = rdata(n)
    if all(t == 0 for t in x):
        continue
    y = rdata(n)
    A = sum(t * t for t in x)
    B = sum(a * b for a, b in zip(x, y))
    b0 = B / A
    Q = lambda b: sum((v - b * u) ** 2 for u, v in zip(x, y))
    e = [v - b0 * u for u, v in zip(x, y)]
    check(A > 0, "E2 A > 0")
    check(sum(u * r for u, r in zip(x, e)) == 0, "E2 sum x_i e_i = 0")
    for _ in range(5):
        b = F(random.randint(-40, 40), 7)
        check(Q(b) == Q(b0) + (b - b0) ** 2 * A, "E2 Q(b) = Q(b0) + A (b-b0)^2")
        check(Q(b) > Q(b0) or b == b0, "E2 unique minimizer")
xx, yy = [F(1), F(2)], [F(1), F(3)]
b0 = sum(a * b for a, b in zip(xx, yy)) / sum(t * t for t in xx)
check(b0 == F(7, 5), "E2 example b0")
ee = [v - b0 * u for u, v in zip(xx, yy)]
check(ee == [F(-2, 5), F(1, 5)] and sum(ee) == F(-1, 5), "E2 example residuals")
check(b0 * mean(xx) == F(21, 10) != mean(yy) == 2, "E2 example misses the centre")

# Task 3: least squares
for _ in range(200):
    n = random.randint(2, 7)
    x = rdata(n)
    if len(set(x)) == 1:
        continue
    y = rdata(n)
    bh = S(x, y) / S(x, x)
    ah = mean(y) - bh * mean(x)
    Q = lambda a, b: sum((yi - a - b * xi) ** 2 for xi, yi in zip(x, y))
    q0 = Q(ah, bh)
    for _ in range(20):
        a = ah + F(random.randint(-30, 30), 10)
        b = bh + F(random.randint(-30, 30), 10)
        if (a, b) != (ah, bh):
            check(Q(a, b) > q0, "T3 unique minimum")
    e = [yi - ah - bh * xi for xi, yi in zip(x, y)]
    check(sum(e) == 0, "T3 sum of residuals 0")
    check(sum(xi * ei for xi, ei in zip(x, e)) == 0, "T3 sum x_i e_i 0")
    check(q0 == S(y, y) - S(x, y) ** 2 / S(x, x), "T3 minimum value")
    # completed square
    b = F(random.randint(-20, 20), 7)
    check(Q(mean(y) - b * mean(x), b) == S(x, x) * (b - bh) ** 2 + S(y, y) - S(x, y) ** 2 / S(x, x), "T3 completing the square")
# Task 4: stratified mean and variance
for _ in range(200):
    k = random.randint(1, 4)
    layers = [rdata(random.randint(1, 5)) for _ in range(k)]
    allx = [t for L in layers for t in L]
    n = len(allx)
    w = [F(len(L), n) for L in layers]
    check(mean(allx) == sum(wj * mean(L) for wj, L in zip(w, layers)), "T4 mean formula")
    check(var(allx) == sum(wj * (var(L) + (mean(L) - mean(allx)) ** 2) for wj, L in zip(w, layers)), "T4 variance formula")
    within = sum(wj * var(L) for wj, L in zip(w, layers))
    check(var(allx) >= within, "T4 s^2 >= weighted within variance")
    check((var(allx) == within) == (len({mean(L) for L in layers}) == 1), "T4 equality iff equal layer means")
check(var([F(0), F(0), F(2), F(2)]) == 1 and var([F(0), F(0)]) == 0 == var([F(2), F(2)]), "T4 counterexample")

# Task 5: correlation
for _ in range(300):
    n = random.randint(2, 7)
    x, y = rdata(n), rdata(n)
    if len(set(x)) == 1 or len(set(y)) == 1:
        continue
    r2 = S(x, y) ** 2 / (S(x, x) * S(y, y))
    check(r2 <= 1, "T5 r^2 <= 1")
    bh = S(x, y) / S(x, x)
    ah = mean(y) - bh * mean(x)
    yh = [ah + bh * xi for xi in x]
    e = [yi - yhi for yi, yhi in zip(y, yh)]
    check(S(y, y) == sum((v - mean(y)) ** 2 for v in yh) + sum(t * t for t in e), "T5 sum of squares decomposition")
    check(sum(t * t for t in e) == (1 - r2) * S(y, y), "T5 residual SS = (1-r^2) S_yy")
    check((bh > 0) == (S(x, y) > 0) and (bh < 0) == (S(x, y) < 0), "T5 comment: sign of r equals sign of b")
    # collinear data give |r| = 1
    al, be = F(random.randint(-5, 5)), F(random.choice([-3, -1, 2, 5]), random.randint(1, 3))
    yl = [al + be * xi for xi in x]
    check(S(x, yl) ** 2 == S(x, x) * S(yl, yl), "T5 collinear => |r|=1")
    check((r2 == 1) == (sum(t * t for t in e) == 0), "T5 |r|=1 iff all residuals 0")

# ---------- exam tasks ----------
# T1 2024徐汇二模·T14
x = [F(i) for i in range(1, 6)]
y = [F(5, 10), F(9, 10), F(1), F(11, 10), F(15, 10)]
check(mean(x) == 3 and mean(y) == 1, "T1 centre (3,1)")
a = (mean(y) - F(34, 100)) / mean(x)
check(a == F(22, 100) and a != F(21, 100), "T1 A false: a = 0.22")
check(a * 8 + F(34, 100) == F(21, 10) != F(22, 10), "T1 B false: prediction 2.1")
ys = sorted(y)
check((ys[1] + ys[2]) / 2 == F(95, 100) != 1, "T1 C false: 40th percentile 0.95")
r2 = lambda u, v: S(u, v) ** 2 / (S(u, u) * S(v, v))
x2, y2 = x[:2] + x[3:], y[:2] + y[3:]
check(S(x, y) == S(x2, y2) and S(x, x) == S(x2, x2) and S(y, y) == S(y2, y2) and S(x, y) / (S(x, x) * S(y, y)) == S(x2, y2) / (S(x2, x2) * S(y2, y2)), "T1 D true: r unchanged")
check(S(x, y) / S(x, x) == F(22, 100), "T1 least squares slope is indeed 0.22")
# T2 2026北京卷·T17(III): variances with left endpoints, midpoints and right endpoints
L = [81, 94, 107, 120, 135]
R = [94, 107, 120, 135, 150]
N = [40, 60, 60, 32, 8]
expand = lambda vals: [F(v) for v, n in zip(vals, N) for _ in range(n)]
xl = expand(L)
xm = expand([F(a + b, 2) for a, b in zip(L, R)])
xr = expand(R)
c = expand([0, 0, 0, 1, 1])
check(len(xl) == 200, "T2 200 students")
check(all(m == u + F(13, 2) + cc and r_ == u + 13 + 2 * cc for u, m, r_, cc in zip(xl, xm, xr, c)), "T2 shift representation")
check(mean(c) == F(1, 5) and S(c, c) == 32, "T2 S_cc = 32")
x1 = mean([u for u, cc in zip(xl, c) if cc == 1])
check(mean(xl) == F(1011, 10) and x1 == 123 and S(xl, c) == 40 * (x1 - mean(xl)) == 876, "T2 S_xc = 876 > 0")
g = lambda tt: (S(xl, xl) + 2 * tt * S(xl, c) + tt * tt * S(c, c)) / 200
check(var(xl) == g(0) and var(xm) == g(1) and var(xr) == g(2), "T2 g(0), g(1), g(2)")
check(var(xl) < var(xm) < var(xr), "T2 s_left < s_mid < s_right")
check((var(xl), var(xm), var(xr)) == (F(20949, 100), F(21841, 100), F(22765, 100)), "T2 comment values")
check(max(u for u, cc in zip(xl, c) if cc == 0) == 107 and min(u for u, cc in zip(xl, c) if cc == 1) == 120, "T2 group ranges")

# ---------- Fifth revision (2026-11-12): guided parts of tasks 3-5 ----------
for _ in range(200):
    n = random.randint(2, 7)
    x = rdata(n)
    if len(set(x)) == 1:
        continue
    y = rdata(n)
    Q = lambda a, b: sum((yi - a - b * xi) ** 2 for xi, yi in zip(x, y))
    b = F(random.randint(-20, 20), 7)
    a = F(random.randint(-20, 20), 3)
    z = [yi - b * xi for xi, yi in zip(x, y)]
    # Task 3(a): z_i has mean ybar - b xbar; Example 1 with c = a
    check(mean(z) == mean(y) - b * mean(x), "T3(a) mean of z")
    check(Q(a, b) == n * var(z) + n * (mean(z) - a) ** 2 and Q(a, b) >= Q(mean(z), b), "T3(a) Example 1 applied to z")
    check((Q(a, b) == Q(mean(z), b)) == (a == mean(z)), "T3(a) equality iff a = ybar - b xbar")
    # Task 3(b): the quadratic in b
    check(Q(mean(y) - b * mean(x), b) == S(y, y) - 2 * b * S(x, y) + b * b * S(x, x), "T3(b) Q(ybar-b xbar, b)")
    # Task 3(c) converse: the normal equations have the unique solution (ah, bh)
    bh = S(x, y) / S(x, x)
    ah = mean(y) - bh * mean(x)
    eq1 = sum(yi - a - b * xi for xi, yi in zip(x, y))
    eq2 = sum(xi * (yi - a - b * xi) for xi, yi in zip(x, y))
    check((eq1 == 0 and eq2 == 0) == (a == ah and b == bh), "T3(c) converse")
    # Task 5(a): cross term vanishes
    if len(set(y)) > 1:
        e = [yi - ah - bh * xi for xi, yi in zip(x, y)]
        yh = [ah + bh * xi for xi in x]
        check(sum((v - mean(y)) * ei for v, ei in zip(yh, e)) == 0, "T5(a) cross term 0")
        check(all(v - mean(y) == bh * (xi - mean(x)) for v, xi in zip(yh, x)), "T5(a) yhat - ybar = bh (x - xbar)")
        check(sum((v - mean(y)) ** 2 for v in yh) == S(x, y) ** 2 / S(x, x), "T5(b) explained SS = S_xy^2/S_xx")

# ---------- Sixth revision (2026-11-12): definition of r, inequality form of Theorem 4.1 ----------
import random as _r6
from fractions import Fraction as _F6
_r6.seed(406)
for _ in range(300):
    n = _r6.randint(1, 6)
    xs = [_F6(_r6.randint(-3, 3)) for _ in range(n)]
    xb = sum(xs) / n
    Sxx = sum((x - xb) ** 2 for x in xs)
    check((Sxx > 0) == (len(set(xs)) > 1), "Def 4.1 S_xx > 0 iff the data are not all equal")
for _ in range(200):
    n = _r6.randint(2, 6)
    xs = [_F6(_r6.randint(-4, 4)) for _ in range(n)]
    if len(set(xs)) == 1:
        continue
    ys = [_F6(_r6.randint(-4, 4)) for _ in range(n)]
    xb, yb = sum(xs) / n, sum(ys) / n
    Sxx = sum((x - xb) ** 2 for x in xs)
    Sxy = sum((x - xb) * (y - yb) for x, y in zip(xs, ys))
    bh = Sxy / Sxx
    ah = yb - bh * xb
    Q = lambda a, b: sum((y - a - b * x) ** 2 for x, y in zip(xs, ys))
    for _ in range(5):
        a = _F6(_r6.randint(-20, 20), _r6.randint(1, 5))
        b = _F6(_r6.randint(-20, 20), _r6.randint(1, 5))
        check(Q(a, b) >= Q(ah, bh) and ((Q(a, b) == Q(ah, bh)) == (a == ah and b == bh)), "Thm 4.1 inequality and equality case")
    # collinear data: the line through all points is the regression line (task 5(c))
    al, be = _F6(_r6.randint(-5, 5)), _F6(_r6.randint(-5, 5))
    yc = [al + be * x for x in xs]
    ycb = sum(yc) / n
    bc = sum((x - xb) * (y - ycb) for x, y in zip(xs, yc)) / Sxx
    check(bc == be and ycb - bc * xb == al, "T5(c) the line through collinear points is the regression line")
# Task 4(b): the counterexample {0,0},{2,2}: s^2 = 1 exceeds both layer variances 0
data = [0, 0, 2, 2]
m_ = _F6(sum(data), 4)
check(sum((x - m_) ** 2 for x in data) / 4 == 1, "T4(b) counterexample s^2 = 1")

# A new observation with the same x coordinate can preserve or erase correlation.
for t in (F(3, 2), F(2), F(50)):
    for u in (-t, F(8, 3) / t):
        xs, ys = [-1, 0, 1, t], [1, 0, -1, u]
        cross = sum((x - mean(xs)) * (y - mean(ys)) for x, y in zip(xs, ys))
        xx = sum((x - mean(xs)) ** 2 for x in xs)
        yy = sum((y - mean(ys)) ** 2 for y in ys)
        check(cross < 0 and cross**2 == xx * yy if u == -t else cross == 0,
              "T5(c) fourth observation and correlation")

print(f"Exercise 04: {passed} checks passed")
