#!/usr/bin/env python3
"""Exercise 16 checks: exam answers and key numerical conclusions (sympy)."""
import sympy as sp

n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1
    print('ok', m)

lam, mu, a, b, t = sp.symbols('lambda mu a b t', real=True)

# P01 2022上海高考T11: |a|=|b|=|c|=lam, a.b=0, a.c=2, b.c=1 -> lam = 5^(1/4)
L = sp.symbols('L', positive=True)
for eps in (1, -1):
    av = sp.Matrix([L, 0]); bv = sp.Matrix([0, eps*L])
    u, v = 2/L, 1/(eps*L)
    cv = sp.Matrix([u, v])
    ok(sp.simplify(av.dot(bv)) == 0 and sp.simplify(av.dot(cv) - 2) == 0 and sp.simplify(bv.dot(cv) - 1) == 0, 'P01 coordinates eps=%d' % eps)
    ok(sp.solve(sp.Eq(cv.dot(cv), L**2), L) == [5**sp.Rational(1, 4)], 'P01 lambda = 5^(1/4), eps=%d' % eps)
Lv = 5**sp.Rational(1, 4)
cv = sp.Matrix([2/Lv, 1/Lv])
ok(sp.simplify(cv.norm() - Lv) == 0, 'P01 |c| = lambda at lambda = 5^(1/4)')

# P02 2010上海高考T13: e1=(2,1), e2=(2,-1), OP = a e1 + b e2 on x^2/4 - y^2 = 1
P = a*sp.Matrix([2, 1]) + b*sp.Matrix([2, -1])
ok(sp.expand(P[0]**2/4 - P[1]**2) == 4*a*b, 'P02 x^2/4-y^2 = 4ab, answer 4ab=1')
P2 = a*sp.Matrix([2, -1]) + b*sp.Matrix([2, 1])
ok(sp.expand(P2[0]**2/4 - P2[1]**2) == 4*a*b, 'P02 symmetric under swapping E1,E2')
ok(all(abs(sp.Rational(1, 2)*x) == abs(y) for x, y in [(2, 1), (2, -1)]), 'P02 E1,E2 on asymptotes y=±x/2')

# P03 2026天津卷T14: a=(1,0), b=(1,t), t!=0; c = lam a + mu b = (lam+mu, mu t)
tt = sp.symbols('t', real=True, nonzero=True)
av = sp.Matrix([1, 0]); bv = sp.Matrix([1, tt])
ok(av.dot(bv) == 1 and sp.simplify(bv.norm()**2 - 1 - tt**2) == 0, 'P03 |a| = a.b = 1, |b|>1 iff t != 0')
c = lam*av + mu*bv
ok(sp.simplify(c[0] - (lam + mu)) == 0, 'P03 lam+mu is the x-coordinate of c')
sol = sp.solve(list(av + bv - c), [lam, mu], dict=True)
ok(len(sol) == 1 and sp.simplify(sol[0][lam] + sol[0][mu]) == 2, 'P03 first blank: lam+mu = 2')
s_ = sp.symbols('s', real=True)
expr = (2 - s_)**2 + tt**2*(1 - mu)**2 - 1   # |a+b-c|^2 - 1 with lam = s - mu
ok(sp.simplify(((av + bv - c).dot(av + bv - c) - 1).subs(lam, s_ - mu) - expr) == 0, 'P03 |a+b-c|=1 rewritten')
import random
for _ in range(200):
    tv = random.choice([-3, -1, -sp.Rational(1, 2), sp.Rational(1, 3), 2])
    sv = sp.Rational(random.randint(100, 300), 100)
    muv = 1 + sp.sqrt(1 - (2 - sv)**2)/tv
    assert sp.simplify(expr.subs({tt: tv, s_: sv, mu: muv})) == 0
ok(True, 'P03 every s in [1,3] is attained (200 samples)')
ok(all((2 - sv)**2 > 1 for sv in [sp.Rational(9, 10), sp.Rational(31, 10), 0, 4]), 'P03 s outside [1,3] impossible since (2-s)^2 <= 1')

# P04 basis theorem: Cramer formula
x1, y1, x2, y2, x3, y3 = sp.symbols('x1 y1 x2 y2 x3 y3')
D = x1*y2 - x2*y1
L = (x3*y2 - x2*y3)/D; Mu = (x1*y3 - x3*y1)/D
ok(sp.simplify(L*x1 + Mu*x2 - x3) == 0 and sp.simplify(L*y1 + Mu*y2 - y3) == 0, 'P05 Cramer solution')

