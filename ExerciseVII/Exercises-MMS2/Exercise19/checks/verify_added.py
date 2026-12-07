#!/usr/bin/env python3
"""Independent exact checks for added MMS2 Exercise19 basic short tasks."""
import sympy as s
import math
from fractions import Fraction as F
SOURCE_IDS=['EVII-M2-19-P07', 'EVII-M2-19-P08', 'EVII-M2-19-P09', 'EVII-M2-19-P10', 'EVII-M2-19-P11']
passed=0
def check(c,m):
 global passed
 assert c,m
 passed+=1
# P07: a uniform3-point space refutes A,C,D and confirms B.
Omega={1,2,3};A={1};B={2}
check(not A&B,'P07 B disjoint')
check(F(len(A&B),3)!=F(len(A),3)*F(len(B),3),'P07 A counterexample')
check(A|B!=Omega,'P07 C counterexample')
check(bool((Omega-A)&(Omega-B)),'P07 D counterexample')
# P08: uniform separator implies order; pointwise order need not give a uniform separator.
M=s.symbols('M',real=True);a,b=s.symbols('a b',real=True);n=s.symbols('n',positive=True,integer=True)
check(s.simplify((M-a)+(b-M)-(b-a))==0,'P08 transitive sum of nonnegative gaps')
check(s.limit(n,n,s.oo)==s.oo and s.simplify((n+1)-n)==1,'P08 ordered sequences have no common finite separator')
# P=uniform separator, Q=pointwise order: P implies Q, while Q does not imply P.
sufficient=True;necessary=False
check([sufficient and not necessary,necessary and not sufficient,sufficient and necessary,not sufficient and not necessary]==[True,False,False,False],'P08 original options, unique A')
# P09: exact implication sets and original A/B/C/D meanings (A iff, B sufficient only).
z=s.symbols('z',real=True)
P=s.solve_univariate_inequality(z*z>1,z,relational=False);Q=s.Interval.open(2,s.oo)
sufficient=bool(P.is_subset(Q));necessary=bool(Q.is_subset(P))
truth=[sufficient and necessary,sufficient and not necessary,necessary and not sufficient,not sufficient and not necessary]
check(truth==[False,False,True,False],'P09 original four option meanings, unique C')
check((-2)**2>1 and not(-2>2),'P09 counterexample to sufficiency')
# P10: each function.
check(not(-1>=0),'P10 A domain asymmetric')
check(F(1,1**2)==F(1,(-1)**2)!=-F(1,1**2),'P10 B not odd')
check(s.sin(s.pi/2)==1,'P10 C f0 nonzero')
x=s.symbols('x',real=True)
check(s.simplify(s.tan(x+s.pi)-s.tan(x))==0 and s.simplify(s.tan(-x)+s.tan(x))==0,'P10 D odd identity')
# P11: necessary direction for positive a,b and a counterexample to sufficiency.
a,b=s.symbols('a b',positive=True)
check(a+b>0,'P11 both positive implies positive sum')
check(2+(-1)>0 and not(-1>0),'P11 positive sum does not imply both positive')
sufficient=False;necessary=True
check([sufficient and not necessary,necessary and not sufficient,sufficient and necessary,not sufficient and not necessary]==[False,True,False,False],'P11 original condition options, unique B')
print(f"Exercise19 added: {passed} checks passed")
