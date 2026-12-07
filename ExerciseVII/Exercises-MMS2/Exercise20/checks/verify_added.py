#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise20 basic short tasks."""
import sympy as s
import math
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-20-P07', 'EVII-M2-20-P08', 'EVII-M2-20-P09', 'EVII-M2-20-P10', 'EVII-M2-20-P11', 'EVII-M2-20-P12']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: logarithm identity with exact numeric constants and positive denominator.
a=s.log(9)/s.log(18);b=s.log(5)/s.log(18)
check(s.simplify(s.expand_log(s.log(45),force=True)-s.expand_log(s.log(9)+s.log(5),force=True))==0,'P07 numerator identity')
check(s.simplify(s.expand_log(s.log(36),force=True)-s.expand_log(2*s.log(18)-s.log(9),force=True))==0,'P07 denominator identity')
check(2-a>0,'P07 nonzero denominator')
check(abs(float((a+b)/(2-a)-s.log(45)/s.log(36)))<1e-12,'P07 value')
# P08: independent direct least-squares slope and sample center.
xs=list(map(F,[6,8,9,10,12]));ys=list(map(F,[6,5,4,3,2]));mx=sum(xs)/5;my=sum(ys)/5
check(mx==9 and my==4,'P08 center')
Sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys));Sxx=sum((x-mx)**2 for x in xs)
check(Sxy==-14 and Sxx==20,'P08 exact centered sums')
check(Sxy/Sxx==F(-7,10) and my-(Sxy/Sxx)*mx==F(103,10),'P08 slope and intercept')
# P09: both possible root assignments give the same arithmetic middle term.
roots=[2-s.sqrt(2),2+s.sqrt(2)]
for u,v in [roots,roots[::-1]]:
 d=(v-u)/4;first=u-2*d
 check(s.simplify(first+4*d-2)==0,'P09 either zero-point order')
# P10: exact double-angle identity and both possible sine quadrants.
x=s.symbols('x',real=True)
check(s.trigsimp(s.cos(2*x)-(1-2*s.sin(x)**2))==0,'P10 identity')
check(1-2*s.Rational(2,3)**2==s.Rational(1,9),'P10 exact answer')
# P11: actual division, real/imaginary parts, and squared modulus.
z=s.simplify((1+s.I)/s.I)
check(z==1-s.I,'P11 division')
check(s.simplify(z*s.conjugate(z))==2,'P11 squared modulus')
check(s.Abs(z)==s.sqrt(2),'P11 modulus')
# P12: a legitimate triangle, independent recovery from the law of sines.
B=s.acos(s.Rational(5,8));A=2*B;C=s.pi-A-B
check(A>0 and B>0 and C>0,'P12 triangle angles valid')
check(s.simplify(s.sin(A)/s.sin(B)-s.Rational(5,4))==0,'P12 side ratio')
check(s.cos(B)==s.Rational(5,8),'P12 requested cosine')
print(f"Exercise20 added: {passed} checks passed")
