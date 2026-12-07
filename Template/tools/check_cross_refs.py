#!/usr/bin/env python3
"""Check plain-text references to conclusions of other lessons, e.g.
"秋季第二课结论《基本不等式与函数 y=x+k/x》（1）" or "第九课结论（中点弦）".
Each referenced title must be a conclusion title in that lesson, same class.
Winter files: "秋季第N课" -> 2026Fall, "第N课"/"本学期第N课" -> 2027Winter.
Fall files: "第N课" -> 2026Fall, "寒假第N课" -> 2027Winter.
"""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NUM = {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10}
def cn(s):
    if s in NUM: return NUM[s]
    if s.startswith('十'): return 10 + NUM.get(s[1:], 0)
    if s.endswith('十'): return NUM[s[0]] * 10
    a, b = s.split('十'); return NUM[a] * 10 + NUM[b]
def strip(t):
    t = re.sub(r'\\texorpdfstring\{([^{}]*)\}\{[^{}]*\}', r'\1', t)
    return re.sub(r'[\s$\\{}]', '', t)
titles = {}
for p in glob.glob(os.path.join(ROOT, '20*', 'Lessons', 'Lesson*', 'mms[12]-content.tex')):
    sem = p.split(os.sep)[-4]; les = int(p.split(os.sep)[-2][6:]); cls = os.path.basename(p)[:4]
    s = open(p, encoding='utf-8').read()
    titles[(sem, les, cls)] = {strip(m) for m in re.findall(r'\\begin\{conclusion\}\[([^\]]*)\]', s)}
REF = re.compile(r'(秋季|寒假|本学期)?第([一二三四五六七八九十]+)课(?:的)?结论\s*[《（]([^》）]{2,40})[》）]')
bad = 0
for p in sorted(glob.glob(os.path.join(ROOT, '20*', 'Lessons', 'Lesson*', 'mms[12]-content.tex'))):
    sem = p.split(os.sep)[-4]; cls = os.path.basename(p)[:4]
    s = open(p, encoding='utf-8').read()
    for m in REF.finditer(s):
        pre, n, title = m.group(1), cn(m.group(2)), strip(m.group(3))
        if pre == '秋季': tsem = '2026Fall'
        elif pre == '寒假': tsem = '2027Winter'
        else: tsem = sem
        have = titles.get((tsem, n, cls))
        if have is None or not any(title == h or title in h or h in title for h in have):
            bad += 1
            line = s.count('\n', 0, m.start()) + 1
            print(f'{os.path.relpath(p, ROOT)}:{line}: {m.group(0)}  -> {tsem} L{n} {cls}: not found')
print(f'{bad} unresolved reference(s)')
sys.exit(1 if bad else 0)
