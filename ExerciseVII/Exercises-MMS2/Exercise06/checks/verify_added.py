#!/usr/bin/env python3
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-06-P07','EVII-M2-06-P08']
passed=0
def check(ok):
 global passed
 assert ok
 passed+=1
# P07: supplied significance threshold, compared exactly.
check(F(3468,1000)>F(2706,1000))
# P08: recover regression from the raw observations, not the printed formula.
x=[3,9,11,17];y=list(map(F,['2.4','3.4','3.8','5.2']))
xb=F(sum(x),4);yb=sum(y)/4
slope=sum((t-xb)*(z-yb) for t,z in zip(x,y))/sum((t-xb)**2 for t in x)
intercept=yb-slope*xb
check(slope==F(1,5) and intercept==F(17,10) and intercept+30*slope==F(77,10))
print(f'PASS {len(SOURCE_IDS)} added source IDs; {passed} independent checks')
