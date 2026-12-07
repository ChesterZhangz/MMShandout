#!/usr/bin/env python3
from fractions import Fraction as F
from math import ceil
from statistics import median
from collections import Counter
SOURCE_IDS=['EVII-M2-05-P07', 'EVII-M2-05-P08', 'EVII-M2-05-P09', 'EVII-M2-05-P10']
passed=0
def check(ok):
 global passed
 assert ok
 passed+=1
# P07: build the actual boundary sequence and count the covering intervals.
bounds=[F(303,2)+3*k for k in range(12)]
check(bounds[0]<=152 and bounds[10]<=184<bounds[11] and len(bounds)-1==11)
# P08: exact sorted-middle formula over every possible ordering of x.
# The two exterior order regions yield affine equations, checked at their roots.
from sympy import symbols, Eq, solve, Rational
x=symbols('x',real=True);regions=[(x<=8,9),( (x>=8)&(x<=10),(x+10)/2),(x>=10,10)]
ans=set()
for condition,med in regions:
 for root in solve(Eq((28+x)/4,med),x):
  if bool(condition.subs(x,root)):ans.add(root)
check(ans=={8,12} and all(F(28+int(z),4)==median([10,int(z),10,8]) for z in ans))
# P09: the 10th order statistic is exactly the qualifying threshold.
u=list(range(1,20));v=list(range(1,10))+[F(21,2)]+list(range(11,19))+[F(37,2)]
check(len(v)==19 and len(set(v))==19 and sum(u)==sum(v) and median(u)!=median(v))
# No mode for distinct scores. Translating scores preserves variance, changes the cutoff.
var=lambda w:sum((F(t)-F(sum(w),len(w)))**2 for t in w)/len(w)
w=[t+10 for t in u]
check(all(c==1 for c in Counter(u).values()) and var(w)==var(u) and median(w)!=median(u))
check(all((t>=median(v))==(t in sorted(v)[-10:]) for t in v))
# P10: read every leaf, preserving repeats and sample size.
leaves={1:[2,5],2:[0,2,3,3],3:[1,2,4,4,8,9],4:[5,5,5,7,7,8,8,9],5:[0,0,1,1,4,7,9],6:[1,7,8]}
w=sorted(10*s+l for s,row in leaves.items() for l in row)
check(len(w)==30 and w[ceil(F(3,4)*len(w))-1]==51)
print(f'PASS {len(SOURCE_IDS)} added source IDs; {passed} independent checks')
