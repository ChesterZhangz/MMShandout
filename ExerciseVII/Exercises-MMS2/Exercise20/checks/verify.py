"""Exercise 20 (MMS2) 独立验算"""
import math, random
import sympy as sp
random.seed(3)
ok=0
def check(c,msg):
    global ok
    assert c,msg; ok+=1; print('PASS',msg)
q=sp.symbols('q')
check(set(sp.solve(4*q-1-3*q**2,q))=={1,sp.Rational(1,3)},'P01 q=1 或 1/3')
check(sp.limit(2*(1-sp.Rational(1,3)**sp.Symbol('n',positive=True))/(1-sp.Rational(1,3)),sp.Symbol('n',positive=True),sp.oo)==3,'P01 lim S_n=3')
x=sp.symbols('x'); L=(x-7)*(12-x)**2
check(sp.factor(sp.diff(L,x))==sp.factor((12-x)*(26-3*x)) or sp.expand(sp.diff(L,x)-(12-x)*(26-3*x))==0,"P02 L'=(12−x)(26−3x)")
check([L.subs(x,v) for v in (8,9,10,11)]==[16,18,12,4] and round(26/3)==9,'P02 整数售价 9 元利润最大')
d,qq=sp.symbols('d qq')
sols=sp.solve([2+d-(1+qq),2+3*d-(qq**2-1)],[d,qq])
check(set(sols)=={(2,3),(-1,0)},'P03(a) 两组解，q=0 舍去')
def c(N):
    E={2*k for k in range(1,N+1) if 2*k<=N}|{3**(k-1) for k in range(1,40) if 3**(k-1)<=N}
    return len(E)
check(all(c(3**n)==(3**n+2*n+1)//2 for n in range(1,10)),'P03(b) c_{3^n}=(3^n+2n+1)/2（穷举 n≤9）')
p=lambda n:6*n*math.sin(math.pi/(6*n))
check(all(p(n)<p(n+1)<math.pi for n in range(1,2000)),'P04(a) p_n 递增且小于 π')
check(p(9)<3.14<p(10) and abs(p(10)-3.140157)<1e-6 and round(math.sin(math.radians(3)),6)==0.052336,'P04(b) n 最小为 10')
lower=60*(sp.Rational(52336,10**6)-sp.Rational(1,10**6))
check(lower==sp.Rational(31401,10000) and float(lower)<p(10) and lower>sp.Rational(314,100),'P04(b) 误差控制下界严格小于p10且精确等于3.1401>3.14')
a=sp.symbols('a',real=True)
# P05：数值检验值域与定义域条件
def range_R(av):
    if av==0: return False
    if av<0: return False
    return 1-av<=0
def dom_R(av):
    xs=[i/10 for i in range(-400,401)]
    return all(av*t*t+2*av*t+1>0 for t in xs)
avals=[-2,-0.5,0,0.3,0.99,1,1.5,4]
check([range_R(v) for v in avals]==[v>=1 for v in avals],'P05(a) 值域为R ⇔ a≥1')
check([dom_R(v) for v in avals]==[0<=v<1 for v in avals],'P05(b) 定义域为R ⇔ 0≤a<1（网格检验）')
check(all(av*xx*(xx+2)+1<0 for av in [-0.1,-1,-5] for xx in [abs(2/av)+1]),'P05(b) a<0 时 x=|2/a|+1 处真数为负')
# P06
check(abs(math.log2(8*(1/8)**2)-(-3))<1e-12 and abs(math.log(1/8,0.5)-3)<1e-12,'P06(a) x=1/8：M(1/8,−3)，N(1/8,3)')
s=sp.symbols('s',positive=True)
check(sp.minimum(s+2/s,s,sp.Interval.open(0,sp.oo))==2*sp.sqrt(2),'P06(b) s+2/s 的最小值 2√2，故不具有 C 关系 ⇔ a<2√2')
h=lambda t:t*math.exp(t)/math.sin(t)
ts=[i*math.pi/20000 for i in range(1,20000)]
check(all(h(ts[i])<h(ts[i+1]) for i in range(len(ts)-1)) and abs(h(1e-7)-1)<1e-6 and h(ts[-1])>1e4,'P06(c) h 严格增，值域 (1,+∞)，故 m<−1')
check(all((1+t)*math.sin(t)-t*math.cos(t)>0 for t in ts),"P06(c) h' 的分子为正")
print('全部通过：',ok,'项')
