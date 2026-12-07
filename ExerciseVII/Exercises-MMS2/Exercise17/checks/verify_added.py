#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise17 basic short tasks."""
import sympy as s
import math
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-17-P07', 'EVII-M2-17-P08', 'EVII-M2-17-P09', 'EVII-M2-17-P10', 'EVII-M2-17-P11']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: direct interval intersection including excluded endpoints.
for x in [F(i,4) for i in range(-12,17)]:check(((-2<x<1) and (0<x<=3))==(0<x<1),f'P07 x={x}')
# P08: common point and uniqueness from reciprocal bases.
check(s.log(1,2)==0 and s.log(1,s.Rational(1,2))==0,'P08 log1=0')
x=s.symbols('x',positive=True)
check(s.simplify(s.log(x,s.Rational(1,2))+s.log(x,2))==0,'P08 reciprocal base relation')
# P09: exact solver plus included and excluded boundary points.
z=s.symbols('z',real=True)
check(s.solve_univariate_inequality(s.Abs(z-2)<=5,z,relational=False)==s.Interval(-3,7),'P09 exact solution interval')
for z in [F(-3),F(7),F(2),F(-13,4),F(29,4)]:
 check((abs(z-2)<=5)==(-3<=z<=7),f'P09 boundary check z={z}')
# P10: eliminate the recursive-looking definition using sign, then solve the whole inequality.
x=s.symbols('x',real=True)
check(s.solve_univariate_inequality(x*x-s.Abs(x)<=6,x,relational=False)==s.Interval(-3,3),'P10 whole solution interval')
check((-3)**2+(-3)==6 and 3**2-3==6,'P10 both boundary points included')
# P11: compare the union against every original option, exactly as sets.
union=s.Union(s.Interval.open(-1,3),s.Interval(2,s.oo))
options=[s.Interval.open(-1,s.oo),s.Interval.open(-s.oo,3),s.Interval(2,s.oo),s.Interval.Ropen(2,3)]
check([union==v for v in options]==[True,False,False,False],'P11 all four set options')
print(f"Exercise17 added: {passed} checks passed")
