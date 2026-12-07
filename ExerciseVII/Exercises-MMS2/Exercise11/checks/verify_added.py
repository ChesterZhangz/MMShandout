#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise11 short tasks."""
import sympy as s
SOURCE_IDS=['EVII-M2-11-P07','EVII-M2-11-P08']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: Cauchy bound and explicit unit-circle endpoints, independently of phase shift.
u,v=s.symbols('u v',real=True)
check(s.expand(13*(u*u+v*v)-(2*u-3*v)**2-(3*u+2*v)**2)==0,'P07 Cauchy remainder')
for sign in [-1,1]:
 a=sign*2/s.sqrt(13);b=-sign*3/s.sqrt(13)
 check(s.simplify(a*a+b*b)==1,'P07 endpoint attainable on unit circle')
 check(s.simplify(2*a-3*b-sign*s.sqrt(13))==0,'P07 endpoint value')
check(s.sqrt(2**2+(-3)**2)==s.sqrt(13),'P07 amplitude')
# P08: symbolic derivative and independently the difference quotient at the given time.
t,h=s.symbols('t h',real=True);d=5*s.sin(t)-2*s.cos(t)
check(s.diff(d,t).subs(t,s.pi/2)==2,'P08 derivative at time')
check(s.limit((d.subs(t,s.pi/2+h)-d.subs(t,s.pi/2))/h,h,0)==2,'P08 instantaneous velocity limit')
print(f'Exercise11 added: {passed} checks passed')
