import re,sys
from collections import Counter
def segs(t):
    t=re.sub(r'(?m)^%.*$','',t)
    out=[]
    for m in re.finditer(r'\$\$(.+?)\$\$|\$(.+?)\$',t,re.S):
        s=(m.group(1) or m.group(2))
        out.append(re.sub(r'\s+',' ',s).strip())
    return Counter(out)
a=segs(open(sys.argv[1]).read()); b=segs(open(sys.argv[2]).read())
print("REMOVED:")
for k in sorted(a-b): print("  -",k)
print("ADDED:")
for k in sorted(b-a): print("  +",k)
