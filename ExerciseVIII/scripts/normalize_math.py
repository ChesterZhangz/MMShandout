#!/usr/bin/env python3
"""Bring a set source in line with 排版、数学书写与作图规范.md (5.3, 5.4, 5.5):
plain brackets around simple contents, \\lvert...\\rvert for absolute values,
\\R \\Z \\N for number sets, no English punctuation at the end of a display.
Displays stay inside their paragraph without blank lines, as in ExerciseVII.  Usage: normalize_math.py FILE..."""
import re, sys

TALL = ('frac', '\\left', '\\sum', '\\int', 'binom', 'pmatrix')

def simple(inner):
    return not any(t in inner for t in TALL)

def brackets(s):
    pat = re.compile(r'\\left([\(\[])((?:(?!\\left|\\right).)*?)\\right([\)\]])', re.S)
    while True:
        new = pat.sub(lambda m: m.group(1) + m.group(2) + m.group(3) if simple(m.group(2)) else m.group(0), s)
        new = re.sub(r'\\left\\\{((?:(?!\\left|\\right).)*?)\\right\\\}',
                     lambda m: '\\{' + m.group(1) + '\\}' if simple(m.group(1)) else m.group(0), new, flags=re.S)
        new = re.sub(r'\\left\|((?:(?!\\left|\\right).)*?)\\right\|',
                     lambda m: ('\\lvert ' + m.group(1) + '\\rvert') if simple(m.group(1))
                     else ('\\left\\lvert ' + m.group(1) + '\\right\\rvert'), new, flags=re.S)
        if new == s:
            return new
        s = new

def displays(s):
    def fix(m):
        body = re.sub(r'\s*(\\(?:qquad|quad|,)\s*)*[,.]\s*$', '', m.group(1).rstrip())
        return '\n    $$\n' + body.strip('\n') + '\n    $$\n'
    s = re.sub(r'\n\s*\$\$\n(.*?)\n[ \t]*\$\$[ \t]*\n\s*', fix, s, flags=re.S)
    return re.sub(r'\n{3,}', '\n\n', s)

for path in sys.argv[1:]:
    s = open(path, encoding='utf-8').read()
    s = brackets(s)
    s = s.replace('\\mathbf R', '\\R').replace('\\mathbf Z', '\\Z').replace('\\mathbf N', '\\N')
    s = displays(s)
    open(path, 'w', encoding='utf-8').write(s)
