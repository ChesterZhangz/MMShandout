"""Exact symbolic and combinatorial checks for new short tasks P07-P13."""
from math import comb
import sympy as s
SOURCE_IDS=['EVII-M2-02-P07','EVII-M2-02-P08','EVII-M2-02-P09','EVII-M2-02-P10','EVII-M2-02-P11','EVII-M2-02-P12','EVII-M2-02-P13']
passed=0
def check(value,message):
    global passed
    assert value,message
    passed+=1
value=sum(comb(4,k) for k in range(5))
check(value==16 and [option==value for option in [8,16,27,81]]==[False,True,False,False],'P07 all options and binomial sum')
check(sum(comb(4,k)*2**k for k in range(5))==81,'P07 actual coefficient sum differs')
check([n for n in range(1,13) if sum(comb(n,k) for k in range(n+1))==32]==[5],'P08 n from coefficient sum')
x,a,t=s.symbols('x a t',real=True)
coefficient=s.expand((a-t)**7).coeff(t,4)
check(s.expand(coefficient)==35*a**3 and s.solveset(coefficient-280,a,domain=s.S.Reals)==s.FiniteSet(2),'P09 full real solution')
check([coefficient.subs(a,v)==280 for v in [2,-2,1,-1]]==[True,False,False,False],'P09 four options')
check(s.expand((x*x+x)**5).coeff(x,7)==10,'P10 specified power')
poly=s.expand((x+1)**3*(x+2)**2)
check(poly.coeff(x,1)==16 and poly.coeff(x,0)==4,'P11 both coefficients')
# P12: calculate every coefficient independently using polynomial multiplication.
x=s.symbols('x')
poly=s.Poly(s.prod([x+1 for _ in range(11)]).expand(),x)
coeffs=poly.all_coeffs()
check(max(coeffs)==462 and [i for i,v in enumerate(coeffs) if v==462]==[5,6],'P12 peak coefficients')
# P13: a term is indexed from 1. Check every proposed polynomial option.
terms=[s.binomial(10,r)*x**(10-r)*(-1)**r for r in range(11)]
opts=[s.binomial(10,3)*x**7,s.binomial(10,7)*x**3,-s.binomial(10,3)*x**7,-s.binomial(10,4)*x**6]
check([s.expand(o-terms[3])==0 for o in opts]==[False,False,True,False],'P13 all options')
print(f'Exercise02 added: {passed} checks passed')
