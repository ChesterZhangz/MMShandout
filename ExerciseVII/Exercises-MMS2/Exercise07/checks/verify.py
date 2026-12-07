"""Independent checks for MMS2 Exercise 07 (函数与方程：构造函数).

Run: python3 checks/verify.py   (needs numpy, mpmath)
"""
import math
from fractions import Fraction as F
import numpy as np
import mpmath as mp

passed = 0
def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1

# P01 (2025金山一模 T8): all possible common differences give S13=52.
import sympy as sp
d=sp.symbols('d',real=True);a1=4-6*d
ok(sp.simplify(2*a1+3*(a1+10*d)-20)==0, "P01 all solutions parameterized")
ok(sp.simplify(sum(a1+(k-1)*d for k in range(1,14)))==52, "P01 exact sum for arbitrary d")
for dd in [F(-10),F(-1,3),F(0),F(3,7),F(20)]:
 aa=4-6*dd
 ok(sum(aa+(k-1)*dd for k in range(1,14))==52, f"P01 d={dd}")

# P02 (2021全国乙理 T12)  a=2ln1.01, b=ln1.02, c=sqrt(1.04)-1 :  b<c<a  (B)
mp.mp.dps = 40
A = 2*mp.log(mp.mpf('1.01')); B = mp.log(mp.mpf('1.02')); C = mp.sqrt(mp.mpf('1.04')) - 1
ok(B < C < A, "P02 b<c<a")
ok(not (A < B) and not (A < C), "P02 options A, C, D are false")
xs = np.linspace(1e-4, 1.9, 20000)
ok(np.all(1 + 4*xs - (1 + xs)**2 > 0), "P02 1+4x>(1+x)^2 on (0,2)")
ok(np.all((1 + 2*xs)**2 - (1 + 4*xs) > 0), "P02 (1+2x)^2>1+4x")

# P03 (2025闵行二模 T12): locate the global maximum of total preimage length.
u,m=sp.symbols('u m',real=True);g=u**3+m*u
ok(sp.simplify(g.subs(u,-u)+g)==0, "P03 odd cubic after translation")
ss=sp.symbols('ss',positive=True)
ok(sp.expand(g.subs({m:-3*ss**2,u:-ss}))==2*ss**3 and sp.expand(g.subs({m:-3*ss**2,u:ss}))==-2*ss**3, "P03 exact extrema")
ok(sp.solve(sp.Eq(2*ss**3,16),ss)==[2], "P03 extrema reach thresholds only at m=-12")
# In the connected branch the positive endpoint r satisfies m=16/r-r^2.
# Its boundary inequality factors exactly into (r-4)(r+2)^2.
r=sp.symbols('r',positive=True)
ok(sp.simplify(r*(16/r-r*r+12)+(r-4)*(r+2)**2)==0, "P03 connected-branch endpoint bound r<=4")
# Vieta gives alpha+gamma=-beta; add all three interval lengths independently.
a,b,c=sp.symbols('a b c',real=True)
length=(a+c)+(-b-b)+(c+a)
ok(sp.expand(length.subs(c,-a-b))==-4*b, "P03 disconnected-branch length from all endpoints")
ok(sp.expand(g.subs(u,-2))==-8-2*m, "P03 middle root in (-2,0) for m<-12")
# Independent numerical root partition of the actual inequality, including threshold.
def total_length(mm):
 boundaries=[]
 for level in (-16,16):
  for root in np.roots([1,0,float(mm),-level]):
   if abs(root.imag)<1e-6:boundaries.append(float(root.real))
 boundaries.sort();unique=[]
 for v in boundaries:
  if not unique or abs(v-unique[-1])>1e-6:unique.append(v)
 return sum(y-x for x,y in zip(unique,unique[1:]) if abs(((x+y)/2)**3+float(mm)*(x+y)/2)<=16+1e-8)
ok(abs(total_length(-12)-8)<1e-6, "P03 m=-12 total length 8")
for mm in [-100,-40,-27,-16,-12.01,-11.99,-8,-1,-.01]:
 tt=total_length(mm)
 ok(0<tt<8, f"P03 m={mm} length strictly below 8")

# P04 (2025黄浦一模 T16)  f'<0 on I, f(I) in I: odd/even subsequences strictly monotone, opposite directions
def run(fn, a1, N=40):
    s = [a1]
    for _ in range(N):
        s.append(fn(s[-1]))
    return s
