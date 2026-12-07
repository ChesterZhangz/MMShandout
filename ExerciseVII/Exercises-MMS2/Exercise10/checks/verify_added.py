#!/usr/bin/env python3
import sympy as S
from sympy.calculus.util import periodicity
SOURCE_IDS=['EVII-M2-10-P07','EVII-M2-10-P08','EVII-M2-10-P09','EVII-M2-10-P10','EVII-M2-10-P11']
passed=0
def check(ok):
 global passed
 assert ok
 passed+=1
x=S.symbols('x',real=True)
# P07: solve both domain symmetry and oddness conditions, then check sufficiency.
a,b=S.symbols('a b',real=True)
z=S.solve([S.Eq(-a,-(2*a-1)),S.Eq(b,0)],(a,b))
f=x**3+3*S.sin(x)+b
check(z=={a:1,b:0} and S.simplify((f.subs(x,-x)+f).subs(z))==0 and z[a]+z[b]==1)
# P08: use endpoints and all stationary points in the closed interval.
interval=S.Interval(-S.pi/2,S.pi/4)
crit=S.solveset(S.diff(S.cos(x),x),x,domain=interval)
vals=[S.cos(t) for t in [-S.pi/2,S.pi/4,*crit]]
check(min(vals)==0 and max(vals)==1)
# P09: parity gives the negative-half value directly from the positive branch.
a=S.symbols('a',real=True)
check(S.solve(S.Eq(S.sqrt(4)-a,3),a)==[-1])
# P10: evaluate every option. B is odd but strictly decreasing; C has a
# negative derivative at pi. D is odd and increasing throughout its domain.
fA=1/(x*x+1);fB=2**(-x)-2**x;fC=S.sin(x);fD=S.log((5+x)/(5-x))
check(S.simplify(fA.subs(x,-x)+fA)!=0)
check(S.simplify(fB.subs(x,-x)+fB)==0 and S.diff(fB,x).is_negative)
check(S.simplify(fC.subs(x,-x)+fC)==0 and S.diff(fC,x).subs(x,S.pi)<0)
domain=S.solve_univariate_inequality((5+x)/(5-x)>0,x,relational=False)
der=S.factor(S.diff(fD,x));increasing=S.solve_univariate_inequality(der>0,x,relational=False)
# The logarithm of reciprocal positives changes sign on this domain.
u=S.symbols('u',positive=True)
odd_identity=S.expand_log(S.log(1/u),force=True)+S.log(u)
check(domain==S.Interval.open(-5,5) and increasing==domain and S.simplify(odd_identity)==0)
# P11: exact identity, least period, parity and a witness against pi/2.
g=1-2*S.sin(x)**2
check(S.trigsimp(g-S.cos(2*x))==0)
check(periodicity(g,x)==S.pi and S.simplify(g.subs(x,-x)-g)==0)
check(g.subs(x,0)==1 and g.subs(x,S.pi/2)==-1)
print(f'PASS {len(SOURCE_IDS)} added source IDs; {passed} independent checks')
