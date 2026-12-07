#!/usr/bin/env python3
"""In the \\begin{approach} blocks (the former \\EVMethod) the citations keep a visible space between the lesson and the
section name: xeCJK drops a plain space between two Chinese characters, so
"秋季第七课 投影与极化恒等式" printed as one run.  Usage: fix_method_space.py FILE..."""
import re, sys
pat = re.compile(r'((?:秋季|寒假)(?: MMS[12] )?第[一二三四五六七八九十]+课) (?=[一-鿿])')
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    n = len(pat.findall(s))
    if n:
        open(p, 'w', encoding='utf-8').write(pat.sub(r'\1\\enspace ', s))
    print(p, n)
