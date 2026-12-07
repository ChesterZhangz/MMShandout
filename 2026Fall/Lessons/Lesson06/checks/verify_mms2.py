#!/usr/bin/env python3
"""Independent checks for Lesson06 MMS2 (第六课 三角函数：图像、方程与最值).

Each check is computed from the problem statement (sampling, parameter scans,
exact enumeration of special phases, sympy) and compared with the handout.
Run:  python3 checks/verify_mms2.py
"""
import math
import numpy as np
import sympy as sp

PI = math.pi
results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + detail if detail else ''))


x = sp.symbols('x', real=True)

# ---------------------------------------------------------------- E02 2022崇明一模T18
w = sp.symbols('w', positive=True)
f1 = 6 * sp.cos(w * x) ** 2 + sp.sqrt(3) * sp.sin(2 * w * x) - 3
check('E02 f = 2sqrt3 sin(2wx+pi/3)', sp.simplify(sp.expand_trig(f1 - 2 * sp.sqrt(3) * sp.sin(2 * w * x + sp.pi / 3))) == 0)
F = lambda t: 6 * np.cos(PI / 8 * t) ** 2 + math.sqrt(3) * np.sin(PI / 4 * t) - 3
T = np.linspace(-20, 20, 400001)
check('E02 period 8 with omega=pi/8', np.max(np.abs(F(T + 8) - F(T))) < 1e-9
      and all(np.max(np.abs(F(T + p) - F(T))) > 1e-3 for p in (1, 2, 4, 6)))
seg = np.linspace(2 / 3, 14 / 3, 20001); seg2 = np.linspace(14 / 3, 26 / 3, 20001)
check('E02 decreasing on [2/3,14/3], increasing on [14/3,26/3]',
      np.all(np.diff(F(seg)) < 0) and np.all(np.diff(F(seg2)) > 0))
X0 = np.linspace(-10 / 3 + 1e-9, 2 / 3 - 1e-9, 2000001); y = F(X0) - 8 * math.sqrt(3) / 5
idx = np.where(np.sign(y[1:]) * np.sign(y[:-1]) < 0)[0]
x0 = X0[idx[0]]
check('E02(2) unique x0 and f(x0+1) = 7sqrt6/5', len(idx) == 1 and abs(F(x0 + 1) - 7 * math.sqrt(6) / 5) < 1e-5,
      f'x0={x0:.6f}, f={F(x0 + 1):.6f}')

# ---------------------------------------------------------------- E01 2023徐汇二模T18(1)
f2 = lambda t: 2 * math.sqrt(3) * np.cos(t / 2) ** 2 - 2 * np.sin(t / 2) * np.cos(t / 2)
th = np.linspace(-PI / 2, PI / 2, 2000001); y = f2(th) - (math.sqrt(3) + 1)
roots = list(th[np.where(np.sign(y[1:]) * np.sign(y[:-1]) < 0)[0]])
roots += [t for t in (th[0], th[-1]) if abs(f2(t) - math.sqrt(3) - 1) < 1e-12]
roots = sorted(roots)
check('E01 theta in {-pi/2, pi/6}', len(roots) == 2 and abs(roots[0] + PI / 2) < 1e-9 and abs(roots[1] - PI / 6) < 1e-5,
      str(np.round(roots, 6)))

# ---------------------------------------------------------------- E03 2024长宁二模T17
xs_tab = [PI / 6, 5 * PI / 12, 2 * PI / 3, 11 * PI / 12]; us_tab = [PI / 2, PI, 3 * PI / 2, 2 * PI]
om, ph = np.polyfit(xs_tab, us_tab, 1)
check('E03 table gives omega=2, phi=pi/6', abs(om - 2) < 1e-12 and abs(ph - PI / 6) < 1e-12)
check('E03 missing entries: x=-pi/12, sin(pi)=0', abs((0 - ph) / om + PI / 12) < 1e-12 and abs(math.sin(PI)) < 1e-12)
X = np.linspace(0, PI / 2, 2000001); g = np.sin(X) ** 2 + np.sin(X) * np.sin(PI / 2 - X)
check('E03(2) range [0,(1+sqrt2)/2]', abs(g.min()) < 1e-12 and abs(g.max() - (1 + math.sqrt(2)) / 2) < 1e-10)

