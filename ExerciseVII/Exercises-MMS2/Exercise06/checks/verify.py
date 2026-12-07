#!/usr/bin/env python3
"""Exercise MMS2-06 answer checks: regression coefficients, chi-square and probabilities from the data."""
from fractions import Fraction as F
from math import comb, exp, sqrt

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

# P01 2026天津T3
ok(F('-1.17') * 10 + F('1370.7') == 1359, 'P01 prediction at x=10 is 1359 (average level only)')

# P02 2025虹口二模T6
x = [-1, 10, 13, 18]; m = 4 * (F(-2) * 10 + F('59.5')) - (62 + 38 + 34)
ok(m == 24, 'P02 m=24 from sample centre')
y = [62, 38, 34, 24]; xb = F(sum(x), 4); yb = F(sum(y), 4)
lxy = sum((a - xb) * (b - yb) for a, b in zip(x, y)); lxx = sum((a - xb) ** 2 for a in x)
ok(lxy == -388 and lxx == 194 and lxy / lxx == -2 and yb - (lxy / lxx) * xb == F('59.5'), 'P02 least squares reproduces y=-2x+59.5')

# P03 2026上海高考T17 (recollected data)
pm = [F(v) for v in '101.02 87.02 57.46 21.85 11.76 8.86 5.03 4.63 3.86'.split()]
so = [F(v) for v in '119.47 51.84 53.20 9.16 6.60 4.40 3.31 3.35 3.86'.split()]
ok(F(sum(1 for a, b in zip(pm, so) if a > b), 9) == F(7, 9), 'P03(a) 7/9')
mx = sum(pm) / 9; my = sum(so) / 9
r = float(sum((a - mx) * (b - my) for a, b in zip(pm, so))) / sqrt(float(sum((a - mx) ** 2 for a in pm) * sum((b - my) ** 2 for b in so)))
ok(0 < r < 1 and round(r, 2) == 0.94, 'P03(b) r in (0,1), about 0.94')
a = (mx - F('83.743')) / 4
ok(sum(pm) == F('301.49') and round(float(a), 3) == -12.561, 'P03(c) a=-12.561 from sample centre')
t = list(range(9))
slope = sum((ti - 4) * (yi - mx) for ti, yi in zip(t, pm)) / sum((ti - 4) ** 2 for ti in t)
ok(round(float(slope), 3) == -12.561 and round(float(mx - 4 * slope), 3) == 83.743, 'P03(c) consistent with least squares on years 2014-2022')
lin = float(9 * a + F('83.743')); ex = 106.544 * exp(-0.461 * 9)
ok(round(lin, 2) == -29.31 and round(abs(lin - 3.88), 2) == 33.19, 'P03(c) linear error 33.19')
ok(round(ex, 2) == 1.68 and round(abs(ex - 3.88), 2) == 2.20, 'P03(c) exponential error 2.20 -> exponential better')

# P04 2024全国甲卷T17
a_, b_, c_, d_ = 26, 24, 70, 30
chi = F(150 * (a_ * d_ - b_ * c_) ** 2, (a_ + b_) * (c_ + d_) * (a_ + c_) * (b_ + d_))
ok(chi == F('4.6875') and F('3.841') <= chi < F('6.635'), 'P04(a) chi2=4.6875: significant at 0.05, not at 0.01')
pbar = F(96, 150); thr = 0.5 + 1.65 * sqrt(0.25 / 150)
ok(pbar == F('0.64') and round(thr, 3) == 0.567 and float(pbar) > thr, 'P04(b) 0.64 > 0.567')

# P05 2023全国甲卷T19
P = [F(comb(2, k) * comb(38, 20 - k), comb(40, 20)) for k in range(3)]
ok(P == [F(19, 78), F(20, 39), F(19, 78)] and sum(k * p for k, p in enumerate(P)) == 1, 'P05(a) distribution and E=1')
ctrl = [F(v) for v in '15.2 18.8 20.2 21.3 22.5 23.2 25.8 26.5 27.5 30.1 32.6 34.3 34.8 35.6 35.6 35.8 36.2 37.3 40.5 43.2'.split()]
test = [F(v) for v in '7.8 9.2 11.4 12.4 13.2 15.5 16.5 18.0 18.8 19.2 19.8 20.2 21.6 22.8 23.6 23.9 25.1 28.2 32.3 36.5'.split()]
s = sorted(ctrl + test); med = (s[19] + s[20]) / 2
ok(med == F('23.4'), 'P05(b) m=23.4')
a5, b5 = sum(v < med for v in ctrl), sum(v >= med for v in ctrl)
c5, d5 = sum(v < med for v in test), sum(v >= med for v in test)
ok((a5, b5, c5, d5) == (6, 14, 14, 6), 'P05(b) table 6,14;14,6')
chi5 = F(40 * (a5 * d5 - b5 * c5) ** 2, 20 * 20 * 20 * 20)
ok(chi5 == F('6.4') and chi5 >= F('3.841'), 'P05(c) chi2=6.4 >= 3.841')

# P06 original: regression through the origin
X = [1, 2, 3, 4, 5]; Y = [F(v) for v in '1.7 3.8 5.9 8.0 10.2'.split()]
Sxx = sum(v * v for v in X); Sxy = sum(u * v for u, v in zip(X, Y))
b0 = Sxy / Sxx
ok(Sxx == 55 and Sxy == 110 and b0 == 2, 'P06(a) b0=2')
res0 = [v - b0 * u for u, v in zip(X, Y)]
ok(res0 == [F('-0.3'), F('-0.2'), F('-0.1'), 0, F('0.2')] and sum(res0) == F('-0.4'), 'P06(a) residuals, sum -0.4')
xb = F(3); yb = sum(Y) / 5
bh = (Sxy - 5 * xb * yb) / (Sxx - 5 * xb * xb); ah = yb - bh * xb
ok(yb == F('5.92') and bh == F('2.12') and ah == F('-0.44'), 'P06(b) y=2.12x-0.44')
res1 = [v - bh * u - ah for u, v in zip(X, Y)]
ok(sum(r * r for r in res0) == F('0.18') and sum(r * r for r in res1) == F('0.004') and sum(res1) == 0, 'P06(b) Q0=0.18, Q1=0.004')
# Q(b) minimum check by brute force over a grid of rationals
ok(all(sum((v - (b0 + F(k, 1000)) * u) ** 2 for u, v in zip(X, Y)) >= F('0.18') for k in range(-500, 501)), 'P06(a) b0 minimises Q on a fine grid')
import random
random.seed(7)
for _ in range(300):
    xs = [random.randint(-9, 9) for _ in range(6)]
    if len(set(xs)) == 1: continue
    ys = [F(random.randint(-50, 50), 7) for _ in range(6)]
    sxx = sum(u * u for u in xs)
    if sxx == 0: continue
    bb0 = F(sum(u * v for u, v in zip(xs, ys)), 1) / sxx
    q0 = sum((v - bb0 * u) ** 2 for u, v in zip(xs, ys))
    mx_, my_ = F(sum(xs), 6), sum(ys) / 6
    bb = sum((u - mx_) * (v - my_) for u, v in zip(xs, ys)) / sum((u - mx_) ** 2 for u in xs)
    aa = my_ - bb * mx_
    q1 = sum((v - bb * u - aa) ** 2 for u, v in zip(xs, ys))
    assert q1 <= q0
ok(True, 'P06(c) Q(regression line) <= min Q(through origin) on 300 random data sets')
print('checks passed:', checks)