def mono(seq):
    d = np.diff(seq)
    return 'inc' if np.all(d > 0) else ('dec' if np.all(d < 0) else 'none')
tests = [(lambda x: 1 - x/2, 0.0), (lambda x: 1 - x/2, 1.0), (math.cos, 0.3), (math.cos, 1.0),
         (lambda x: 1/(1 + x), 0.2), (lambda x: 1/(1 + x), 3.0)]
for fn, a1 in tests:
    s = run(fn, a1, 30)
    ok(len(set(s)) == len(s), "P04 sample terms distinct")
    ok({mono(s[0::2]), mono(s[1::2])} == {'inc', 'dec'}, "P04 opposite monotonicity")
s = [F(0)]
for _ in range(5):
    s.append(1 - s[-1]/2)
ok(s == [0, 1, F(1, 2), F(3, 4), F(5, 8), F(11, 16)], "P04 example terms")

# P05 (原创)  f(x)=x e^x ; a>0, a e^{ax} >= ln x for all x>0  <=>  a >= 1/e
fx = lambda x: x*np.exp(x)
xs = np.linspace(-10, 3, 130001)
i = np.argmin(fx(xs))
ok(abs(xs[i] + 1) < 1e-3 and abs(fx(xs[i]) + 1/math.e) < 1e-7, "P05(1) min -1/e at x=-1")
xs = np.concatenate([np.linspace(1e-4, 5, 200001), np.linspace(5, 200, 200001)])
holds = lambda a: np.min(a*np.exp(a*xs) - np.log(xs)) >= -1e-12
ok(holds(1/math.e) and holds(0.5) and holds(2.0), "P05(2) a>=1/e works")
ok(not holds(1/math.e - 0.01) and not holds(0.2), "P05(2) a<1/e fails")
ok(abs(np.max(np.log(xs)/xs) - 1/math.e) < 1e-8, "P05(2) max ln x/x = 1/e")
ok(np.allclose(xs*np.log(xs), fx(np.log(xs))), "P05(2) x ln x = f(ln x)")

# P06 (2025北京 T20)  f(0)=0, f'(x)=ln(1+x)/(1+x), x>-1  =>  f(x)=(ln(1+x))^2/2
f6 = lambda x: np.log1p(x)**2/2
fp6 = lambda x: np.log1p(x)/(1 + x)
xs = np.linspace(-0.99, 50, 500001)
h = 1e-6
ok(np.allclose((f6(xs[1:-1] + h) - f6(xs[1:-1] - h))/(2*h), fp6(xs[1:-1]), atol=1e-5), "P06 f'=ln(1+x)/(1+x)")
ok(abs(fp6(xs).max() - 1/math.e) < 1e-9 and abs(xs[np.argmax(fp6(xs))] - (math.e - 1)) < 1e-3, "P06(1) max f' = 1/e at e-1")
for a in [-0.9, -0.5, -0.2, -0.01]:
    xx = np.linspace(-0.999, 60, 600001)
    g = f6(xx) - (f6(a) + fp6(a)*(xx - a))
    ok(np.all(g[np.abs(xx - a) > 1e-3] > 0), f"P06(2) a={a} curve above tangent")
def ratio(a):
    fa, k = f6(a), fp6(a)
    x1 = a - fa/k
    x2 = a + fa*k
    return (2*a - x2 - x1)/(x2 - x1), k
vals = []
for a in np.concatenate([np.linspace(1e-4, 5, 20000), np.linspace(5, 1e6, 20000)]):
    r, k = ratio(a)
    ok_k = abs(r - (1 - k*k)/(1 + k*k)) < 1e-9
    if not ok_k:
        raise AssertionError("P06(3) ratio formula")
    vals.append(r)
vals = np.array(vals)
lo = (math.e**2 - 1)/(math.e**2 + 1)
ok(abs(vals.min() - lo) < 1e-6 and vals.max() < 1 and vals.max() > 0.999999, "P06(3) range [(e^2-1)/(e^2+1),1)")
ok(abs(ratio(math.e - 1)[0] - lo) < 1e-12, "P06(3) attained at a=e-1")

print(f"Exercise07: all {passed} checks passed")
