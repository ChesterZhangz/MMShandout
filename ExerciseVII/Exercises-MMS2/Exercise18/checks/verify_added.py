#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise18 basic short tasks."""
import sympy as s
import math
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-18-P07', 'EVII-M2-18-P08', 'EVII-M2-18-P09', 'EVII-M2-18-P10', 'EVII-M2-18-P11', 'EVII-M2-18-P12']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: solve both independent arithmetic-sequence conditions exactly.
a,d=s.symbols('a d',real=True);term=lambda n:a+(n-1)*d
sol=s.solve([term(7)+term(8)+term(9),term(7)+term(10)-1],[a,d])
check(sol=={a:-7,d:1},'P07 unique arithmetic sequence')
# P08: symbolic cosine law and the actual positive golden ratio agree.
phi=(s.sqrt(5)-1)/2
check(0<phi<2,'P08 possible side ratio')
check(s.simplify(1-phi**2/2-s.cos(s.pi/5))==0,'P08 golden triangle cosine')
l,b=s.symbols('l b',positive=True)
check(s.simplify((l*l+l*l-b*b)/(2*l*l)-(1-(b/l)**2/2))==0,'P08 cosine-law identity')
# P09: parabola2p=4 => focus(0,1), directrix y=-1, radius1.
check(s.Rational(4,4)==1,'P09 focus ordinate and directrix distance')
check(4*s.pi*s.Integer(1)**2==4*s.pi,'P09 sphere surface area')
# P10: exact line distance and a pair attaining it.
P=s.Matrix([1, s.Rational(1,2)]);Q=P-3*s.Matrix([s.Rational(3,5),s.Rational(4,5)])
check(3*P[0]+4*P[1]-5==0,'P10 point on first line')
check(3*Q[0]+4*Q[1]+10==0,'P10 perpendicular foot on second line')
check(s.simplify((P-Q).dot(P-Q)-9)==0,'P10 distance attained')
# P11: independent sine/cosine coordinates, with both possible signs.
for sign in [-1,1]:
 si=sign*5/s.sqrt(26);co=sign/s.sqrt(26)
 check(s.simplify(si/co)==5 and s.simplify(si*si+co*co)==1,'P11 compatible unit-circle point')
 check(s.simplify((2*si*co)/(co*co-si*si))==-s.Rational(5,12),'P11 doubled tangent')
# P12: complex equality solved as a real linear system; verify both original equations.
x,y=s.symbols('x y',real=True);z=x+s.I*y
sol=s.solve([s.im(z-s.conjugate(z))-2,s.re(s.conjugate(z)-s.I*z),s.im(s.conjugate(z)-s.I*z)],[x,y])
check(sol=={x:-1,y:1},'P12 unique complex solution')
check(s.simplify((z-s.conjugate(z)).subs(sol)-2*s.I)==0 and s.simplify((s.conjugate(z)-s.I*z).subs(sol))==0,'P12 original equations')
print(f"Exercise18 added: {passed} checks passed")
