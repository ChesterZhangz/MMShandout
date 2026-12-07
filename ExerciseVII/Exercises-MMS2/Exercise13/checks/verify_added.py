#!/usr/bin/env python3
"""Independent exact checks for the added basic short tasks in MMS2 Exercise13."""
import sympy as s
SOURCE_IDS = ['EVII-M2-13-P07', 'EVII-M2-13-P08', 'EVII-M2-13-P09', 'EVII-M2-13-P10']
passed=0
def check(condition, message):
    global passed
    assert condition, message
    passed+=1
# P07: axis-section right triangle and cone volume.
h=s.sqrt(s.Integer(2)**2-1)
check(s.simplify(h-s.sqrt(3))==0,'P07 height')
check(s.simplify(s.pi*h/3-s.sqrt(3)*s.pi/3)==0,'P07 volume')
# P08: perpendicular iff the dot product is zero; unique parameter.
x=s.symbols('x',real=True);dot=2*(-4)+2*x+3*2
check(s.solve(dot,x)==[1],'P08 unique lambda')
check(dot.subs(x,1)==0,'P08 substitution')
# P09: hyperbola parameters and eccentricity.
a2,b2=s.Integer(3),s.Integer(2);c=s.sqrt(a2+b2);e=c/s.sqrt(a2)
check(c**2==5,'P09 focal relation')
check(s.simplify(e-s.sqrt(15)/3)==0,'P09 eccentricity')
check(e>1,'P09 hyperbola eccentricity above1')
# P10: the two possible unit-vector directions both give the same tangent.
for sign in [-1,1]:
 c,si=s.Rational(3*sign,5),s.Rational(4*sign,5)
 check(c*c+si*si==1 and 3*si-4*c==0,'P10 unit and parallel')
 check(si/c==s.Rational(4,3),'P10 tangent in both directions')
print(f'Exercise13 added: {passed} checks passed')
