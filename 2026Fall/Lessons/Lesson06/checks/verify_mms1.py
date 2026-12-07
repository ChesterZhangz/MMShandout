#!/usr/bin/env python3
"""Independent checks for Lesson06 MMS1 (第六课 三角函数：图像、方程与最值).

Every check starts from the problem statement (dense sampling, brute-force
search over parameters, exact enumeration of special phases, or sympy) and
compares with the handout answer. Run:  python3 checks/verify_mms1.py
"""
import math
import numpy as np
import sympy as sp

PI = math.pi
results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + detail if detail else ''))


# ---------------------------------------------------------------- E01
# f(x)=(x-2)^2 sin(wx); exists a with f(x+a) even. Answer: only w=pi/4 among options.
def even_defect(w, a):
    xs = np.linspace(-12, 12, 4001)
    f = lambda t: (t - 2) ** 2 * np.sin(w * t)
    return np.max(np.abs(f(a + xs) - f(a - xs))) / (1 + np.max(np.abs(f(a + xs))))

def best_a(w):
    grid = np.linspace(-15, 15, 6001)
    vals = [even_defect(w, a) for a in grid]
    i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    for _ in range(60):  # golden-section refinement
        m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
        if even_defect(w, m1) < even_defect(w, m2):
            hi = m2
        else:
            lo = m1
    a = (lo + hi) / 2
    return a, even_defect(w, a)

opts = {'A': PI / 6, 'B': PI / 4, 'C': PI / 3, 'D': PI / 2}
res = {k: best_a(w) for k, w in opts.items()}
check('E01 option B admits a=2', res['B'][1] < 1e-9 and abs(res['B'][0] - 2) < 1e-6, str(res['B']))
check('E01 options A,C,D admit no a', all(res[k][1] > 1e-3 for k in 'ACD'),
      str({k: round(res[k][1], 4) for k in 'ACD'}))

# ---------------------------------------------------------------- E02
# y=sin(wx+phi), w>0, 0<phi<pi/2 (B above the x-axis as in the figure).
ok = True
rng = np.random.default_rng(1)
for _ in range(200):
    w = rng.uniform(0.3, 4); phi = rng.uniform(0.05, PI / 2 - 0.05)
    c = -phi / w; b = math.sin(phi); a = (PI - phi) / w
    # intersections of line BC with the curve: sin(wx+phi) - (b/(-c))*(x-c) = 0
    k = b / (-c)
    xs = np.linspace(-40 / w, 40 / w, 400001)
    g = np.sin(w * xs + phi) - k * (xs - c)
    idx = np.where(np.sign(g[1:]) * np.sign(g[:-1]) <= 0)[0]
    roots = sorted(set(np.round(xs[idx], 4)))
    others = [r for r in roots if abs(r - c) > 1e-3 and abs(r) > 1e-3]
    if len(others) != 1:
        ok = False; break
    M = (others[0], math.sin(w * others[0] + phi))
    k1 = (0 - M[1]) / (a - M[0]); k2 = (b - M[1]) / (0 - M[0])
    kab = (0 - b) / (a - 0)
    if abs(kab - k1 * k2 / (2 * k1 - k2)) > 1e-3:
        ok = False; break
check('E02 slope AB = k1k2/(2k1-k2), M unique', ok)

# ---------------------------------------------------------------- E03
# f=sin x + a cos x, f(x) <= f(pi/6) for all x  => a = sqrt3 ; then min|x1+x2| = 2pi/3
xs = np.linspace(0, 2 * PI, 20001)
good_a = [a for a in np.linspace(-5, 5, 10001)
          if np.max(np.sin(xs) + a * np.cos(xs)) <= math.sin(PI / 6) + a * math.cos(PI / 6) + 1e-9]
check('E03 max condition gives a=sqrt3', len(good_a) > 0 and abs(np.mean(good_a) - math.sqrt(3)) < 2e-3,
      f'{min(good_a):.4f}..{max(good_a):.4f}')
