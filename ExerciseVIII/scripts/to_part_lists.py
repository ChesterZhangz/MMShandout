#!/usr/bin/env python3
"""Convert the older part macros of a set source into list environments
(user, 2026-11-11: numbered parts use list environments and are aligned).

  \\EVSub{k} text \\EVSpace{w}            ->  \\begin{evparts} \\item text ... \\end{evparts}
  \\EVSolPart{k} steps (until next part)  ->  \\begin{evsolparts} \\item steps ... \\end{evsolparts}

A trailing \\EVMethod{...} of a solution stays after the list.
Usage: to_part_lists.py FILE...   (files already converted are left as they are)
"""
import re, sys

def convert_stem(stem):
    if '\\EVSub{' not in stem:
        return stem
    i = stem.index('\\EVSub{')
    j = stem.rindex('\\EVSpace{')
    j = stem.index('}', j) + 1
    body = stem[i:j]
    items = re.findall(r'\\EVSub\{\d\}(.*?)\\EVSpace\{\d+\}', body, re.S)
    out = '\\begin{evparts}\n' + ''.join('    \\item ' + t.strip() + '\n' for t in items) + '  \\end{evparts}'
    return stem[:i] + out + stem[j:]

def convert_solution(sol):
    if '\\EVSolPart{' not in sol:
        return sol
    i = sol.index('\\EVSolPart{')
    head, rest = sol[:i], sol[i:]
    tail = ''
    m = re.search(r'\n\s*\\EVMethod\{', rest)
    if m:
        rest, tail = rest[:m.start()], rest[m.start():]
    chunks = re.split(r'\\EVSolPart\{\d\}', rest)[1:]
    items = []
    for c in chunks:
        c = re.sub(r'\n[ \t]*', '\n      ', c.strip())
        items.append('      \\item ' + c + '\n')
    out = '\\begin{evsolparts}\n' + ''.join(items) + '    \\end{evsolparts}'
    return head + out + tail

def convert(src):
    def long_item(m):
        body = m.group(0)
        k = body.find('\\begin{evsolution}')
        stem, sol = (body[:k], body[k:]) if k >= 0 else (body, '')
        return convert_stem(stem) + convert_solution(sol)
    return re.sub(r'\\begin\{evlong\}.*?\\end\{evlong\}', long_item, src, flags=re.S)

for path in sys.argv[1:]:
    s = open(path, encoding='utf-8').read()
    new = convert(s)
    if new != s:
        new = re.sub(r'[ \t]+\n', '\n', new)
        new = new.replace('    \\end{evsolparts}\n      \\EVMethod{', '    \\end{evsolparts}\n    \\EVMethod{')
        open(path, 'w', encoding='utf-8').write(new)
        print('converted', path)
