"""Independent checks for MMS2 Exercise 10 (数形结合：图像与参数).

Run: python3 checks/verify.py   (needs numpy)
"""
import math
from fractions import Fraction as F
import numpy as np

passed = 0
def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1

def count_roots(fun, lo, hi, n=400001, open_left=False, open_right=False):
    x = np.linspace(lo, hi, n)
    y = fun(x)
    s = np.sign(y)
    c = int(np.sum(s[1:]*s[:-1] < 0))
    zero_idx = np.where(s == 0)[0]
    for i in zero_idx:
        if (i == 0 and open_left) or (i == n - 1 and open_right):
            continue
        c += 1
    return c

# P01  f=sin(x+phi), 0<phi<2pi; shifting right by 3phi gives the reflection in the x-axis
x = np.linspace(-10, 10, 2001)
good = []
for k in range(1, 600000):
    phi = 2*math.pi*k/600000
    if np.max(np.abs(np.sin(x - 3*phi + phi) + np.sin(x + phi))) < 1e-9:
        good.append(phi)
ok(len(good) == 3, "P01 three values of phi")
ok(all(min(abs(g - v) for v in (math.pi/3, math.pi, 5*math.pi/3)) < 1e-9 for g in good), "P01 phi = pi/3, pi, 5pi/3")

# P02  f=sin(wx+phi), w>0, pi a period, max at pi/6: set of f(pi/3) = {-1,-1/2,1/2,1}
vals = set()
for k in range(1, 61):
    w = 2*k
    phi = math.pi/2 - w*math.pi/6
    xs = np.linspace(0, 2*math.pi, 4001)
    assert np.max(np.abs(np.sin(w*(xs + math.pi) + phi) - np.sin(w*xs + phi))) < 1e-9
    assert abs(math.sin(w*math.pi/6 + phi) - 1) < 1e-12
    vals.add(round(math.sin(w*math.pi/3 + phi), 9))
ok(vals == {-1.0, -0.5, 0.5, 1.0}, "P02 value set (option C)")
for w in [1, 3, 0.5, 2.5]:   # pi is not a period when w is not an even integer
    ok(np.max(np.abs(np.sin(w*(x + math.pi)) - np.sin(w*x))) > 1e-3, f"P02 w={w} not admissible")

# P03 (2025虹口一模 T17): independent exact ranges and equality-case checks.
import sympy as sp
from sympy.calculus.util import periodicity, function_range
z=sp.symbols('z',real=True);w=sp.symbols('w',positive=True)
ok(sp.solve(sp.Eq(periodicity(sp.sin(w*z),z),2*sp.pi),w)==[1], "P03(a) frequency from fundamental period")
ran=function_range(sp.sin(z)+sp.cos(z),z,sp.Interval(0,sp.pi/2))
ok(ran==sp.Interval(1,sp.sqrt(2)), "P03(a) exact maximum sqrt(2)")
angles=sp.solveset(sp.sin(2*z+sp.pi/3),z,domain=sp.Interval.open(0,sp.pi/2))
ok(angles==sp.FiniteSet(sp.pi/3), "P03(b) unique acute angle")
q=sp.symbols('q',positive=True)
product=sp.solve(sp.Eq(q*sp.cos(sp.pi/3),4),q)
ok(product==[8], "P03(b) side-length product from dot product")
bb=sp.symbols('bb',positive=True);cc=8/bb
square=sp.expand(bb**2+cc**2-2*bb*cc*sp.cos(sp.pi/3))
ok(function_range(square,bb,sp.Interval.open(0,sp.oo))==sp.Interval(8,sp.oo), "P03(b) exact lower bound for squared side")
side=2*sp.sqrt(2)
ok(side**2*sp.cos(sp.pi/3)==4 and sp.sin(2*(sp.pi/3+sp.pi/6))==0 and side+side>side, "P03(b) equilateral equality case meets all constraints")
# P04  f=(x-1)^3 (0<=x<2), 2/x (x>=2); f(x)=kx has two distinct real roots <=> 0<k<1/2
def f4(x):
    return np.where(x < 2, (x - 1)**3, 2/np.maximum(x, 1e-300))
def roots4(k):
    g = lambda x: f4(x) - k*x
    return count_roots(g, 0, 2 - 1e-12, 200001) + count_roots(g, 2, 400, 400001)
