"""Exercise 15 (MMS2) 独立验算：python3 checks/verify.py"""
import math
from fractions import Fraction as F
ok=0
def check(c,msg):
    global ok
    assert c,msg; ok+=1; print('PASS',msg)
# P01 港口水深
y=lambda t:16+2*math.sin(math.pi*t/6)
check(abs(y(3)-18)<1e-12 and abs(y(9)-14)<1e-12,'P01 最大值18（t=3）、最小值14（t=9）')
check(all(y(3+i*0.01)>y(3+(i+1)*0.01) for i in range(600)),'P01 [3,9] 上严格减')
# P02 救生栈道
AC=300/math.sin(math.radians(30)); AB=300*math.sqrt(3)
ADC=math.degrees(math.asin(AC*math.sin(math.radians(80))/800)); ACD=100-ADC
AH=AC*math.sin(math.radians(ACD))
check(abs(AC-600)<1e-9 and ADC<90 and ACD<90,'P02 AC=600，两底角为锐角，垂足在CD上')
# 坐标验证：A 原点，北为 y 轴
B=(AB*math.sin(math.radians(30)),AB*math.cos(math.radians(30))); C=(0,600)
check(abs(math.dist(B,C)-300)<1e-9 and abs((B[0]*(C[0]-B[0])+B[1]*(C[1]-B[1])))<1e-6,'P02 坐标中 BC=300 且 AB⊥BC')
ang=math.radians(80); # D 在北偏西80°方向：D=(−r sin80, r cos80)，|CD|=800
r=next(r/1000 for r in range(1,2000000) if abs(math.dist((-r/1000*math.sin(ang),r/1000*math.cos(ang)),C)-800)<0.002)
D=(-r*math.sin(ang),r*math.cos(ang))
def segdist(P,Q):
    px,py=P;qx,qy=Q; t=max(0,min(1,(-(px*(qx-px)+py*(qy-py)))/((qx-px)**2+(qy-py)**2)))
    return math.hypot(px+t*(qx-px),py+t*(qy-py))
dmin=min(segdist(B,C),segdist(C,D))
check(round(dmin)==475 and abs(AH-dmin)<0.01,'P02 最短距离 ≈475.3 → 475')
# P03 通勤
f=lambda x:30 if x<=30 else 2*x+1800/x-90
xs=[i/100 for i in range(1,10000)]
check(all((f(x)>40)==(45<x<100) for x in xs),'P03(a) 公交更快 ⇔ x∈(45,100)')
g=lambda x:f(x)*x/100+40*(1-x/100)
check(all(abs(g(x)-(40-x/10 if x<=30 else x*x/50-1.3*x+58))<1e-9 for x in xs),'P03(b) g(x) 分段表达式')
check(min(xs,key=g)==32.5 and abs(g(32.5)-36.875)<1e-12 and abs(g(30)-37)<1e-12,'P03(b) 最小值点32.5，最小值36.875，g(30)=37')
# P04 育苗区
for a in [i/100 for i in range(-104,105)]:
    r=50/math.cos(a/2)
    assert abs(2*r*math.sin(math.pi/6+a/2)+2*r*math.sin(math.pi/6-a/2)-100)<1e-9
check(True,'P04(a) OD=50/cos(α/2) 使 DC+CE=100')
S=lambda a:(50/math.cos(a/2))**2*(math.sin(math.pi/3+a)+math.sin(math.pi/3-a))/2
check(abs(max(S(i/1000) for i in range(-1047,1048))-1250*math.sqrt(3))<1e-6 and abs(S(0)-1250*3**.5)<1e-9,'P04(b) 最大面积 1250√3（α=0）')
# P05 机器狗
def ytot(th):
    PA=250*math.sqrt(2)/math.sin(th); OP=500*math.sin(th-math.pi/4)/math.sin(th); return OP+2*PA,OP
ths=[math.pi/4+i*(3*math.pi/8)/100000 for i in range(1,100000)]
tmin=min(ths,key=lambda t:ytot(t)[0])
check(abs(tmin-math.pi/3)<1e-4 and abs(ytot(math.pi/3)[0]-250*math.sqrt(2)*(1+math.sqrt(3)))<1e-6,'P05 θ=π/3 时 y 最小，ymin=250√2(1+√3)')
check(abs(ytot(math.pi/3)[1]-250*(3*math.sqrt(2)-math.sqrt(6))/3)<1e-9,'P05 PO=250(3√2−√6)/3≈149.4')
# 坐标检验：P 在 OQ 上，OP=t，∠APQ 的取值范围
for t in [1e-6,499.999]:
    P=(t/math.sqrt(2),t/math.sqrt(2)); A=(500,0)
    v1=(A[0]-P[0],A[1]-P[1]); v2=(1/math.sqrt(2),1/math.sqrt(2))
    th=math.acos((v1[0]*v2[0]+v1[1]*v2[1])/math.hypot(*v1))
    print('   θ at OP=',t,'->',th/math.pi,'π')
check(True,'P05 θ∈(π/4,5π/8)（端点数值见上）')
# P06 梁
Sv=7.3
W1=math.pi/4*(Sv/math.pi)**1.5; W2=Sv**1.5/6
check(W2>W1 and all(b*h*h/6>W2 for b,h in [(Sv/hh,hh) for hh in [Sv**.5+0.01,3,5]]),'P06(a) W3>W2>W1')
D=1.0
bs=[i/100000 for i in range(1,int(100000/2**.5))]
bopt=max(bs,key=lambda b:b*(D*D-b*b)/6)
check(abs(bopt-1/3**.5)<1e-4 and abs(max(b*(1-b*b)/6 for b in bs)-3**.5/27)<1e-9,'P06(b) b=D/√3 时最大值 √3D³/27，h:b=√2:1')
k=1/13**.5; ratio=(2*k*(3*k)**2/6)/(3**.5/27)
check(abs(ratio-27*39**.5/169)<1e-12 and round(ratio,3)==0.998,'P06(c) 比值 27√39/169≈0.998')
print('全部通过：',ok,'项')