# ---------------------------------------------------------------- E04 2023虹口一模T10
def axis_center_min_dist(om):
    # axes of cos(om x+phi): om x+phi = k pi; centers: om x+phi = pi/2 + k pi; distance pi/(2 om)
    return PI / (2 * om)
oms = np.linspace(0.1, 20, 199001)
good_om = oms[np.abs(np.array([axis_center_min_dist(o) for o in oms]) - PI / 8) < 1e-4]
phis = np.linspace(-PI / 2 + 1e-6, PI / 2 - 1e-6, 200001)
good_ph = phis[np.abs(np.abs(np.cos(4 * PI / 6 + phis)) - 1) < 1e-9]
check('E04 omega=4, phi=pi/3', abs(np.mean(good_om) - 4) < 1e-3 and len(good_ph) > 0 and abs(np.mean(good_ph) - PI / 3) < 1e-4)
fx = lambda t: np.cos(4 * t + PI / 3); s = np.linspace(-2, 2, 2001)
check('E04 x=pi/6 is an axis of cos(4x+pi/3)', np.max(np.abs(fx(PI / 6 + s) - fx(PI / 6 - s))) < 1e-12)

# ---------------------------------------------------------------- E05 2021虹口一模T15
# scan omega, phi (A=1) for sin(wx+phi) with f(1)=f(2)=f(4)=b in (0,1) and no other crossing in (1,4)
found = []
for k in range(-6, 7):
    # f(1)=f(2) with 1,2 adjacent crossings: (om+phi)+(2om+phi) = pi + 2k pi
    phi_of = lambda om: (PI + 2 * k * PI - 3 * om) / 2
    g = lambda om: math.sin(4 * om + phi_of(om)) - math.sin(om + phi_of(om))
    grid = np.linspace(0.05, 12, 23901)
    vals = [g(o) for o in grid]
    for i in range(len(grid) - 1):
        if vals[i] == 0 or vals[i] * vals[i + 1] < 0:
            lo, hi = grid[i], grid[i + 1]
            for _ in range(80):
                mid = (lo + hi) / 2
                if g(lo) * g(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            om = (lo + hi) / 2; ph = phi_of(om); b = math.sin(om + ph)
            if not (0.01 < b < 0.99):
                continue
            tt = np.linspace(1, 4, 60001); yy = np.sin(om * tt + ph) - b
            inner = int(np.sum(np.sign(yy[100:-100][1:]) * np.sign(yy[100:-100][:-1]) < 0))
            if inner == 1:  # only the crossing at x=2 strictly between 1 and 4
                found.append((om, ph % (2 * PI)))
oms_found = sorted(set(round(o, 3) for o, _ in found))
check('E05 three adjacent crossings 1,2,4 force omega=2pi/3', len(oms_found) >= 1 and all(abs(o - 2 * PI / 3) < 2e-3 for o in oms_found),
      str(oms_found[:5]))
om, ph = found[0]
fx = lambda t: np.sin(om * t + ph)
def incr(a, b):
    t = np.linspace(a, b, 20001); return np.all(np.diff(fx(t)) > -1e-9)
check('E05 only [3,9/2] is increasing', [incr(0, 3), incr(1.5, 3), incr(3, 6), incr(3, 4.5)] == [False, False, False, True])

# ---------------------------------------------------------------- E06 2022嘉定一模T15
f6 = lambda t: 2 * np.sin(t) * (np.sin(t) + math.sqrt(3) * np.cos(t)) - 1
def range_is_target(m, L):
    t = np.linspace(m, m + L, 200001); v = f6(t)
    return abs(v.max() - 1) < 1e-7 and abs(v.min() + 2) < 1e-7
def feasible(L):
    # max must be 1 < 2, so it is attained at an endpoint: f(m)=1 or f(m+L)=1
    cands = []
    for k in range(-2, 3):
        for x1 in (PI / 6 + k * PI, PI / 2 + k * PI):  # solutions of 2sin(2x-pi/6)=1
            cands += [x1, x1 - L]
    return any(range_is_target(m, L) for m in cands)
opts = [5 * PI / 12, PI / 2, 7 * PI / 12, 3 * PI / 4]
check('E06 options feasible: A,B,C yes, D no', [feasible(L) for L in opts] == [True, True, True, False])
check('E06 length range [pi/3, 2pi/3]', feasible(PI / 3) and feasible(2 * PI / 3) and not feasible(PI / 3 - 1e-3)
      and not feasible(2 * PI / 3 + 1e-3))

# ---------------------------------------------------------------- E07 原创
# f -> (stretch: x->2x) -> (shift right pi/4: x->x-pi/4) gives sin(2x-pi/3). Recover f by brute force:
# among f(x)=sin(x+c), c on a fine grid, find all c whose transform equals sin(2x-pi/3).
xs = np.linspace(-7, 7, 2001)
target = np.sin(2 * xs - PI / 3)
cands = [c for c in np.linspace(-PI, PI, 72001)
         if np.max(np.abs(np.sin(2 * (xs - PI / 4) + c) - target)) < 1e-3]
check('E07 (1) f(x)=sin(x+pi/6) is the only sin(x+c) (c in [-pi,pi]) that works',
      len(cands) > 0 and max(abs(c - PI / 6) for c in cands) < 1e-3, f'{min(cands):.5f}..{max(cands):.5f}')
fx = lambda t: np.sin(t + PI / 6)
step1 = lambda t: fx(2 * t)                 # stretch first
step2 = lambda t: step1(t - PI / 4)         # then shift right
check('E07 (1) forward check of f', np.max(np.abs(step2(xs) - target)) < 1e-12)
g1 = lambda t: fx(t - PI / 4)               # shift first
g = lambda t: g1(2 * t)                     # then stretch
check('E07 (2) g(x)=sin(2x-pi/12) and differs from sin(2x-pi/3) at pi/6',
      np.max(np.abs(g(xs) - np.sin(2 * xs - PI / 12))) < 1e-12
      and abs(g(PI / 6) - math.sqrt(2) / 2) < 1e-12 and abs(math.sin(2 * PI / 6 - PI / 3)) < 1e-12)

# ---------------------------------------------------------------- E08 2023黄浦二模T9
base = lambda t: 3 * np.sin(2 * t) - math.sqrt(3) * np.cos(2 * t)
t = np.linspace(0, PI / 2, 4001)
good = [p for p in np.linspace(1e-4, PI - 1e-4, 31417) if np.all(np.diff(base(t - p)) < 1e-12)]
check('E08 phi = 2pi/3', len(good) > 0 and abs(min(good) - 2 * PI / 3) < 2e-4 and abs(max(good) - 2 * PI / 3) < 2e-4,
      f'{min(good):.5f}..{max(good):.5f}')

# ---------------------------------------------------------------- E09 2025静安二模T17(2)
f9 = lambda t: np.cos(t + PI / 6) ** 2 - np.sin(t + PI / 6) ** 2
s = np.linspace(-5, 5, 2001)
good = [th for th in np.linspace(1e-4, PI / 2 - 1e-4, 15708) if np.max(np.abs(f9(th + s) + f9(th - s))) < 1e-3]
check('E09 theta = pi/12', len(good) > 0 and abs(np.mean(good) - PI / 12) < 1e-3 and
      np.max(np.abs(f9(PI / 12 + s) + f9(PI / 12 - s))) < 1e-12)

# ---------------------------------------------------------------- E10 2022浦东二模T15
X = np.linspace(-6, 12, 3600001); y = np.sin(2 * X) - np.cos(2 * X)
r = X[np.where(np.sign(y[1:]) * np.sign(y[:-1]) < 0)[0]]
P = [(a, math.sin(2 * a)) for a in r]
areas = set()
for i in range(len(P)):
    for j in range(i + 1, len(P)):
        for k in range(j + 1, len(P)):
            (x1, y1), (x2, y2), (x3, y3) = P[i], P[j], P[k]
            A = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2
            if A > 1e-6:
                areas.add(round(A / (math.sqrt(2) / 2 * PI), 3))
check('E10 areas are (sqrt2/2) m pi, m integer; 1,2,4 occur, 1/2 never',
      all(abs(a - round(a)) < 1e-3 for a in areas) and {1.0, 2.0, 4.0} <= areas and 0.5 not in areas)

# ---------------------------------------------------------------- E11 2025长宁一模T15
t = np.linspace(-PI / 2 + 1e-9, PI / 3 - 1e-9, 20001)
inc = lambda om: np.all(np.diff(np.sin(om * t + PI / 6)) > 0)
oms = np.linspace(0.001, 3, 3000)
okw = [o for o in oms if inc(o)]
check('E11 omega in (0,1]', abs(max(okw) - 1) < 1.1e-3 and min(okw) < 0.01 and inc(1.0) and not inc(1.002))

# ---------------------------------------------------------------- E12 2025崇明一模T11
def counts12(om):
    lo, hi = PI / 6, 2 * PI * om + PI / 6
    zeros = sum(1 for k in range(0, 200) if lo - 1e-12 <= k * PI <= hi + 1e-12)
    mins = sum(1 for k in range(-1, 200) if lo - 1e-12 <= 3 * PI / 2 + 2 * k * PI <= hi + 1e-12)
    return zeros, mins
oms = np.linspace(0.01, 4, 39901)
okw = [o for o in oms if counts12(o) == (3, 1)]
check('E12 omega in [17/12,5/3)', abs(min(okw) - 17 / 12) < 1e-4 and abs(max(okw) - 5 / 3) < 1.1e-4
      and counts12(17 / 12) == (3, 1) and counts12(5 / 3) != (3, 1))
xx = np.linspace(0, 2 * PI, 2000001); yy = np.sin(1.5 * xx + PI / 6)
check('E12 sample omega=1.5: 3 zeros, 1 local min (dense sampling)',
      int(np.sum(np.sign(yy[1:]) * np.sign(yy[:-1]) < 0)) == 3
      and int(np.sum((yy[1:-1] < yy[:-2]) & (yy[1:-1] < yy[2:]))) == 1)

# ---------------------------------------------------------------- E14 2025静安一模T18
ab = sp.cos(3 * x / 2) * sp.cos(x / 2) - sp.sin(3 * x / 2) * sp.sin(x / 2)
n2 = (sp.cos(3 * x / 2) + sp.cos(x / 2)) ** 2 + (sp.sin(3 * x / 2) - sp.sin(x / 2)) ** 2
check('E14(1) a.b = cos2x, |a+b|^2 = 4cos^2 x', sp.simplify(ab - sp.cos(2 * x)) == 0 and sp.simplify(n2 - 4 * sp.cos(x) ** 2) == 0)
X = np.linspace(0, PI / 2, 2000001)
fv = np.cos(2 * X) - np.sqrt((np.cos(1.5 * X) + np.cos(0.5 * X)) ** 2 + (np.sin(1.5 * X) - np.sin(0.5 * X)) ** 2)
check('E14(2) min = -3/2 at pi/3', abs(fv.min() + 1.5) < 1e-10 and abs(X[fv.argmin()] - PI / 3) < 1e-5)

# ---------------------------------------------------------------- E15 2024嘉定二模T10
X = np.linspace(1e-6, PI / 2 - 1e-6, 2000001); fv = 2 / np.sin(X) + 2 / np.cos(X)
check('E15 min = 4sqrt2 at pi/4', abs(fv.min() - 4 * math.sqrt(2)) < 1e-6 and abs(X[fv.argmin()] - PI / 4) < 1e-4)

# ---------------------------------------------------------------- E13 2025普陀二模T18(2)
def cond16(om):
    xs = np.linspace(-50, 50, 200001)
    if np.max(np.cos(om * xs - PI / 6)) > math.cos(om * PI / 3 - PI / 6) + 1e-9:
        return False
    # no minimum on the open interval (pi/6, pi/2): no phase pi+2j pi strictly inside
    lo, hi = om * PI / 6 - PI / 6, om * PI / 2 - PI / 6
    return not any(lo < PI + 2 * j * PI < hi for j in range(-5, 60))
oms = np.linspace(0.01, 20, 19991)
okw = [o for o in oms if cond16(o)]
check('E13 omega = 1/2 only', len(okw) >= 1 and all(abs(o - 0.5) < 2e-3 for o in okw), str(np.round(okw, 4)))
fx = lambda t: np.cos(t / 2 - PI / 6)
a, m, b = 4 * PI / 3, 7 * PI / 3, 17 * PI / 6
t1 = np.linspace(a + 1e-9, m, 20001); t2 = np.linspace(m, b - 1e-9, 20001)
check('E13 decreasing on (4pi/3,7pi/3], increasing on [7pi/3,17pi/6)',
      np.all(np.diff(fx(t1)) < 0) and np.all(np.diff(fx(t2)) > 0))

# ---------------------------------------------------------------- 2026-11-05 第二种解法的验算
u = sp.symbols('u')
r = sp.solve(sp.Eq((sp.sqrt(3) + 1) * u ** 2 + 2 * u + 1 - sp.sqrt(3), 0), u)
check('E01 method 2: tan(theta/2) in {2-sqrt3, -1}', len(r) == 2 and
      sorted(float(v) for v in r) == sorted([float(2 - sp.sqrt(3)), -1.0])
      and abs(math.tan(PI / 12) - (2 - math.sqrt(3))) < 1e-15)
xs = np.linspace(0, PI / 2, 100001)
gd = np.sin(2 * xs) + np.cos(2 * xs)
g3 = np.sin(xs) ** 2 + np.sin(xs) * np.cos(xs)
check("E03 (2) method 2: g'>0 before 3pi/8, <0 after; max (1+sqrt2)/2",
      np.all(gd[xs < 3 * PI / 8 - 1e-6] > 0) and np.all(gd[xs > 3 * PI / 8 + 1e-6] < 0)
      and abs(g3.max() - (1 + math.sqrt(2)) / 2) < 1e-9)
xs = np.linspace(-10, 10, 20001)
check('E07 (1) method 2: reverse steps give sin(x+pi/6)',
      np.max(np.abs(np.sin(2 * ((xs / 2) + PI / 4) - PI / 3) - np.sin(xs + PI / 6))) < 1e-12)
xs = np.linspace(-2 * PI / 3, -PI / 6, 2001)
h8 = np.sin(2 * xs - PI / 6)
check('E08 method 2: h decreasing on [-2pi/3,-pi/6], shift by 2pi/3 gives [0,pi/2]',
      np.all(np.diff(h8) < 0) and abs(-2 * PI / 3 + 2 * PI / 3) < 1e-15)
check('E09 method 2: cos(2x+2theta+pi/3)=sin(2x+2theta+5pi/6), theta=pi/12 gives phase pi',
      abs(2 * PI / 12 + 5 * PI / 6 - PI) < 1e-15 and abs(math.cos(0.3 + PI / 3) - math.sin(0.3 + 5 * PI / 6)) < 1e-15)
check('E11 method 2: omega=4/3 and 6/5 overshoot pi/2, omega=1 fits',
      PI / 6 + 4 * PI / 9 > PI / 2 and PI / 6 + 2 * PI / 5 > PI / 2 and abs(PI / 6 + PI / 3 - PI / 2) < 1e-15)
xs = np.linspace(0, PI / 2, 10001)
av = np.stack([np.cos(1.5 * xs), np.sin(1.5 * xs)]); bv = np.stack([np.cos(xs / 2), -np.sin(xs / 2)])
ang = np.arccos(np.clip((av * bv).sum(axis=0), -1, 1))
check('E14 (1) method 2: angle between a,b is 2x and |a+b|=2cos x',
      np.max(np.abs(ang - 2 * xs)) < 1e-6 and np.max(np.abs(np.linalg.norm(av + bv, axis=0) - 2 * np.cos(xs))) < 1e-12)

print('\n%d checks, %d failed' % (len(results), sum(1 for _, ok in results if not ok)))
raise SystemExit(0 if all(ok for _, ok in results) else 1)
