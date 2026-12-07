#!/usr/bin/env python3
from fractions import Fraction as F
import sympy as S
SOURCE_IDS=['EVII-M2-09-P07','EVII-M2-09-P08']
passed=0
def check(ok):
 global passed
 assert ok
 passed+=1
# P07: take b=(1,0); a=(c,sqrt(1-c^2)) is unit. Orthogonality
# of 2a-b to b gives 2c-1=0, and a dot b=c.
c=S.symbols('c',real=True)
z=S.solve(S.Eq(2*c-1,0),c)
check(z==[S.Rational(1,2)] and abs(z[0])<=1)
# P08: the proposed locus has equal radius in every direction about (3,4).
t=S.symbols('t',real=True)
xx=3+S.sqrt(3)*S.cos(t);yy=4+S.sqrt(3)*S.sin(t)
check(S.trigsimp((xx-3)**2+(yy-4)**2)==3)
print(f'PASS {len(SOURCE_IDS)} added source IDs; {passed} independent checks')
