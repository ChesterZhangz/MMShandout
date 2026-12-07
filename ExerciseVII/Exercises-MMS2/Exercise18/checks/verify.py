"""Exercise 18 (MMS2) 独立验算"""
import math, random
from fractions import Fraction as F
random.seed(1806)
ok=0
def check(c,msg):
    global ok
    assert c,msg; ok+=1; print('PASS',msg)
# P01 最优分解
def fopt(N):
    best=None
    for k in range(1,int(math.isqrt(N))+1):
        if N%k==0: best=N//k-k
    return best
check(fopt(20)==1 and all(fopt(5**n)==(0 if n%2==0 else 4*5**((n+1)//2-1)) for n in range(1,15)),'P01 f(5^n) 的表达式')
check(sum(0 if n%2==0 else 4*5**((n+1)//2-1) for n in range(1,2024))==5**1012-1,'P01 前2023项和 5^1012−1')
# P02 折线距离
N=1200; cnt=0
for i in range(N):
    for j in range(N):
        x=-2.5+5*(i+.5)/N; y=-1.5+3*(j+.5)/N
        if abs(x+1)+abs(x-1)+2*abs(y)<=4: cnt+=1
area=cnt*(5/N)*(3/N)
check(abs(area-6)<0.02,'P02 面积 6（网格估计 %.4f）'%area)
# P03 性质 p
check(all(2*math.sqrt(n*n)==(2*n-1)+1 for n in range(1,100)),'P03(a) a_n=2n−1，c=1')
S=0;okp=True
for n in range(1,200):
    a=(-1)**(n-1); S+=a
    okp&= abs(2*math.sqrt(S)-(a+1))<1e-12
check(okp,'P03(b) a_n=(−1)^{n−1}，c=1 具有性质 p')
# P04 Cassini
def comps(m,N=4001):
    xs=[-3+6*i/(N-1) for i in range(N)]
    good=[math.sqrt(4*x*x+m*m)-x*x-1>=-1e-12 for x in xs]
    runs=0;prev=False
    for gd in good:
        if gd and not prev: runs+=1
        prev=gd
    return runs
check(comps(2)==1 and comps(0.5)==2,'P04 m=2 一条封闭曲线，m=1/2 两条')
for m in [2,0.5]:
    for _ in range(2000):
        x=random.uniform(-3,3); v=math.sqrt(4*x*x+m*m)-x*x-1
        if v>=0:
            y=math.sqrt(v); assert abs(math.hypot(x+1,y)*math.hypot(x-1,y)-m)<1e-9
check(True,'P04 y²=√(4x²+m²)−x²−1 上的点满足距离积为 m')
# P05 T 数列
a=[1]+[2**(n-2) for n in range(2,40)]
Ss=[sum(a[:n]) for n in range(1,39)]
check(all(s in a for s in Ss) and all(Ss[i+1]==2*Ss[i] for i in range(37)),'P05(a) 1,1,2,4,… 为 T 数列，S_n 公比 2')
okT=True
for a1 in [F(3),F(-7,2),F(0),F(5,3)]:
    d=-a1; seq={a1+(m-1)*d for m in range(1,5000)}
    for n in range(1,80):
        Sn=n*a1+F(n*(n-1),2)*d
        m=1+(n-1)*(n-2)//2
        okT&= (Sn in seq) and Sn==a1+(m-1)*d
check(okT,'P05(b) d=−a1 时 S_n=a_m，m=1+(n−1)(n−2)/2')
# P06 接近数列
def near(x):
    y=round(x); assert abs(x-y)<0.5; return y
check([near(n+0.25) for n in range(1,5)]==[1,2,3,4],'P06(a) b=1,2,3,4')
A=F(0);B=0;first=None
for k in range(1,60):
    ak=F(3,2)+F(-9,10)**(k+1); A+=ak; B+=near(float(ak))
    if A<B and first is None: first=k
check(first==17,'P06(b) 最小 k=17（精确分数计算）')
# A finite random prefix cannot prove necessity: a noninteger d arbitrarily
# close to an integer can have hundreds of identical rounded differences.
# Verify sufficiency with exact fractions and necessity through the linear
# error drift used in the written proof, including near-integer adversaries.
def near_exact(value):
    floor_value=value.numerator//value.denominator
    remainder=value-floor_value
    assert remainder!=F(1,2), 'The supplied sequence must have a near sequence'
    return floor_value+(remainder>F(1,2))
for a1 in [F(1,7),F(-9,5),F(123,100)]:
    for d in range(-3,4):
        bs=[near_exact(a1+(n-1)*d) for n in range(1,2002)]
        assert all(bs[n+1]-bs[n]==d for n in range(len(bs)-1))
check(True,'P06(c) 整数公差的充分性：精确分数与接近整数唯一性')
for delta in [F(1,7),F(-3,5),F(1,2000),F(-1,1000000)]:
    n=1+1//abs(delta)+1
    drift=(n-1)*abs(delta)
    # Two errors of magnitude strictly below1/2 cannot differ by more than1.
    assert drift>1
    for initial_error in [F(-49,100),F(0),F(49,100)]:
        error_n=initial_error+(n-1)*delta
        assert abs(error_n)>F(1,2)
a1=F(1,100);d=1+F(1,1000000)
prefix=[near_exact(a1+(n-1)*d) for n in range(1,400)]
assert len({prefix[n+1]-prefix[n] for n in range(len(prefix)-1)})==1 and d.denominator!=1
check(True,'P06(c) 非零斜率误差必越过界限；近整数公差不能用有限前缀判定')
print('全部通过：',ok,'项')
