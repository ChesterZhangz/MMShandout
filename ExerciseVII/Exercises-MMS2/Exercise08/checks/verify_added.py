#!/usr/bin/env python3
"""Independent checks for the added MMS2 Exercise08 exam questions.

IDs refer to stable provenance identities, not the changing printed ordinal.
Numerical checks supplement the explicit range and minimum proofs in the book.
"""
from fractions import Fraction as F
import math
import sympy as s

SOURCE_IDS = [f'EVII-M2-08-P{i:02}' for i in range(7, 14)]
passed = 0


def check(condition, message):
    global passed
    assert condition, message
    passed += 1


# P07: independent Cartesian expansion and a realizable pair of complex numbers.
x = s.symbols('x', real=True)
a,b,c,d=s.symbols('a b c d',real=True)
plus=(a+c)**2+(b+d)**2
minus=(a-c)**2+(b-d)**2
check(s.expand(plus+minus-2*(a*a+b*b+c*c+d*d))==0,'P07 parallelogram identity')
check(2*1**2+2*2**2-7==3,'P07 nonnegative modulus square')
z1=s.Integer(1);z2=-1+s.sqrt(3)*s.I
for value,target in [(z1,1),(z2,2),(z1-z2,s.sqrt(7)),(z1+z2,s.sqrt(3))]:
    check(s.simplify(s.Abs(value)-target)==0,'P07 feasible original conditions and sum')

# P08: determinant candidates and full coefficient triples distinguish coincidence.
m=s.symbols('m',real=True)
check(set(s.solve(2-m*(1+m),m))=={-2,1},'P08 all determinant roots')
check(s.Matrix([[1,2],[1,2]]).det()==0 and s.Matrix([[1,2,-1],[1,2,8]]).rank()==2,'P08 m1 distinct parallel lines')
check(s.Matrix([[1,-1,-4],[-2,2,8]]).rank()==1,'P08 minus2 coincident and rejected')

# P09: subtraction of finite sums avoids dividing by q-1.
q = s.symbols('q', real=True)
sum3 = 1+q+q**2
sum4 = sum3+q**3
check(s.expand(sum4-sum3) == q**3, 'P09 partial-sum difference')
check(s.solve_univariate_inequality(q**3 < 0, q).as_set() == s.Interval.open(-s.oo, 0),
      'P09 exact parameter range')
for value in [F(-7), F(-1), F(-1, 100), F(1, 100), F(1), F(7)]:
    check((sum3.subs(q, value) > sum4.subs(q, value)) == (value < 0), 'P09 both directions')

# P10: the angle range fixes the positive sine and the denominator is nonzero.
cosine, sine = -F(3, 5), F(4, 5)
check(cosine*cosine+sine*sine == 1 and sine > 0, 'P10 trigonometric constraints')
check(cosine+sine == F(1, 5), 'P10 denominator is positive')
check((sine-cosine)/(cosine+sine) == 7, 'P10 tangent after subtraction')
check(abs(math.tan(math.acos(-3/5)-math.pi/4)-7) < 1e-12, 'P10 direct angle check')

# P11: derive and solve the intersection equation independently.
circle = x*x+(x+1)**2-4*x-2*(x+1)
check(s.expand(circle) == 2*x*x-4*x-1, 'P11 elimination')
roots = s.solve(circle, x)
check(len(roots) == 2 and roots[0] != roots[1], 'P11 two real intersections')
for root in roots:
    check(s.simplify(circle.subs(x, root)) == 0, 'P11 substitution in original circle')
distance = s.sqrt(2*(roots[1]-roots[0])**2)
check(s.simplify(distance-2*s.sqrt(3)) == 0, 'P11 chord length')

# P12: classify the domain before solving the two branches.
root=s.log(3)/s.log(2)
check(root>1 and s.simplify(2**root-1-2)==0,'P12 exponential branch root')
check(3>1,'P12 linear-branch candidate rejected by its domain')
check(s.Rational(3)-1==2,'P12 rejected root solves only the linear formula')
# P13: one correct option; each wrong alternative has a specific obstruction.
u,v=s.symbols('u v',real=True)
check(s.expand((-x)**3+x**3)==0,'P13 A odd')
check(s.expand((v-u)*(u*u+u*v+v*v)-(v**3-u**3))==0,'P13 A monotonicity factorization')
check(s.expand((u+v/2)**2+3*v*v/4-(u*u+u*v+v*v))==0,'P13 A positive quadratic identity')
check(s.exp(0)!=0,'P13 B not odd at zero')
check(not s.Interval.open(0,s.oo).contains(-1) and s.Interval.open(0,s.oo).contains(1),'P13 C domain not symmetric')
check(s.sin(s.pi/2)>s.sin(3*s.pi/2),'P13 D counterexample to increasing')

print(f'Exercise08 added: {passed} checks passed')
