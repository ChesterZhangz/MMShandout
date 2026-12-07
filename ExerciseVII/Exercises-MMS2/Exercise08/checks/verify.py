"""Independent checks for MMS2 Exercise 08 (函数与方程：零点、换元与主元).

Run: python3 checks/verify.py   (needs numpy)
"""
import math
import numpy as np

passed = 0
def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1

def count_roots(fun, lo, hi, n=400001):
    """Sign changes plus exact grid zeros of fun on [lo, hi]."""
    x = np.linspace(lo, hi, n)
    s = np.sign(fun(x))
    nz = s[s != 0]
    return int(np.sum(s == 0)) + int(np.sum(nz[1:] != nz[:-1]))

# P01 (2026上海 T7)  a^2+4b^2=1 => max ab = 1/4
t = np.linspace(0, 2*np.pi, 400001)
ok(abs((np.cos(t)*np.sin(t)/2).max() - 0.25) < 1e-10, "P01 max ab = 1/4")
a, b = math.sqrt(2)/2, math.sqrt(2)/4
ok(abs(a*a + 4*b*b - 1) < 1e-12 and abs(a*b - 0.25) < 1e-12, "P01 attained")

# P02 (宁波 T13)  x e^x - a x - a has two zeros <=> a>0
for a in [0.01, 0.3, 1, 5, 40]:
    ok(count_roots(lambda x, a=a: x*np.exp(x) - a*x - a, -60, 6) == 2, f"P02 a={a} two zeros")
for a in [0.0, -0.01, -1, -10]:
    ok(count_roots(lambda x, a=a: x*np.exp(x) - a*x - a, -60, 6) == 1, f"P02 a={a} one zero")
x = np.concatenate([np.linspace(-30, -1.0001, 20000), np.linspace(-0.9999, 4, 20000)])
ok(np.all(np.exp(x)*(x*x + x + 1)/(x + 1)**2 > 0), "P02 k'(x)>0")
ok(np.all(x[x < -1]*np.exp(x[x < -1])/(x[x < -1] + 1) > 0), "P02 k>0 on (-inf,-1)")

# P03 (2025宝山二模 T18)  (1) 2^x-2^{-x}=2 => x=log2(1+sqrt2);  (2) max m = 5/2
x0 = math.log2(1 + math.sqrt(2))
ok(abs(2**x0 - 2**(-x0) - 2) < 1e-12, "P03(1) root")
ok(count_roots(lambda x: 2.0**x - 2.0**(-x) - 2, -10, 10) == 1, "P03(1) unique root")
xs = np.linspace(1, 2, 100001)
for a in [0.1, 0.5, 0.9]:
    def holds(m, a=a):
        return np.all(2*m*xs*np.log(a) >= (xs*xs + xs + 4)*np.log(a) - 1e-12)  # a^{2mx} >= a^{x^2+x+4}
    ok(holds(2.5) and holds(1) and not holds(2.5001), f"P03(2) a={a} max m=5/2")

# P04 (原创)  sin x+cos x+2 sin x cos x = m on [0,pi/2]
def cnt(m):
    disc = 5 + 4*m
    if disc < 0:
        return 0
    t = (-1 + math.sqrt(disc))/2
    if t < 1 - 1e-13 or t > math.sqrt(2) + 1e-13:
        return 0
    return 1 if abs(t - math.sqrt(2)) < 1e-13 else 2
def cnt_num(m):
    x = np.linspace(0, np.pi/2, 200001)
    y = np.sin(x) + np.cos(x) + 2*np.sin(x)*np.cos(x) - m
    c = int(np.sum(np.sign(y[1:])*np.sign(y[:-1]) < 0))
    return c + int(abs(y[0]) < 1e-12) + int(abs(y[-1]) < 1e-12)
x = np.linspace(0, np.pi/2, 200001)
vals = np.sin(x) + np.cos(x) + 2*np.sin(x)*np.cos(x)
ok(abs(vals.min() - 1) < 1e-12 and abs(vals.max() - 1 - math.sqrt(2)) < 1e-9, "P04(1) range [1,1+sqrt2]")
for m in [1.0, 1.2, 1.5, 2.0, 2.3, 1 + math.sqrt(2) - 1e-4]:
    ok(cnt(m) == 2 and cnt_num(m) == 2, f"P04(2) m={m} two solutions")
ok(cnt(1 + math.sqrt(2)) == 1, "P04(2) m=1+sqrt2 one solution")
for m in [0.99, 0.5, 2.5, 3]:
    ok(cnt(m) == 0 and cnt_num(m) == 0, f"P04 m={m} none")