f = lambda x: math.sin(x) + math.sqrt(3) * math.cos(x)
best = 1e9
for x1 in np.linspace(-3 * PI, 3 * PI, 6001):
    # extend monotonically to the right from x1 until f(x2) = -f(x1)
    target = -f(x1); step = 1e-3; x2 = x1
    s0 = math.copysign(1, f(x1 + 1e-6) - f(x1)) if abs(f(x1 + 1e-6) - f(x1)) > 0 else 0
    while x2 < x1 + PI + 1e-9:
        nxt = x2 + step
        if (f(nxt) - f(x2)) * s0 < 0:  # monotonicity lost
            break
        if (f(x2) - target) * (f(nxt) - target) <= 0:
            best = min(best, abs(x1 + x2)); break
        x2 = nxt
check('E03 min |x1+x2| = 2pi/3', abs(best - 2 * PI / 3) < 5e-3, f'{best:.5f}')

# ---------------------------------------------------------------- E04
def range_len(w):
    xs = np.linspace(-1, 1, 20001)
    y = 2 * np.sin(w * xs + PI / 4)
    return y.max() - y.min()
ws = np.linspace(0.01, 6, 6000)
d = np.array([range_len(w) for w in ws]) - 3
roots = ws[np.where(np.sign(d[1:]) * np.sign(d[:-1]) < 0)[0]]
check('E04 unique omega = 5pi/12', len(roots) == 1 and abs(roots[0] - 5 * PI / 12) < 2e-3, str(roots))

# ---------------------------------------------------------------- E05
def e05_count(w):
    for k in range(0, 20):
        phi = PI / 2 + 2 * k * PI - w * PI / 4
        if 0 < phi < PI:
            return sum(1 for j in range(-5, 400) if 0 < (j * PI - phi) / w < 3 * PI / 8)
    return None  # no admissible phi
ws = np.linspace(0.005, 25, 50000)
good = [w for w in ws if e05_count(w) == 3]
check('E05 omega range (6,10)', abs(min(good) - 6) < 1e-3 and abs(max(good) - 10) < 1e-3
      and all(6 < w < 10 for w in good) and e05_count(6) is None and e05_count(10) is None,
      f'{min(good):.4f}..{max(good):.4f}')
check('E05 zero counting alone would allow omega=10 (phi=0 excluded)',
      sum(1 for j in range(-5, 50) if 0 < (j * PI - 0) / 10 < 3 * PI / 8) == 3)

# ---------------------------------------------------------------- E06
def e06_count(w, phi):
    lo, hi = PI * w + phi, 3 * PI * w + phi
    cnt = 0
    for base in (PI / 3, -PI / 3):
        kmin = math.ceil((lo - base) / (2 * PI) - 1e-12); kmax = math.floor((hi - base) / (2 * PI) + 1e-12)
        cnt += max(0, kmax - kmin + 1)
    return cnt
def e06_exists(w):
    phis = list(np.linspace(-2 * PI, 2 * PI, 8001)) + [-2 * PI * w]
    return any(e06_count(w, p) == 2 for p in phis)
ws = np.linspace(0.02, 2.5, 2481)
okw = [w for w in ws if e06_exists(w)]
check('E06 omega range [1/3,5/3)', abs(min(okw) - 1 / 3) < 2e-3 and abs(max(okw) - 5 / 3) < 2e-3
      and e06_exists(1 / 3) and not e06_exists(5 / 3), f'{min(okw):.4f}..{max(okw):.4f}')
xx = np.linspace(PI, 3 * PI, 2000001); yy = np.cos(1.5 * xx - 3 * PI) - 0.5
check('E06 example omega=3/2, phi=-3pi has exactly 2 zeros (dense sampling)',
      int(np.sum(np.sign(yy[1:]) * np.sign(yy[:-1]) < 0)) == 2)

# ---------------------------------------------------------------- E07
s_, p_ = np.meshgrid(np.linspace(-3, 3, 301), np.linspace(-3, 3, 301))
check('E07 identity |p+s|+|p-s| = 2max(|p|,|s|)',
      np.max(np.abs(np.abs(p_ + s_) + np.abs(p_ - s_) - 2 * np.maximum(np.abs(p_), np.abs(s_)))) < 1e-12)
X = np.linspace(0, 2 * PI, 200001)
def zero_count(a, b):
    y = np.abs(a + np.sin(X)) + np.abs(a - np.sin(X)) - b
    if np.sum(np.abs(y) < 1e-12) > 50:  # a whole interval of zeros
        return math.inf
    sgn = np.sign(y)
    return int(np.sum(sgn[1:] * sgn[:-1] < 0) + np.sum(sgn == 0))
