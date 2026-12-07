#!/usr/bin/env python3
from fractions import Fraction as F
from itertools import product, combinations
SOURCE_IDS=['EVII-M2-03-P07', 'EVII-M2-03-P08', 'EVII-M2-03-P09', 'EVII-M2-03-P10']
passed=0
def check(ok):
 global passed
 assert ok
 passed+=1
# P07: enumerate 1000 apples with the prescribed base and freshness counts.
apples=[True]*540+[False]*60+[True]*340+[False]*60
check(F(sum(apples),len(apples))==F(22,25))
# P08: test all four proposed pairs.
E={1,3,5};G={3,6};H={4};V={2,4,6}
check([bool(a&b) for a,b in [(E,V),(V,G),(E,H),(G,H)]]==[False,True,False,False])
# P09: all birth-order strings; compare each multiple-choice proposition.
ind=[]
for n in (2,3):
 w=list(product((0,1),repeat=n))
 A={z for z in w if 0<sum(z)<n};B={z for z in w if sum(z)<=1}
 ind.append(F(len(A&B),len(w))==F(len(A),len(w))*F(len(B),len(w)))
opts=[(True,True),(False,True),(True,False),(False,False)]
check([tuple(ind)==o for o in opts]==[False,True,False,False])
# P10: distinguish the two balls bearing each label before sampling.
balls=[(label,copy) for label in range(1,5) for copy in (0,1)]
w=list(combinations(balls,2));A=[z for z in w if sum(t[0] for t in z)>5]
check(F(sum(min(t[0] for t in z)==2 for z in A),len(A))==F(2,5))
print(f'PASS {len(SOURCE_IDS)} added source IDs; {passed} independent checks')