for k in [0.01, 0.1, 0.3, 0.49]:
    ok(roots4(k) == 2, f"P04 k={k} two roots")
for k in [0.5, 0.6, 1, 0.0, -0.5, -3]:
    ok(roots4(k) <= 1, f"P04 k={k} at most one root")
xx = np.linspace(0.01, 1.99, 10000)
ok(np.all(np.diff((xx - 1)**3/xx) > 0), "P04 q increasing on (0,2)")

# P05  f = sin(2pi x - 2pi a) (x<a), x^2-2(a+1)x+a^2+5 (x>=a): exactly 6 zeros in (0,inf) <=> 2<a<=3
def zeros5(a):
    a = F(a)
    # zeros of the sine part: x = a - j/2 with 0 < x < a
    j = 1
    s = 0
    while a - F(j, 2) > 0:
        s += 1
        j += 1
    # zeros of the quadratic part with x >= a (and x > 0)
    disc = 4*(a + 1)**2 - 4*(a*a + 5)
    q = 0
    if disc == 0:
        r = a + 1
        q = 1 if r >= a and r > 0 else 0
    elif disc > 0:
        sd = math.sqrt(float(disc))
        for r in ((2*float(a + 1) - sd)/2, (2*float(a + 1) + sd)/2):
            if r >= float(a) - 1e-12 and r > 0:
                q += 1
    return s + q
for a in ['21/10', '5/2', '27/10', '3', '201/100', '299/100']:
    ok(zeros5(a) == 6, f"P05 a={a} six zeros")
for a in ['2', '31/10', '1', '19/10', '7/2', '1/2']:
    ok(zeros5(a) != 6, f"P05 a={a} not six")
def zeros5num(a):
    g1 = lambda x: np.sin(2*np.pi*x - 2*np.pi*a)
    g2 = lambda x: x*x - 2*(a + 1)*x + a*a + 5
    xs = np.linspace(0, a, 400001)[1:-1]
    y = g1(xs); c = int(np.sum(np.sign(y[1:])*np.sign(y[:-1]) < 0))
    c += count_roots(g2, a, a + 20, 400001)
    return c
for a in [2.1, 2.7, 2.95]:
    ok(zeros5num(a) == 6, f"P05 numeric a={a}")
for a in [1.9, 3.2]:
    ok(zeros5num(a) != 6, f"P05 numeric a={a}")

# P06  f=x^2+mx-4e^{nx-1}; tangent at x=-1 is 4x+e^2 y+e^2+8=0  =>  m=2, n=1
e = math.e
m, n = 2, 1
f6 = lambda x: x*x + m*x - 4*np.exp(n*x - 1)
fp6 = lambda x: 2*x + m - 4*n*np.exp(n*x - 1)
ok(abs(f6(np.array([-1.0]))[0] - (-1 - 4/e**2)) < 1e-12, "P06(a) f(-1) on tangent line")
ok(abs(fp6(np.array([-1.0]))[0] + 4/e**2) < 1e-12, "P06(a) slope -4/e^2")
# uniqueness of integer n: (n+1)e^{-(n+1)} = 2e^{-2}
ints = [nn for nn in range(-50, 51) if abs((nn + 1)*math.exp(-(nn + 1)) - 2*math.exp(-2)) < 1e-12]
ok(ints == [1], "P06(a) n=1 unique integer")
ok(count_roots(fp6, -30, 10) == 2, "P06(b) two extreme points")
for k in [0.01, 0.1, 0.5, 1, 2, 4/e, 3, 10, 100]:
    g = lambda x, k=k: f6(x) - (k*x - 1)
    ok(count_roots(g, -400, 40, 2000001) == 1, f"P06(c) k={k} one intersection")
xs = np.linspace(-60, -1e-6, 600001)
u = (xs + 1)**2 - 4*np.exp(xs - 1)
q = u/xs
ok(np.all(np.diff(q) > 0), "P06(c) q increasing on (-inf,0)")
xs = np.linspace(1e-6, 40, 400001)
ok(np.all((xs + 1)**2 - 4*np.exp(xs - 1) <= 1e-12), "P06(c) (x+1)^2<=4e^{x-1} for x>0")

print(f"Exercise10: all {passed} checks passed")