def prop(a):
    return all(zero_count(a, b) == 4 for b in np.linspace(1.002, 1.998, 120))
check('E07 a in [-1/2,1/2] works', all(prop(a) for a in (-0.5, -0.3, 0, 0.2, 0.5)))
check('E07 |a|>1/2 fails', not any(prop(a) for a in (-0.52, 0.55, 0.8, 1.2)))

# ---------------------------------------------------------------- E08
# f(x)=sin(x-pi/6). For every alpha in [-5pi/6,-pi/2] there is exactly one beta in [0,m]
# with f(alpha)+f(beta)=0. Count preimages of v=-f(alpha) exactly: beta = pi/6+arcsin v+2k pi
# or beta = 7pi/6-arcsin v+2k pi.
def preimages(v, m, tol=1e-12):
    sols = set()
    for k in range(-2, 4):
        for bta in (PI / 6 + math.asin(v) + 2 * k * PI, 7 * PI / 6 - math.asin(v) + 2 * k * PI):
            if -tol <= bta <= m + tol:
                sols.add(round(bta, 10))
    return len(sols)
alphas = np.linspace(-5 * PI / 6, -PI / 2, 2001)
vals = [-math.sin(al - PI / 6) for al in alphas]
def e09_ok(m):
    return all(preimages(min(max(v, -1), 1), m) == 1 for v in vals)
ms = np.linspace(0.3, 3.5, 3201)
okm = [m for m in ms if e09_ok(m)]
check('E08 minimal m = pi/2, admissible m = [pi/2,5pi/6)', e09_ok(PI / 2) and not e09_ok(PI / 2 - 1e-6)
      and e09_ok(5 * PI / 6 - 1e-6) and not e09_ok(5 * PI / 6) and abs(min(okm) - PI / 2) < 1e-3
      and abs(max(okm) - 5 * PI / 6) < 1e-3, f'{min(okm):.4f}..{max(okm):.4f}')
check('E08 options: pi/6 fails, pi/2 works, 7pi/6 and pi fail',
      [e09_ok(m) for m in (PI / 6, PI / 2, 7 * PI / 6, PI)] == [False, True, False, False])

# ---------------------------------------------------------------- E09
def e10_ok(t, phi=PI / 4):
    xs = np.linspace(-10, 10, 2000001); y = np.sin(2 * xs + phi) - t
    r = xs[np.where(np.sign(y[1:]) * np.sign(y[:-1]) < 0)[0]]
    g = np.diff(r)
    return any(abs(g[i + 1] - 2 * g[i]) < 1e-3 for i in range(len(g) - 1))
ts = np.linspace(-0.99, 0.99, 199)
okt = [t for t in ts if e10_ok(t)]
check('E09 t = +-1/2 only', len(okt) == 2 and abs(okt[0] + 0.5) < 1e-9 and abs(okt[1] - 0.5) < 1e-9, str(okt))
check('E09 phi does not matter', all(e10_ok(t, phi) for t in (0.5, -0.5) for phi in (0.1, 0.7, 1.4)))

# ---------------------------------------------------------------- E10
x = np.linspace(1e-6, PI / 2 - 1e-6, 2000001)
v = 2 / np.sin(x) + 2 / np.cos(x)
check('E10 min = 4sqrt2 at pi/4', abs(v.min() - 4 * math.sqrt(2)) < 1e-6 and abs(x[v.argmin()] - PI / 4) < 1e-4)

# ---------------------------------------------------------------- E11
def fmax12(a):
    r = min(abs(a), 1); xs = np.linspace(-r, r, 400001)
    return np.max(xs * (np.sqrt(np.maximum(a * a - xs * xs, 0)) + np.sqrt(np.maximum(1 - xs * xs, 0))))
check('E11 max f = |a| (sampled a)', all(abs(fmax12(a) - abs(a)) < 1e-6 for a in (0.3, 0.9, 1, 1.7, 2, -2, 3.5)))
aa = np.linspace(-4, 4, 1601)
hits = [a for a in aa if abs(fmax12(a) - 2) < 1e-4]
check('E11 max = 2 iff a = +-2', len(hits) == 2 and abs(hits[0] + 2) < 1e-9 and abs(hits[1] - 2) < 1e-9, str(hits))

