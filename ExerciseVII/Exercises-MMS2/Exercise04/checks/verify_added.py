#!/usr/bin/env python3
from fractions import Fraction as F
from math import comb
import sympy as S
SOURCE_IDS=['EVII-M2-04-P07', 'EVII-M2-04-P08', 'EVII-M2-04-P09', 'EVII-M2-04-P10', 'EVII-M2-04-P11']
passed=0
def check(ok):
 global passed
 assert ok
 passed+=1
# P07: use a ten-point equiprobable sample space.
w=[5]*2+[6]*3+[7]*5
check(F(sum(w),len(w))==F(63,10))
# P08: solve the probability and mean constraints exactly.
a,b=S.symbols('a b',real=True);z=S.solve([a+b-S.Rational(7,10),-a+b-S.Rational(1,2)],(a,b))
check(z=={a:S.Rational(1,10),b:S.Rational(3,5)} and all(0<=v<=1 for v in z.values()))
# P09: direct central-moment calculation on four equiprobable atoms.
w=[-1,0,1,1];m=F(sum(w),len(w));v=sum((F(t)-m)**2 for t in w)/len(w)
check(v==F(11,16))
# P10: solve the two moments, then verify via the exact binomial law.
n,p=S.symbols('n p',positive=True);z=S.solve([n*p-30,n*p*(1-p)-20],(n,p),dict=True)
check(z==[{n:90,p:S.Rational(1,3)}])
prob=[F(comb(90,k)*2**(90-k),3**90) for k in range(91)]
m=sum(k*q for k,q in enumerate(prob));v=sum((k-m)**2*q for k,q in enumerate(prob))
check(sum(prob)==1 and m==30 and v==20)
# P11: exact variance of the complete 4000-score finite population.
w=[5]*2400+[0]*1600
m=F(sum(w),len(w));v=sum((F(t)-m)**2 for t in w)/len(w)
check(m==3 and v==6)
check(F(3,5)*(5-m)**2+F(2,5)*(0-m)**2==v)
print(f'PASS {len(SOURCE_IDS)} added source IDs; {passed} independent checks')