# P05 min of 1/l + 4/m with l+m=1, l,m>0
f = 1/lam + 4/(1-lam)
crit = [c for c in sp.solve(sp.diff(f, lam), lam) if c.is_real and 0 < c < 1]
ok(crit == [sp.Rational(1, 3)] and f.subs(lam, sp.Rational(1, 3)) == 9, 'P05 min 9 at lambda=1/3, mu=2/3')
ok(sp.limit(f, lam, 0, '+') == sp.oo and sp.limit(f, lam, 1, '-') == sp.oo, 'P05 f->oo at ends, so 9 is global min')
ok(sp.Rational(2, 3) / sp.Rational(1, 3) == 2, 'P05 AP/PB = 2')

# P06 |OA|=|OB|=1, OA.OB=-1/2, P on unit circle: max lam+mu = 2, attained only at (1,1)
q = lam**2 - lam*mu + mu**2 - 1
sols = sp.solve([q, lam + mu - 2], [lam, mu], dict=True)
ok(sols == [{lam: 1, mu: 1}], 'P06 lam+mu=2 meets circle only at (1,1)')
s = sp.symbols('s', real=True)
ok(sp.solve([q, lam + mu - s], [lam, mu], dict=True) != [] , 'P06 symbolic system solvable')
disc = sp.discriminant(sp.expand(q.subs(mu, s - lam)), lam)
ok(sp.solve(sp.Eq(disc, 0), s) == [-2, 2] and disc.subs(s, 3) < 0 and disc.subs(s, 0) > 0, 'P06 lam+mu ranges over [-2,2]')
# concrete model: OA=(1,0), OB=(-1/2, sqrt3/2)
OA = sp.Matrix([1, 0]); OB = sp.Matrix([-sp.Rational(1, 2), sp.sqrt(3)/2])
ok(OA.dot(OB) == -sp.Rational(1, 2) and sp.simplify((OA + OB).norm()) == 1, 'P06 OA+OB is on the unit circle')

# E01 circumcenter: AB=2, AC=3, angle A = pi/3; AO = lam AB + mu AC with lam=1/6, mu=4/9
A0 = sp.Matrix([0, 0]); B0 = sp.Matrix([2, 0]); C0 = sp.Matrix([sp.Rational(3, 2), 3*sp.sqrt(3)/2])
ox, oy = sp.symbols('ox oy', real=True)
Osol = sp.solve([(ox-A0[0])**2+(oy-A0[1])**2-(ox-B0[0])**2-(oy-B0[1])**2,
                 (ox-A0[0])**2+(oy-A0[1])**2-(ox-C0[0])**2-(oy-C0[1])**2], [ox, oy], dict=True)[0]
O0 = sp.Matrix([Osol[ox], Osol[oy]])
ok(sp.simplify((C0-A0).norm()-3) == 0 and sp.simplify((B0-A0).dot(C0-A0)-3) == 0, 'E01 AC=3, AB.AC=3 (angle pi/3)')
ok(sp.simplify(O0.dot(B0) - 2) == 0 and sp.simplify(O0.dot(C0) - sp.Rational(9, 2)) == 0, 'E01 AO.AB=2, AO.AC=9/2')
sol = sp.solve([4*lam+3*mu-2, 3*lam+9*mu-sp.Rational(9, 2)], [lam, mu])
ok(sol == {lam: sp.Rational(1, 6), mu: sp.Rational(4, 9)}, 'E01 linear system gives lam=1/6, mu=4/9')
ok(sp.simplify(O0 - (sp.Rational(1, 6)*B0 + sp.Rational(4, 9)*C0)) == sp.zeros(2, 1), 'E01 AO = AB/6 + 4AC/9 checked by coordinates')

