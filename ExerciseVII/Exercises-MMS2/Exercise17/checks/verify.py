"""Exercise 17 (MMS2) 独立验算"""
import math, random
random.seed(1)
ok=0
def check(c,msg):
    global ok
    assert c,msg; ok+=1; print('PASS',msg)
# P01
check({i for i in range(12) if 211>>i&1}=={0,1,4,6,7},'P01 第211个子集 {0,1,4,6,7}')
# P03 同变函数
check(all(2**(x+t)-2**x>0 for x in [-30,-1,0,5,40] for t in [1e-9,0.5,3,50]),'P03(a) 关于(0,+∞) 是同变函数')
check(not (0<2**3.5-2**3<1) and abs(2**3.5-2**3-8*(2**.5-1))<1e-12,'P03(a) t=1/2,x=3 反例：差 8(√2−1)>1')
def f(x):
    k=math.floor(x/2); return math.sqrt(2*(x-2*k))+2*k
check(all(abs(f(x+2)-f(x)-2)<1e-9 for x in [random.uniform(-50,50) for _ in range(2000)]),'P03(b) f(x+2)−f(x)=2')
xs=[random.uniform(-40,40) for _ in range(20000)]
check(all(f(x)<=x+0.5+1e-12 for x in xs) and all(abs(f(2*k+0.5)-(2*k+1))<1e-12 for k in range(-5,6)),'P03(b) f(x)≤x+1/2，x=2k+1/2 时取等号')
# P04 A值
check(all(-2<=math.sin(x)-1<=0 for x in xs),'P04(a) sin x −1∈[−2,0]，A值为1')
g=lambda x:x*x+x+1
check(all(g(x)-g(-0.5)>=0 for x in xs) and g(-0.5)==0.75,'P04(b) g 的A值点 −1/2，A值 3/4')
for a in [-0.05,-0.3,-2,-7]:
    fx=lambda x:math.log(x)+a*x*x
    x0=1/math.sqrt(-2*a); grid=[x0*i/2000 for i in range(1,20000)]
    assert max(fx(x) for x in grid)<=fx(x0)+1e-12
    assert abs(fx(x0)-(-0.5*math.log(-2*a)-0.5))<1e-12
check(True,"P04(c) 已对 a=−0.05,−0.3,−2,−7 网格检验：a<0 时 A值 −ln(−2a)/2−1/2，A值点 1/√(−2a)")
check(math.log(1e6)+0.1*1e12>math.log(1)+0.1,'P04(c) a≥0 时无最大值（严格增）')
# P02 向量集合
a=(3,0);b=(0,4)
def inA(x): return math.hypot(x[0]+a[0],x[1]+a[1])<math.hypot(x[0]+b[0],x[1]+b[1]) and x[0]*a[0]+x[1]*a[1]>x[0]*b[0]+x[1]*b[1]
e=(3,-4)
pts=[(random.uniform(-10,10),random.uniform(-10,10)) for _ in range(200000)]
check(all(inA(p)==(0<p[0]*e[0]+p[1]*e[1]<3.5) for p in pts),'P02 A={x|0<x·e<7/2}')
u=(4/5,3/5)
c1=all(inA((p[0]+0.5*u[0],p[1]+0.5*u[1])) for p in pts if inA(p))
def outside(p):
    s=(p[0]*e[0]+p[1]*e[1])/5; d=-1 if s<=0.35 else 1
    q=(p[0]+d*0.1*e[0],p[1]+d*0.1*e[1]); return (not inA(q)) and abs(math.dist(p,q)-0.5)<1e-12
c2=all(outside(p) for p in pts if inA(p))
check(c1 and c2,'P02 结论①②都正确，选 C')
# P05 L型
def Lok(fun,trials=20000):
    for _ in range(trials):
        x=random.uniform(1e-9,1-1e-9)
        if not fun(x)>0: return False
        x1=random.uniform(1e-9,1); x2=random.uniform(1e-9,1-x1)
        if x1+x2>=1 or x2<=0: continue
        if not fun(x1+x2)<fun(x1)+fun(x2): return False
    return True
check(Lok(lambda x:x*x+0.5),'P05(a) g(x)=x²+1/2 为L型函数')
check(Lok(lambda x:math.log(x+1)) and Lok(lambda x:math.log(x+3)),'P05(b) b=1、b=3 时为L型函数')
check(math.log(0.005+0.99)<0,'P05(b) b=0.99 时条件（1）不成立')
check(Lok(lambda x:4*math.sqrt(x)) and all(abs(4*math.sqrt(m*m/16)-m)<1e-12 and 0<m*m/16<1 for m in [0.01,1,2,3.99]),'P05(c) r(x)=4√x 满足要求')
# P06 S函数
check(math.log(1)==0 and all(math.exp(x)>1 for x in [1e-9,1,5]),'P06(a) x1=1 时需 e^{x2}=0，而 e^x>1，不是S函数')
def uniq(t,N=4000):
    xs=[t*i/N for i in range(N+1)]
    fv=[abs(x-1) for x in xs]; M=max(fv); m=min(fv)
    return M,m+math.sqrt(t)
for t in [0.3,0.7,1.0,1.5,2.0,2.5,(3+5**.5)/2,3.5]:
    M,U=uniq(t); print('   t=%.4f  M=%.5f  m+√t=%.5f'%(t,M,U))
M,U=uniq(1.0); M2,U2=uniq((3+5**.5)/2)
check(abs(M-U)<1e-9 and abs(M2-U2)<1e-3,'P06(c) t=1 与 t=(3+√5)/2 时 a 唯一')
check(all(abs(uniq(t)[0]-uniq(t)[1])>1e-3 for t in [0.3,0.7,1.5,2.0,2.5,3.5]),'P06(c) 其余 t 不唯一或不存在')
# (b) 数值例
bad=0
for _ in range(3000):
    Rf=[random.randint(-4,4) for _ in range(3)]; Rg=[random.randint(-4,4) for _ in range(3)]
    for a in range(-10,11):
        if all(a-y in Rg for y in Rf) and all(a-y in Rf for y in Rg) and a!=min(Rf)+max(Rg): bad+=1
check(bad==0,'P06(b) 有限值域穷举：两向 S 函数时 a=f最小值+g最大值')
print('全部通过：',ok,'项')
