#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise15 short tasks."""
import sympy as s
SOURCE_IDS=['EVII-M2-15-P07', 'EVII-M2-15-P08', 'EVII-M2-15-P09', 'EVII-M2-15-P10']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07 all triangle inequalities and the cosine law.
a,b,c=s.sqrt(21),s.Integer(4),s.Integer(5)
check(a+b>c and a+c>b and b+c>a,'P07 triangle exists')
check(s.simplify((b*b+c*c-a*a)/(2*b*c)-s.cos(s.pi/3))==0,'P07 angle')
# P08 bearing angle and unique positive root of the distance equation.
x=s.symbols('x',real=True)
check((80+40)*s.pi/180==2*s.pi/3,'P08 included angle')
pol=s.expand(4+x*x-4*x*s.cos(2*s.pi/3)-7)
check(s.solve(pol,x)==[-3,1],'P08 two roots')
check([a for a in s.solve(pol,x) if a>0]==[1],'P08 physical distance')
# P09 opposite-angle association and sine law.
A=s.pi-(45+105)*s.pi/180
check(A==s.pi/6,'P09 third angle')
check(s.simplify(5*s.sin(s.pi/4)/s.sin(A)-5*s.sqrt(2))==0,'P09 side')
# P10: inclination range fixes the quadrant before the angle subtraction.
theta=3*s.pi/4
check(0<=theta<s.pi and s.tan(theta)==-1,'P10 inclination')
check(s.simplify(s.sin(theta-s.pi/2)-s.sqrt(2)/2)==0,'P10 shifted sine')
print(f'Exercise15 added: {passed} checks passed')