# P05 (2017全国I理 T21)  f(x)=a e^{2x}+(a-2)e^x-x : two zeros <=> 0<a<1
for a in [0.05, 0.3, 0.7, 0.99]:
    ok(count_roots(lambda x, a=a: a*np.exp(2*x) + (a - 2)*np.exp(x) - x, -30, 10) == 2, f"P05 a={a} two zeros")
for a, c in [(1.5, 0), (3, 0), (0.0, 1), (-1, 1)]:
    ok(count_roots(lambda x, a=a: a*np.exp(2*x) + (a - 2)*np.exp(x) - x, -30, 10) == c, f"P05 a={a} {c} zeros")
x = np.linspace(-20, 10, 300001)
g1 = np.exp(2*x) - np.exp(x) - x
ok(abs(g1[np.argmin(g1)]) < 1e-12 and abs(x[np.argmin(g1)]) < 1e-3 and np.all(g1 >= -1e-12), "P05 a=1 single zero at 0")
x = np.linspace(-5, 5, 2001)
for a in [0.3, 2.0, -1.0]:
    ok(np.allclose(2*a*np.exp(2*x) + (a - 2)*np.exp(x) - 1, (a*np.exp(x) - 1)*(2*np.exp(x) + 1)), "P05 derivative factorization")
for a in [0.2, 0.5, 0.9]:
    ok(1 - 1/a + math.log(a) < 0, "P05 minimum negative")
    x1 = math.log(3/a - 1)
    ok(x1 > -math.log(a) and abs(a*math.exp(2*x1) + (a - 2)*math.exp(x1) - x1 - (math.exp(x1) - x1)) < 1e-9, "P05 right point")
    ok(a*math.exp(-2) + (a - 2)*math.exp(-1) + 1 > 0, "P05 left point")

# P06 (2024崇明二模 T21)  f(x)=2sqrt(x)-a ln x - a x - 1
f6 = lambda x, a: 2*np.sqrt(x) - a*np.log(x) - a*x - 1
# (1) a=-1: f(1)=2, f'(1)=3 -> y=3x-1
h = 1e-7
ok(abs(f6(np.array([1.0]), -1)[0] - 2) < 1e-12, "P06(1) f(1)=2")
ok(abs((f6(np.array([1 + h]), -1)[0] - f6(np.array([1 - h]), -1)[0])/(2*h) - 3) < 1e-6, "P06(1) slope 3")
# (2) two distinct extreme points <=> 0<a<1/2; then f(x1)+f(x2)=1/a+2a-2>0
def extremes(a):
    x = np.geomspace(1e-8, 1e8, 2000001)
    d = 1/np.sqrt(x) - a/x - a
    s = np.sign(d)
    idx = np.where(s[1:]*s[:-1] < 0)[0]
    return x[idx]
for a in [0.05, 0.2, 0.35, 0.49]:
    e = extremes(a)
    ok(len(e) == 2, f"P06(2) a={a} two extreme points")
    t1, t2 = (1 - math.sqrt(1 - 4*a*a))/(2*a), (1 + math.sqrt(1 - 4*a*a))/(2*a)
    val = f6(np.array([t1*t1]), a)[0] + f6(np.array([t2*t2]), a)[0]
    ok(abs(val - (1/a + 2*a - 2)) < 1e-9 and val > 0, f"P06(2) a={a} f(x1)+f(x2)=1/a+2a-2>0")
for a in [-1, 0, 0.5, 0.7]:
    ok(len(extremes(a)) < 2, f"P06(2) a={a} fewer than two extreme points")
# (3) a=1, g(x)=2sqrt(x)-ln x-1, a_{n+1}=g(a_n), a_1 in (0,1): a_n + a_{n+2} > 2a_{n+1} for n>=2
import mpmath as mp
mp.mp.dps = 1200
g = lambda x: 2*mp.sqrt(x) - mp.log(x) - 1
for a1 in ['0.001', '0.1', '0.5', '0.9', '0.999']:
    seq = [mp.mpf(a1)]
    for _ in range(7):
        seq.append(g(seq[-1]))
    ok(all(v > 1 for v in seq[1:]), f"P06(3) a1={a1} terms after the first exceed 1")
    ok(all(seq[k] > seq[k + 1] for k in range(1, 7)), f"P06(3) a1={a1} decreasing from n=2")
    ok(all(seq[n - 1] + seq[n + 1] > 2*seq[n] for n in range(2, 7)), f"P06(3) a1={a1} a_n+a_(n+2)>2a_(n+1)")
xs = np.linspace(1.0001, 100, 100000)
ok(np.all(1 - 1/np.sqrt(xs) + 1/xs > 0) and np.all((np.sqrt(xs) - 1)**2 + np.log(xs) > 0), "P06(3) h increasing, g(x)<x on (1,inf)")

print(f"Exercise08: all {passed} checks passed")
