"""Exercise 16 (MMS2) 独立验算"""
import math, itertools
from fractions import Fraction
import numpy as np
ok=0
def check(c,msg):
    global ok
    assert c,msg; ok+=1; print('PASS',msg)
# P01 正方体：A 到平面 BCD 的距离
A=np.array([0,0,0.]);B=np.array([2,0,0.]);C=np.array([0,2,0.]);D=np.array([0,0,2.])
n=np.cross(C-B,D-B); h=abs(np.dot(A-B,n))/np.linalg.norm(n)
check(abs(h-2*3**.5/3)<1e-12 and round(2+h,2)==3.15,'P01 BB1=2+2√3/3≈3.15')
# P02 天桥
check(math.isclose(12*math.sin(math.radians(30))+math.sqrt(20**2-16**2),18),'P02(b) C 到地面 18 米')
# P03 直播
c=500;cs=[]
for i in range(3): c=c*1.4-100; cs.append(c)
check([round(x,6) for x in cs]==[600,740,936],'P03(a) 600,740,936')
def c6(a):
    c=500
    for i in range(6): c=c*1.4-a
    return c
amax=(500*1.4**6-3000)/(2.5*(1.4**6-1))
check(abs(c6(amax)-3000)<1e-9 and c6(46.8)>=3000 and c6(46.9)<3000 and abs(amax-46.849)<1e-3,'P03(b) a≤46.849…，取 46.8')
q=Fraction(7,5)
a_exact=(500*q**6-3000)/sum(q**i for i in range(6))
check(Fraction(468,10)<=a_exact<Fraction(469,10) and max(k for k in range(1000) if Fraction(k,10)<=a_exact)==468,'P03(b) 精确有理数上限与0.1万元离散最大值46.8')
# P04 圆钢
best=None
for n in range(1,200):
    if 4048%n: continue
    t=4048//n-n+1
    if t<=0 or t%2: continue
    a=t//2
    if 10+5*3**.5*(n-1)<=150:
        bot=a+n-1
        if best is None or bot<best[0]: best=(bot,n,a)
check(best==(134,16,119),'P04 n=16，最上层119根，最下层134根')
check(sum(range(119,135))==2024,'P04 119+…+134=2024')
# P05 冰箱
check(round((2.4+0.8)*math.sqrt(2)/2,3)==2.263,'P05(a) 最高点 1.6√2≈2.263<2.3')
L=lambda b:(1.8*(math.sin(b)+math.cos(b))-1.2)/(math.sin(b)*math.cos(b))
bs=[i*math.pi/2/100000 for i in range(1,100000)]
bm=min(bs,key=L)
check(abs(bm-math.pi/4)<1e-4 and abs(L(math.pi/4)-(3.6*2**.5-2.4))<1e-12,'P05(b) β=π/4 时 EF 最小 3.6√2−2.4≈2.691')
# 几何复核：β=π/4，用 L 构造 H、G，检验 O 到直线 HG 的距离为 1.2 且 O、P 在两侧
b=math.pi/4; l=L(b); P=(1.8,-1.8); H=(1.8-l*math.cos(b),-1.8); G=(1.8,-1.8+l*math.sin(b))
def sd(X): return (G[0]-H[0])*(X[1]-H[1])-(G[1]-H[1])*(X[0]-H[0])
dist=abs(sd((0,0)))/math.dist(H,G)
check(abs(dist-1.2)<1e-9 and sd((0,0))*sd(P)<0,'P05(b) 几何复核：O 到 HG 距离 1.2，O、P 在 HG 两侧')
check(2.6<L(math.pi/4)<2.7 and max(k for k in range(1,100) if k/10<=L(math.pi/4))==26,'P05(b) 0.1m离散规格最大可行高度2.6m，2.7m不可行')
# P06 卷筒纸
layers=round((6-2)/0.02)
tot=sum(2*math.pi*(2+(k-0.5)*0.02) for k in range(1,layers+1))
check(layers==200 and abs(tot-1600*math.pi)<1e-6 and round(tot/100,2)==50.27,'P06(a) 200 层，1600π cm≈50.27 m')
check(all(abs(sum(2*math.pi*(2+(j-0.5)*0.02) for j in range(1,k+1))-math.pi*((2+0.02*k)**2-4)/0.02)<1e-8 for k in range(1,201)),'P06(b) 前 k 层纸长 = π(R_k²−4)/0.02')
rem=math.pi*(16-4)/0.02
check(abs((tot-rem)/tot-5/8)<1e-12,'P06(b) 用去 5/8')
R=lambda m:math.sqrt(36-m)
for m in range(33): assert abs(math.pi*(R(m)**2-4)/0.02-(1600*math.pi-50*math.pi*m))<1e-6
dec=[R(m-1)-R(m) for m in range(1,33)]
first=next(m for m in range(1,33) if dec[m-1]>0.1)
check(first==12 and all(dec[i]<dec[i+1] for i in range(31)) and all(d>0.1 for d in dec[11:]),'P06(c) 第12天首次超过0.1 cm，之后逐日增大')
print('全部通过：',ok,'项')
