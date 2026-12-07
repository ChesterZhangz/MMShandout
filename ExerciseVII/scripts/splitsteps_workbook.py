#!/usr/bin/env python3
"""Put every sentence of a teacher answer on its own line (2026-11-12).

    python3 scripts/splitsteps_workbook.py [--check] FILE...

Inside the bodies of \\begin{solution} and \\begin{proof} (the teacher's
answers, including the \\item of the parts they hold) a sentence ending in
"．" that is followed by more text in the same paragraph is split off by a
blank line, so that each reasoning step starts a new line, as in the
2027Winter handouts (Template/tools/splitsteps.py). Text inside other braces
(\\mbox{...}, labels), math, comments and the other blocks (hint, analysis,
remark) is left alone; nothing is split before \\item, \\par, \\begin,
\\end or a displayed formula.
(2026-12-06: ported to the unified mms markup; before, it worked on
\\TeacherOnly{...} and \\subansweritem{...}.)
"""
import re
import sys

STARTS_LINE = re.compile(r'\s*(\\item\b|\\par\b|\\end\{|\\begin\{|\$\$|\\\[|$)')


def split_body(body, stats):
    out, i, n, depth, math = [], 0, len(body), 0, None
    while i < n:
        c = body[i]
        if c == '%' and (i == 0 or body[i - 1] != '\\'):
            j = body.find('\n', i)
            j = n if j < 0 else j
            out.append(body[i:j]); i = j; continue
        if c == '\\' and i + 1 < n:
            m = re.match(r'\\([A-Za-z]+|.)', body[i:])
            out.append(m.group(0)); i += len(m.group(0)); continue
        if c == '$':
            if body.startswith('$$', i):
                math = None if math == '$$' else ('$$' if math is None else math)
                out.append('$$'); i += 2; continue
            math = None if math == '$' else ('$' if math is None else math)
            out.append('$'); i += 1; continue
        if math is None:
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
            elif c == '．' and depth == 0:
                rest = body[i + 1:]
                m = re.match(r'[ \t]*(\n?)[ \t]*', rest)
                after = rest[m.end():]
                if after and not after.startswith('\n') and not STARTS_LINE.match(after) \
                        and after[0] not in '）)」”’】，；：．}':
                    out.append('．\n\n'); i += 1 + m.end(); stats['split'] += 1; continue
        out.append(c); i += 1
    return ''.join(out)


def env_bodies(text, names=('solution', 'proof')):
    """Yield (start, end) of the body of every \\begin{solution} / \\begin{proof} that answers
    an exercise (the blocks of a worked example are left alone, as the examples were before)."""
    owner = None
    for m in re.finditer(r'\\begin\{(example|exercise|%s)\}' % '|'.join(names), text):
        if m.group(1) in ('example', 'exercise'):
            owner = m.group(1)
        elif owner == 'exercise':
            end = text.find('\\end{%s}' % m.group(1), m.end())
            yield m.end(), end


def convert(text, stats):
    pieces, last = [], 0
    for a, b in env_bodies(text):
        pieces += [text[last:a], split_body(text[a:b], stats)]; last = b
    return ''.join(pieces) + text[last:]


def main(argv):
    check, total = '--check' in argv, 0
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
