"""Independent checks for MMS2 Exercise 09 (数形结合：代数式的几何意义).

Run: python3 checks/verify.py   (needs numpy)
"""
import math
import numpy as np

passed = 0
def ok(cond, msg):
    global passed
    assert cond, msg
    passed += 1

th = np.linspace(0, 2*np.pi, 720001)

# P01 (2026北京 T6)  a=(-3,0), |a-b|=1  =>  |b| in [2,4]
nb = np.hypot(-3 + np.cos(th), np.sin(th))
ok(abs(nb.min() - 2) < 1e-9 and abs(nb.max() - 4) < 1e-9, "P01 |b| in [2,4]")

# P02 (2026上海春考 T9)  |z|=2, m>1, min|z-i| = min|z-m|  =>  m=3
zx, zy = 2*np.cos(th), 2*np.sin(th)
ok(abs(np.hypot(zx, zy - 1).min() - 1) < 1e-9, "P02 min|z-i|=1")
dm = lambda m: np.hypot(zx - m, zy).min()
ok(abs(dm(3) - 1) < 1e-9, "P02 m=3 works")
ms = np.linspace(1.01, 10, 899)
vals = np.array([abs(dm(m) - 1) for m in ms])
ok(np.all(vals[np.abs(ms - 3) > 0.02] > 1e-3), "P02 unique m=3 on (1,inf)")

# P03 (2025北京 T10)  |OA|=|OB|=sqrt2, |AB|=2, C(3,4): |2CA+AB| in [8,12]
vals = []
C = np.array([3.0, 4.0])
for t in np.linspace(0, 2*np.pi, 20001):
    A = math.sqrt(2)*np.array([math.cos(t), math.sin(t)])
    for s in (1, -1):
        B = math.sqrt(2)*np.array([math.cos(t + s*math.pi/2), math.sin(t + s*math.pi/2)])
        assert abs(np.linalg.norm(A - B) - 2) < 1e-12
        vals.append(np.linalg.norm(2*(A - C) + (B - A)))
vals = np.array(vals)
ok(abs(vals.min() - 8) < 1e-6 and abs(vals.max() - 12) < 1e-6, "P03 range [8,12]")

# P04 (2024崇明一模 T12)  a^2-ab+1=0, c^2+d^2=1, a,b,c,d>0
a = np.linspace(1e-3, 10, 2000001)
b = a + 1/a
r = np.hypot(a, b)
best = (r - 1)**2           # nearest point on the circle lies on segment OP (first quadrant)
i = np.argmin(best)
mn = (math.sqrt(2 + 2*math.sqrt(2)) - 1)**2
ok(abs(best.min() - mn) < 1e-9, "P04(1) minimum value")
ok(abs(a[i]*b[i] - (1 + math.sqrt(2)/2)) < 1e-4, "P04(2) ab = 1+sqrt2/2")
# brute force including the circle variable
aa = np.linspace(0.3, 2, 1701); tt = np.linspace(1e-4, np.pi/2 - 1e-4, 1571)
A, T = np.meshgrid(aa, tt)
D = (A - np.cos(T))**2 + (A + 1/A - np.sin(T))**2
ok(abs(D.min() - mn) < 1e-4, "P04 brute force")

# P05 (2025嘉定一模 T12)  min (|x1+y1-1|+|x2+y2-1|)/sqrt2 = (sqrt6-sqrt2)/4
t = np.linspace(0, 2*np.pi, 2000001)
def S(t, s):
    return (np.abs(np.cos(t) + np.sin(t) - 1) + np.abs(np.cos(t + s) + np.sin(t + s) - 1))/math.sqrt(2)
v = np.minimum(S(t, np.pi/3), S(t, -np.pi/3))
r0 = (math.sqrt(6) - math.sqrt(2))/4
ok(abs(v.min() - r0) < 1e-9, "P05 minimum (sqrt6-sqrt2)/4")
ok(abs(S(np.array([0.0]), np.pi/3)[0] - r0) < 1e-12, "P05 attained at A(1,0), B(1/2,sqrt3/2)")
u = np.sin(t); w = np.sin(t + np.pi/3)
ok(np.allclose(u*u - u*w + w*w, 0.75), "P05 u^2-uv+v^2=3/4")
s = math.sqrt(2)/2
Q = lambda x, y: x*x - x*y + y*y
ok(abs(Q(s + r0, s) - 0.75) < 1e-12 and Q(s - r0, s) < 0.75 and Q(s, s - r0) < 0.75, "P05 vertex values")

# P06 (原创)  f=sqrt(x^2+2x+2)+sqrt(x^2-4x+8): min 3sqrt2 at 0;  g=difference: range [-sqrt10, 3)
x = np.linspace(-200, 200, 4000001)
PA = np.sqrt(x*x + 2*x + 2); PB = np.sqrt(x*x - 4*x + 8)
f = PA + PB; g = PA - PB
ok(abs(f.min() - 3*math.sqrt(2)) < 1e-9 and abs(x[np.argmin(f)]) < 1e-3, "P06(1) min 3sqrt2 at 0")
ok(abs(g.min() + math.sqrt(10)) < 1e-9 and abs(x[np.argmin(g)] + 4) < 1e-3, "P06(2) min -sqrt10 at -4")
ok(np.all(g < 3), "P06(2) g<3")
ok(np.allclose(g, (6*x - 6)/(PA + PB)), "P06(2) g=(6x-6)/(PA+PB)")
xx = x[x >= 2]
ok(np.all(np.sqrt(xx*xx + 2*xx + 2) + np.sqrt(xx*xx - 4*xx + 8) <= 2*xx + 2 + 1e-9), "P06(2) PA+PB<=2x+2 for x>=2")
ok(math.sqrt(1e12 + 2e6 + 2) - math.sqrt(1e12 - 4e6 + 8) > 2.99999, "P06(2) g -> 3")

print(f"Exercise09: all {passed} checks passed")
