#!/usr/bin/env python3
"""Put every sentence of a teacher block on its own line.

    python3 Template/tools/splitsteps.py [--check] FILE...

Inside the teacher-only environments (solution, analysis, remark, derivation,
explanation, attention) a sentence ending in "．" that is followed by more
text in the same paragraph is split off: a blank line is inserted after the
"．", so that each reasoning step starts a new line.

Not split: text inside braces (\\result{...}, captions, \\mbox{...}, labels),
inside math, in comments, and before the end of a paragraph, an \\item, an
\\end{...}, a \\method or a \\result (these start a line already).
"""
import re
import sys

ENVS = ('solution', 'analysis', 'remark', 'derivation', 'explanation', 'attention')
STARTS_LINE = re.compile(r'\s*(\\item\b|\\end\{|\\method\{|\\result\{|\\begin\{|\\centerfigure|\\figurepair|$)')


def split_body(body, stats):
    out = []
    i = 0
    n = len(body)
    depth = 0
    math = None          # None, '$' or '$$'
    while i < n:
        c = body[i]
        if c == '%' and (i == 0 or body[i - 1] != '\\'):
            j = body.find('\n', i)
            j = n if j < 0 else j
            out.append(body[i:j])
            i = j
            continue
        if c == '\\' and i + 1 < n:
            m = re.match(r'\\([A-Za-z]+|.)', body[i:])
            out.append(m.group(0))
            i += len(m.group(0))
            continue
        if c == '$':
            if body.startswith('$$', i):
                math = None if math == '$$' else ('$$' if math is None else math)
                out.append('$$')
                i += 2
                continue
            math = None if math == '$' else ('$' if math is None else math)
            out.append('$')
            i += 1
            continue
        if math is None:
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
            elif c == '．' and depth == 0:
                rest = body[i + 1:]
                # the next thing on the same paragraph?
                m = re.match(r'[ \t]*(\n?)[ \t]*', rest)
                after = rest[m.end():]
                blank = rest[:m.end()].count('\n') and after.startswith('\n')
                if after and not after.startswith('\n') and not STARTS_LINE.match(after) \
                        and not after[0] in '）)」”’】，；：．' and not blank \
                        and not re.match(r'(（[0-9]）|[①②③④⑤⑥⑦⑧⑨⑩]|[A-D][：:．]|第[一二三四五六]步)', after):
                    out.append('．\n\n')
                    i += 1 + m.end()
                    stats['split'] += 1
                    continue
        out.append(c)
        i += 1
    return ''.join(out)


def convert(text, stats):
    pat = re.compile(r'(\\begin\{(%s)\})(.*?)(\\end\{\2\})' % '|'.join(ENVS), re.S)
    return pat.sub(lambda m: m.group(1) + split_body(m.group(3), stats) + m.group(4), text)


def main(argv):
    check = '--check' in argv
    total = 0
    for f in [a for a in argv if not a.startswith('--')]:
        stats = {'split': 0}
        text = open(f, encoding='utf-8').read()
        new = convert(text, stats)
        total += stats['split']
        print(f'{f}: {stats["split"]} splits')
        if not check and new != text:
            open(f, 'w', encoding='utf-8').write(new)
    print('total', total)


if __name__ == '__main__':
    main(sys.argv[1:])