# ---------------------------------------------------------------- E12 (2021静安一模·T11)
# alpha, beta in different quadrants, both ordinates positive -> one in QI, other in QII.
# Brute force over representatives alpha in (0,pi/2), beta in (pi/2,pi) (and the swapped roles).
G = np.linspace(1e-4, PI / 2 - 1e-4, 2001)
AL, BE = np.meshgrid(G, G + PI / 2)
mask = np.cos(AL - BE) <= 1e-12
S = np.where(mask, np.sin(AL) + np.sin(BE), -np.inf)
check('E12 max a+b = sqrt2 (alpha=pi/4, beta=3pi/4)', abs(S.max() - math.sqrt(2)) < 1e-6
      and abs(math.cos(PI / 4 - 3 * PI / 4)) < 1e-12, f'{S.max():.8f}')
aa_, bb_ = np.sin(AL), np.sin(BE)
far = np.abs(aa_ ** 2 + bb_ ** 2 - 1) > 1e-9
check('E12 method 1: cos(alpha-beta)<=0 iff a^2+b^2<=1 (QI x QII)',
      np.all((np.cos(AL - BE) <= 0)[far] == (aa_ ** 2 + bb_ ** 2 <= 1)[far]))
check('E12 options: max attained, equals sqrt2 (not 1, not 2)', abs(S.max() - math.sqrt(2)) < 1e-6 and S.max() > 1 + 1e-3 and S.max() < 2)

# ---------------------------------------------------------------- 2026-11-05 第二种解法的验算
xs = np.linspace(-20, 20, 40001)
fe = lambda t: (t - 2) ** 2 * np.sin(PI / 4 * t)
check('E01 method 2: omega=pi/4, a=2 gives an even function', np.max(np.abs(fe(2 + xs) - fe(2 - xs))) < 1e-9)
aa = sp.symbols('aa')
sol = sp.solve(sp.Eq(aa, sp.sin(sp.pi / 3) + aa * sp.cos(sp.pi / 3)), aa)
check('E03 method 2: f(0)=f(pi/3) gives a=sqrt3', len(sol) == 1 and sp.simplify(sol[0] - sp.sqrt(3)) == 0)
U = set()
for k in range(-5, 6):
    lo, hi = max(20 - 16 * k, 8 * k - 2), min(28 - 16 * k, 8 * k + 2)
    if lo < hi and hi > 0:
        U.add((lo, hi))
check('E05 method 2: (20-16k,28-16k] meets (8k-2,8k+2) only for k=1, giving (6,10)', U == {(6, 10)}, str(U))
def e09_two_families(m):
    ok = True
    for al in np.linspace(-5 * PI / 6, -PI / 2, 2001):
        cands = [b for k in range(-3, 4) for b in (PI / 3 - al + 2 * k * PI, PI + al + 2 * k * PI) if -1e-12 <= b <= m + 1e-12]
        ok &= len(cands) == 1
    return ok
check('E08 method 2: two families of beta give minimal m = pi/2', e09_two_families(PI / 2) and not e09_two_families(PI / 2 - 1e-3)
      and not e09_two_families(5 * PI / 6))
check('E09 method 2: |AC|=T=pi, |AB|=pi/3, phase of A = pi/6 or 7pi/6',
      abs(math.sin(PI / 2 - PI / 3) - 0.5) < 1e-15 and abs(math.sin(3 * PI / 2 - PI / 3) + 0.5) < 1e-15)
okv = True
for r in (0.3, 0.9, 1.0, 1.7, 2.0, 3.5):
    xv = r / math.sqrt(1 + r * r)
    p = (xv, math.sqrt(1 - xv * xv)); q = (math.sqrt(r * r - xv * xv), xv)
    okv &= abs(p[0] * q[0] + p[1] * q[1] - r) < 1e-12 and abs(p[0] * q[1] - p[1] * q[0]) < 1e-12
check('E11 method 2: p.q=|a| at x=r/sqrt(1+r^2), p parallel q', okv)

print('\n%d checks, %d failed' % (len(results), sum(1 for _, ok in results if not ok)))
raise SystemExit(0 if all(ok for _, ok in results) else 1)
