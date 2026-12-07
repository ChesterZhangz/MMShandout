#!/usr/bin/env python3
"""Exercise MMS2-05 answer checks: exact arithmetic on the data."""
from fractions import Fraction as F
from math import comb

checks = 0
def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1
    print('ok', msg)

def mean(v): return F(sum(v), len(v))
def var(v):
    m = mean(v); return sum((x - m) ** 2 for x in v) / len(v)

# P01 2025闵行二模T7
ok(5 + 2 ** 2 == 9, 'P01 mean of squares = s^2 + mean^2 = 9')
import random
random.seed(3)
v = [F(random.randint(-50, 50), 7) for _ in range(100)]
ok(mean([x * x for x in v]) == var(v) + mean(v) ** 2, 'P01 identity on random data')

# P02 2025浦东一模T15
data = [3, 3, 3, 1, 1, 5, 5, 2, 4]
ok(mean(data) == 3 and var(data) == 2, 'P02 original mean 3, variance 2')
def median(v):
    s = sorted(v); n = len(s)
    return F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)
def modes(v):
    from collections import Counter
    c = Counter(v); m = max(c.values()); return sorted(k for k in c if c[k] == m)
rest = [data[:i] + data[i + 1:] for i in range(9)]
ok(any(median(r) == 3 for r in rest), 'P02 A: median can stay')
ok(any(modes(r) == [3] for r in rest), 'P02 B: mode can stay')
ok(any(mean(r) == 3 for r in rest), 'P02 C: mean can stay')
ok(all(var(r) != 2 for r in rest), 'P02 D: variance always changes')
for vv in (1, 2, 3, 4, 5):
    r = data.copy(); r.remove(vv)
    ok(var(r) == F(18 - (vv - 3) ** 2, 8) - F((vv - 3) ** 2, 64), f'P02 formula for removed {vv}')

# P03 2026全国二卷T15
h = [F(5, 1000), F(10, 1000), F(20, 1000), F(25, 1000), F(15, 1000), F(15, 1000), F(5, 1000), F(5, 1000)]
fr = [x * 10 for x in h]
ok(sum(fr) == 1, 'P03 frequencies sum to 1')
def pct(q):
    cum = F(0)
    for i, f in enumerate(fr):
        if cum + f >= q:
            return 345 + 10 * i + (q - cum) / f * 10
        cum += f
ok(pct(F(1, 4)) == 370 and pct(F(1, 2)) == 381, 'P03(a) Q1=370, median=381')
p = fr[0] + fr[1]
ok(p == F(15, 100) and 100 * p == 15 and 100 * p * (1 - p) == F(1275, 100), 'P03(b) p=0.15, E=15, D=12.75')

# P04 2024上海春考T19
ok(F(comb(102, 1) * comb(34, 1), comb(136, 2)) == F(17, 45), 'P04(a) 17/45')
ok(8 * F(102, 136) == 6 and 8 * F(34, 136) == 2, 'P04(b) 6 and 2')
n1, m1, v1 = 120, F('303.45'), F('603.46'); n2, m2, v2 = 48, F('240.41'), F('648.21')
w = (n1 * m1 + n2 * m2) / (n1 + n2)
s2 = (n1 * (v1 + (m1 - w) ** 2) + n2 * (v2 + (m2 - w) ** 2)) / (n1 + n2)
ok(round(float(w), 2) == 285.44 and round(float(s2), 2) == 1427.27, 'P04(c) mean 285.44, variance 1427.27')
ok(F(3, 4) * m1 + F(1, 4) * m2 == F('287.69'), 'P04(c) orchard estimate 287.69')

# P05 2025上海春考T19
jia = [164, 165, 165, 167, 167, 172, 172, 173, 174, 175, 178, 183]
yi = [159, 160, 163, 165, 165, 166, 167, 168, 168, 172]
def pctl(v, p):
    s = sorted(v); i = F(len(s) * p, 100)
    if i.denominator == 1: return F(s[int(i) - 1] + s[int(i)], 2)
    import math; return F(s[math.ceil(i) - 1])
ok(pctl(jia, 60) == 173 and pctl(yi, 60) == F(3330, 20), 'P05(a) 173 and 166.5')
ok(F(sum(1 for x in jia if x > 170) * sum(1 for x in yi if x > 170), 120) == F(7, 120), 'P05(b) 7/120')
ok(mean(jia) == F(17125, 100) and mean(yi) == F(1653, 10), 'P05(c) means 171.25, 165.3')
good = sorted(set(hh for hh in jia
                  if F(sum(jia) - hh, 11) > mean(jia) and F(sum(yi) + hh, 11) > mean(yi)))
ok(good == [167], 'P05(c) only height 167 works')

# P06 2026北京T17
cnt = [40, 60, 60, 32, 8]
L = [81, 94, 107, 120, 135]; R = [94, 107, 120, 135, 150]; Mid = [F(l + r, 2) for l, r in zip(L, R)]
def gvar(vals):
    N = sum(cnt); m = sum(c * F(x) for c, x in zip(cnt, vals)) / N
    return sum(c * (F(x) - m) ** 2 for c, x in zip(cnt, vals)) / N
ok(F(160, 200) == F(4, 5), 'P06(a) 0.8')
ok(6 * F(1, 5) ** 4 == F(96, 10000), 'P06(b) 0.0096')
sl, sm, sr = gvar(L), gvar(Mid), gvar(R)
ok((sl, sm, sr) == (F(20949, 100), F(21841, 100), F(22765, 100)) and sl < sm < sr, 'P06(c) 209.49 < 218.41 < 227.65')
for t in (0, 1, 2):
    vals = [l + t * (1 if l >= 120 else 0) for l in L]
    ok(gvar(vals) == F(20949, 100) + F(876, 100) * t + F(16, 100) * t * t, f'P06(c) quadratic formula t={t}')
ok(F((120 - F('101.1')) * 32 + (135 - F('101.1')) * 8, 200) == F(438, 100), 'P06(c) c=4.38')
print('checks passed:', checks)
