#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise16 basic short tasks."""
import sympy as s
import math
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-16-P07', 'EVII-M2-16-P08', 'EVII-M2-16-P09', 'EVII-M2-16-P10', 'EVII-M2-16-P11', 'EVII-M2-16-P12']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: direct coordinate projection and independent normalized dot product.
a=s.Matrix([310,118]);b=s.Matrix([0,2025]);unit=b/s.sqrt(b.dot(b))
check(unit==s.Matrix([0,1]),'P07 unit projection direction')
check(a.dot(unit)==118,'P07 signed scalar projection')
check((a-a.dot(unit)*unit).dot(unit)==0,'P07 perpendicular residual')
# P08: lateral area of the unfolded cylinder.
check(2*s.pi*1*2==4*s.pi,'P08 cylinder lateral area')
# P09: exact arithmetic sequence, term and direct sum agree.
d=F(17-2,5);terms=[F(2)+i*d for i in range(7)]
check(d==3 and terms[5]==17,'P09 given terms')
check(sum(terms)==77 and 7*(terms[0]+terms[-1])/2==77,'P09 sum')
# P10: independent cross-section integral of the rotation envelope.
x=s.symbols('x',real=True);r2=3*x*x
v=2*s.integrate(s.pi*r2,(x,0,1))
check(s.simplify(v-2*s.pi)==0,'P10 rotation volume')
A=s.Matrix([0,0,0]);B=s.Matrix([2,0,0]);C=s.Matrix([1,s.sqrt(3),0]);D=s.Matrix([1,s.sqrt(3)/3,2*s.sqrt(6)/3])
for U,V in [(A,B),(A,C),(A,D),(B,C),(B,D),(C,D)]:check(s.simplify((U-V).dot(U-V)-4)==0,'P10 regular tetrahedron edges')
# P11: all signs give distinct valid points, and all coordinates are forced.
from itertools import product
points=list(product([-1,1],[-2,2],[-3,3]))
check(len(set(points))==8,'P11 count')
check(all(abs(x)==1 and abs(y)==2 and abs(z)==3 for x,y,z in points),'P11 constraints')
# P12: cylinder cross-section integrated over its height.
z=s.symbols('z',real=True)
check(s.integrate(s.pi*s.sqrt(3)**2,(z,0,3))==9*s.pi,'P12 exact volume')
print(f"Exercise16 added: {passed} checks passed")
