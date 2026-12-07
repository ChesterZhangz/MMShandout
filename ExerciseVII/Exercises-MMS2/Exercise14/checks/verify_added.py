#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise14 basic short tasks."""
import sympy as s
import math
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-14-P07', 'EVII-M2-14-P08', 'EVII-M2-14-P09', 'EVII-M2-14-P10', 'EVII-M2-14-P11']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: recover the circle center from both partial derivatives, then verify the line.
x,y=s.symbols('x y',real=True);circle=x*x-2*x+y*y
center=s.solve([s.diff(circle,x),s.diff(circle,y)],[x,y])
check(center=={x:1,y:0},'P07 center from gradient')
check((x-y-1).subs(center)==0,'P07 line passes through center')
check(s.diff(s.solve(x-y-1,y)[0],x)==1,'P07 line parallel to y=x')
check((x-y-1).subs({x:0,y:0})!=0,'P07 two lines distinct')
x=s.symbols('x',positive=True)
# P08: first-quadrant inclination and tangent.
check(0<s.atan(3)<s.pi/2 and s.tan(s.atan(3))==3,'P08 inclination')
# P09: exact foot on the line and reciprocal distance bound attained.
foot=s.Matrix([-s.Rational(1,2),-s.Rational(1,2)]);center=s.Matrix([1,1])
check(sum(foot)+1==0,'P09 foot on line')
check((center-foot).dot(s.Matrix([1,-1]))==0,'P09 perpendicular to line')
d=s.sqrt((center-foot).dot(center-foot))
check(s.simplify(d-3/s.sqrt(2))==0 and d>1,'P09 all P outside circle')
check(s.simplify(1/d-s.sqrt(2)/3)==0,'P09 max cosine')
# P10: both directions and each choice explicitly.
angles=[s.pi/6,5*s.pi/6]
p=[s.sin(s.pi-a)==s.Rational(1,2) for a in angles];q=[s.cos(a)==s.sqrt(3)/2 for a in angles]
sufficient=all(not aa or bb for aa,bb in zip(p,q));necessary=all(not bb or aa for aa,bb in zip(p,q))
truth=[sufficient and necessary,sufficient and not necessary,necessary and not sufficient,not necessary and not sufficient]
check(truth==[False,False,True,False],'P10 all four condition options')
# P11: derivative slope and an independent difference quotient.
t,h=s.symbols('t h',real=True);g=2/(t-1)
check(s.diff(g,t).subs(t,3)==-s.Rational(1,2),'P11 derivative slope')
check(s.limit((g.subs(t,3+h)-g.subs(t,3))/h,h,0)==-s.Rational(1,2),'P11 difference quotient')
print(f"Exercise14 added: {passed} checks passed")