# E02 regular hexagon side 1, P in triangle CDE, AP = lam AB + mu AF: lam+mu in [3,4]
r3 = sp.sqrt(3)
AB_ = sp.Matrix([1, 0]); AF_ = sp.Matrix([-sp.Rational(1, 2), r3/2])
Cc = sp.Matrix([sp.Rational(3, 2), r3/2]); Dd = sp.Matrix([1, r3]); Ee = sp.Matrix([0, r3])
nn = sp.Matrix([1, r3])
ok(nn.dot(AB_) == 1 and sp.simplify(nn.dot(AF_) - 1) == 0, 'E02 n.AB = n.AF = 1')
ok(sp.simplify((Cc-AB_).norm()-1) == 0 and sp.simplify((Dd-Cc).norm()-1) == 0 and sp.simplify((Ee-Dd).norm()-1) == 0, 'E02 hexagon side lengths')
def coeffs(Pt):
    r = sp.solve(list(lam*AB_ + mu*AF_ - Pt), [lam, mu])
    return sp.simplify(r[lam]), sp.simplify(r[mu])
vals = {k: coeffs(v) for k, v in (('C', Cc), ('D', Dd), ('E', Ee))}
ok(vals == {'C': (2, 1), 'D': (2, 2), 'E': (1, 2)}, 'E02 (lam,mu) at C,D,E = (2,1),(2,2),(1,2)')
ok([sum(vals[k]) for k in 'CDE'] == [3, 4, 3], 'E02 lam+mu = 3,4,3 at C,D,E')
import random
random.seed(1)
lo, hi = 10, -10
for _ in range(2000):
    u_, v_ = random.random(), random.random()
    if u_ + v_ > 1: u_, v_ = 1-u_, 1-v_
    Pt = Cc + u_*(Dd-Cc) + v_*(Ee-Cc)
    s_ = float(nn.dot(Pt))
    lo, hi = min(lo, s_), max(hi, s_)
ok(lo >= 3-1e-9 and hi <= 4+1e-9 and lo < 3.05 and hi > 3.95, 'E02 sampled lam+mu over triangle CDE lies in [3,4]')
ok(min(vals['C'][0], vals['D'][0], vals['E'][0]) + min(vals['C'][1], vals['D'][1], vals['E'][1]) == 2, 'E02 naive sum of separate minima is 2 (not attained)')

# Round 5 guided parts.
# P04(a): b = k a  =>  D = 0;  D = 0, x1 != 0  =>  b = (x2/x1) a
k_ = sp.symbols('k')
ok(sp.expand(x1*(k_*y1) - (k_*x1)*y1) == 0, 'P04(a) b = k a gives D = 0')
ok(sp.simplify((x2/x1)*y1 - y2 - (x2*y1 - x1*y2)/x1) == 0, 'P04(a) with D = 0, (x2/x1) y1 = y2')
# P04(b): elimination  y2*eq1 - x2*eq2 = lam*D - (x3 y2 - x2 y3);  x1*eq2 - y1*eq1 = mu*D - (x1 y3 - x3 y1)
eq1 = lam*x1 + mu*x2 - x3; eq2 = lam*y1 + mu*y2 - y3
ok(sp.expand(y2*eq1 - x2*eq2 - (lam*D - (x3*y2 - x2*y3))) == 0, 'P04(b) elimination of mu gives lam*D')
ok(sp.expand(x1*eq2 - y1*eq1 - (mu*D - (x1*y3 - x3*y1))) == 0, 'P04(b) elimination of lam gives mu*D')
# P05(a): OP = (1-t)OA + tOB with OA, OB independent forces lam = 1-t, mu = t (generic coordinates)
OA_ = sp.Matrix([2, 1]); OB_ = sp.Matrix([-1, 3]); tt_ = sp.symbols('tt')
sol = sp.solve(list(lam*OA_ + mu*OB_ - ((1-tt_)*OA_ + tt_*OB_)), [lam, mu], dict=True)
ok(sol == [{lam: 1 - tt_, mu: tt_}], 'P05(a) coefficients are 1-t and t')
# P06(a): OP = (lam/k) OA' + (mu/k) OB' with OA' = k OA, OB' = k OB
kk = sp.symbols('kk', nonzero=True)
ok(sp.simplify((lam/kk)*(kk*OA_) + (mu/kk)*(kk*OB_) - (lam*OA_ + mu*OB_)) == sp.zeros(2, 1), 'P06(a) rewriting in the scaled basis')
ok(sp.simplify((kk*OA_)[0]*(kk*OB_)[1] - (kk*OB_)[0]*(kk*OA_)[1] - kk**2*(OA_[0]*OB_[1] - OB_[0]*OA_[1])) == 0, 'P06(a) scaled basis stays independent (D scales by k^2)')

print(n, 'checks passed')
