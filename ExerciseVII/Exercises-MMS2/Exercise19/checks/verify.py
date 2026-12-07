"""Exercise 19 (MMS2) 独立验算"""
import math, random
from fractions import Fraction as F
random.seed(2)
ok=0
def check(c,msg):
    global ok
    assert c,msg; ok+=1; print('PASS',msg)
# P01：曲线 a²+b²=1+|ab| 上采样
pts=[]
for i in range(200000):
    t=2*math.pi*i/200000; ux,uy=math.cos(t),math.sin(t)
    r=math.sqrt(1/(1-abs(ux*uy)))     # 极坐标：r²(1−|cos sin|)=1
    pts.append((r*ux,r*uy))
check(all(abs(a*a+b*b-1-abs(a*b))<1e-9 for a,b in pts[:1000]),'P01 采样点在曲线上')
check(not all(a*a+b*b>=2-1e-12 for a,b in pts),'P01 A 不必成立')
check(max(a*a-b*b for a,b in pts)>1.05 and F(8,7)**2+F(3,7)**2-F(8,7)*F(3,7)==1 and F(8,7)**2-F(3,7)**2>1,'P01 B 不必成立（8/7,3/7）')
check(max(a-b for a,b in pts)>1.9,'P01 C 不必成立（1,−1）')
check(max(a+b for a,b in pts)<=2+1e-9 and abs(max(a+b for a,b in pts)-2)<1e-6,'P01 D 成立，a+b 最大值 2')
# P02 外心
for _ in range(2000):
    A=complex(0,0); th=random.uniform(0.05,math.pi-0.05)
    B=2+0j; C=4*complex(math.cos(th),math.sin(th))
    # 外心
    ax,ay=A.real,A.imag; bx,by=B.real,B.imag; cx,cy=C.real,C.imag
    d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    ox=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    oy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    assert abs(ox*(cx-bx)+oy*(cy-by)-6)<1e-8
check(True,'P02 任意三角形 AO·BC=6')
# P03
f=lambda x,a1,a2:abs(x-a1)+abs(x-a2)
xs=[random.uniform(-9,9) for _ in range(500)]
check(all(f(-x,-1,1)==f(x,-1,1) for x in xs),'P03(b) a1=−1,a2=1 偶函数而 d=2')
check(f(1,1,1)!=f(-1,1,1),'P03(c) a1=a2=1 不是偶函数')
check(all(abs(f(a1+a2-x,a1,a2)-f(x,a1,a2))<1e-12 for a1,a2 in [(2,5),(-3,1),(0,0)] for x in xs),'P03(d) 关于 x=(a1+a2)/2 对称')
check(all(f(1,a1,a2)+f(-1,a1,a2)>0 for a1 in range(-3,4) for a2 in range(-3,4)),'P03(a) f(1)+f(−1)>0，不可能是奇函数')
# P04
fs={1:lambda x:(1-x*x)*math.exp(x),2:lambda x:(x*x-1)*math.exp(x),3:lambda x:(x*x-1)*math.exp(-x),4:lambda x:(x*x-1)*math.exp(abs(x))}
check(fs[1](0)==1 and abs(fs[4](2)-fs[4](-2))<1e-12 and fs[3](-3)>160,'P04(a) 排除①③④')
g=fs[2]; gp=lambda x:(x*x+2*x-1)*math.exp(x)
x1,x2=-1-2**.5,-1+2**.5
check(abs(gp(x1))<1e-12 and abs(gp(x2))<1e-12 and abs(g(x1)-0.43)<0.01 and abs(g(x2)+1.25)<0.01,'P04(b) 极值点 −1±√2，极值≈0.43、−1.25')
check(0<g(-30)<1e-10 and g(0)==-1,'P04(b) x→−∞ 时趋于 0，f(0)=−1')
# P05: original four assertions, evaluated independently with exact rationals.
# a^3-b^3=(a-b)(a^2+ab+b^2)>0 and a^2+b^2-2ab=(a-b)^2>0.
for a in [F(i,3) for i in range(-9,10)]:
    for b in [F(i,4) for i in range(-12,13)]:
        if not (a>b and b!=0): continue
        assert a**3-b**3==(a-b)*(a*a+a*b+b*b)>0
        assert a*a+b*b-2*a*b==(a-b)**2>0
        assert 2.0**float(a)>2.0**float(b)
check(True,'P05(a)(c) 三个全称结论的精确代数与单调性检验')
a,b=F(-1),F(-2)
check(a>b and b!=0 and a/b==F(1,2)<1,'P05(b) 满足全部条件的负数反例')
check(all((a/b>1)==(b>0) for a in [F(i,3) for i in range(-9,10)] for b in [F(i,4) for i in range(-12,13)] if a>b and b!=0),'P05(b) 除以 b 后的不等号方向')
# P06
def isG(a,N=60):
    S=[None,0]
    for k in range(1,len(a)+1): S.append(S[-1]+a[k-1])
    for n in range(2,N):
        if not any((S[m]-a[n-1])*(S[m]-a[n])<0 for m in range(2,len(a)+1)): return False
    return True
check(isG([(-2)**k for k in range(80)]),'P06(a) a_n=(−2)^{n−1} 是 G 数列')
found=False
for _ in range(4000):
    a1=random.randint(-30,30); d=random.choice([i for i in range(-6,7) if i])*random.choice([1,F(1,2),F(1,3)])
    a=[a1+k*d for k in range(400)]
    if isG(a,N=60): found=True;break
check(not found,'P06(b) 随机等差数列都不是 G 数列（前60个 n 即失败）')
print('全部通过：',ok,'项')
