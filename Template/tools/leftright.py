#!/usr/bin/env python3
"""Wrap every pair of mathematical brackets in \\left ... \\right.

    python3 Template/tools/leftright.py [--check] FILE...

Inside math ($...$, $$...$$, \\(...\\), \\[...\\]) the brackets
( ) [ ] \\{ \\} \\lvert \\rvert \\lVert \\rVert \\langle \\rangle \\lfloor \\rfloor
\\lceil \\rceil, bare or sized with \\big \\Big \\bigg \\Bigg (l/r), and the
sized bars \\bigl| ... \\bigr|, are paired and written as \\left X ... \\right Y.
Intervals may pair ( or [ with ) or ].

Left unchanged:
- a pair that is already \\left/\\right;
- a pair whose content reaches an alignment point & or a line break \\\\ at
  its own level (a \\left...\\right group cannot span them);
- a pair that crosses a brace group, and an unmatched bracket;
- [ ] that is an optional argument (\\sqrt[3], \\\\[2pt]);
- the argument of \\text, \\mbox, \\mathrm, \\operatorname, \\label, \\ref, ...;
- comments, tikzpicture bodies in content files, and TikZ calc ($ ... $).
With --check nothing is written.
"""
import re
import sys

OPEN = {'(': ')', '[': ']', r'\{': r'\}', r'\lvert': r'\rvert', r'\lVert': r'\rVert',
        r'\langle': r'\rangle', r'\lfloor': r'\rfloor', r'\lceil': r'\rceil'}
CLOSE = {v: k for k, v in OPEN.items()}
INTERVAL = {'(', '['}
ARGCMDS = {'text', 'mbox', 'textup', 'textrm', 'textnormal', 'hbox', 'operatorname',
           'label', 'ref', 'tag', 'mathrm', 'begin', 'end', 'textbf', 'term'}
OPTARG_AFTER = {r'\sqrt', r'\\', r'\xrightarrow', r'\xleftarrow'}
SIZED = re.compile(r'\\(big|Big|bigg|Bigg)[lrm]?$')
TOKEN = re.compile(r'\\[A-Za-z]+\*?|\\.|[{}]|\s+|.', re.S)


def convert_math(s, stats):
    toks = TOKEN.findall(s)
    n = len(toks)
    depth = [0] * n
    skip = [False] * n
    d = 0
    i = 0
    while i < n:
        t = toks[i]
        depth[i] = d
        if t.startswith('\\') and t[1:].rstrip('*') in ARGCMDS:
            j = i + 1
            while j < n and toks[j].isspace():
                j += 1
            if j < n and toks[j] == '{':
                k, dd = j, 0
                while k < n:
                    if toks[k] == '{':
                        dd += 1
                    elif toks[k] == '}':
                        dd -= 1
                        if dd == 0:
                            break
                    k += 1
                for m in range(j, min(k + 1, n)):
                    skip[m] = True
                    depth[m] = d
                i = k + 1
                continue
        if t == '{':
            d += 1
            depth[i] = d
        elif t == '}':
            depth[i] = d
            d -= 1
        i += 1

    items = []
    i = 0
    prev = None
    while i < n:
        t = toks[i]
        if skip[i] or t.isspace():
            if skip[i]:
                prev = None
            i += 1
            continue
        if t in (r'\left', r'\right', r'\middle'):
            j = i + 1
            while j < n and toks[j].isspace():
                j += 1
            side = {r'\left': 'open', r'\right': 'close', r'\middle': 'mid'}[t]
            if side != 'mid' and j < n:
                tok = toks[j]
                items.append({'size': i, 'delim': j, 'tok': tok, 'side': side,
                              'fixed': True, 'depth': depth[i]})
            i = j + 1
            prev = None
            continue
        if SIZED.match(t):
            j = i + 1
            while j < n and toks[j].isspace():
                j += 1
            if j < n:
                dt = toks[j]
                suffix = t[-1] if t[-1] in 'lr' else ''
                if dt in ('|', r'\|') and suffix:
                    bar = dt == '|'
                    side = 'open' if suffix == 'l' else 'close'
                    tok = (r'\lvert' if bar else r'\lVert') if side == 'open' else (r'\rvert' if bar else r'\rVert')
                    items.append({'size': i, 'delim': j, 'tok': tok, 'side': side,
                                  'fixed': False, 'depth': depth[i]})
                    i = j + 1
                    prev = None
                    continue
                if dt in OPEN or dt in CLOSE:
                    items.append({'size': i, 'delim': j, 'tok': dt,
                                  'side': 'open' if dt in OPEN else 'close',
                                  'fixed': False, 'depth': depth[i]})
                    i = j + 1
                    prev = None
                    continue
        if t in OPEN or t in CLOSE:
            if t == '[' and prev in OPTARG_AFTER:
                dd = 0
                while i < n:
                    if toks[i] == '[':
                        dd += 1
                    elif toks[i] == ']':
                        dd -= 1
                        if dd == 0:
                            break
                    i += 1
                i += 1
                prev = None
                continue
            items.append({'size': None, 'delim': i, 'tok': t,
                          'side': 'open' if t in OPEN else 'close',
                          'fixed': False, 'depth': depth[i]})
            i += 1
            prev = None
            continue
        prev = t if t.startswith('\\') else None
        i += 1

    pairs = []
    stack = []
    for it in items:
        if it['side'] == 'open':
            stack.append(it)
            continue
        if stack and stack[-1]['depth'] == it['depth']:
            op = stack[-1]
            if OPEN.get(op['tok']) == it['tok'] or (op['tok'] in INTERVAL and it['tok'] in (')', ']')):
                stack.pop()
                pairs.append((op, it))
                continue
        while stack and stack[-1]['depth'] > it['depth']:
            stats['unmatched'] += 1
            stack.pop()
        stats['unmatched'] += 1
    stats['unmatched'] += len(stack)

    edits = {}
    for op, cl in pairs:
        if op['fixed'] or cl['fixed']:
            continue
        a, b = op['delim'], cl['delim']
        if any(toks[k] in ('&', r'\\') and depth[k] == op['depth'] and not skip[k] for k in range(a + 1, b)):
            stats['spanning'] += 1
            continue
        if op['size'] is not None:
            edits[op['size']] = ''
        if cl['size'] is not None:
            edits[cl['size']] = ''
        edits[a] = r'\left' + op['tok']
        edits[b] = r'\right' + cl['tok']
        # a sized middle bar inside the pair (set-builder notation) grows with it
        for k in range(a + 1, b):
            if depth[k] == op['depth'] and not skip[k] and SIZED.match(toks[k]) and toks[k][-1] not in 'lr':
                j = k + 1
                while j < b and toks[j].isspace():
                    j += 1
                if j < b and toks[j] in ('|', r'\vert', r'\mid'):
                    edits[k] = r'\mathrel{}\middle'
                    edits[j] = '|' + r'\mathrel{}'
        stats['converted'] += 1

    out = []
    k = 0
    while k < n:
        if k in edits:
            new = edits[k]
            if new == '':
                # a removed size command: drop the spaces after it as well
                k += 1
                while k < n and toks[k].isspace():
                    k += 1
                continue
            if re.search(r'\\[A-Za-z]+$', new) and k + 1 < n and re.match(r'[A-Za-z]', toks[k + 1]):
                new += ' '
            out.append(new)
        else:
            out.append(toks[k])
        k += 1
    return ''.join(out)


MATH = re.compile(r'\$\$(.+?)\$\$|\$(.+?)\$|\\\((.+?)\\\)|\\\[(.+?)\\\]', re.S)


def convert_text(text, stats, figure=False):
    masked = re.sub(r'(?<!\\)%[^\n]*', lambda m: '\0' * len(m.group(0)), text)
    if not figure:
        masked = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}',
                        lambda m: '\0' * len(m.group(0)), masked, flags=re.S)
    out = []
    pos = 0
    for m in MATH.finditer(masked):
        if '\0' in m.group(0):
            continue
        s = m.start()
        if figure and s > 0 and masked[s - 1] == '(':
            continue
        span = next(sp for sp in (m.span(1), m.span(2), m.span(3), m.span(4)) if sp[0] >= 0)
        out.append(text[pos:span[0]])
        out.append(convert_math(text[span[0]:span[1]], stats))
        pos = span[1]
    out.append(text[pos:])
    return ''.join(out)


def main(argv):
    check = '--check' in argv
    files = [a for a in argv if not a.startswith('--')]
    total = {'converted': 0, 'spanning': 0, 'unmatched': 0}
    for f in files:
        stats = dict.fromkeys(total, 0)
        text = open(f, encoding='utf-8').read()
        new = convert_text(text, stats, figure='figures' in f.rsplit('/', 1)[-1])
        for key in total:
            total[key] += stats[key]
        print(f'{f}: {stats}')
        if not check and new != text:
            open(f, 'w', encoding='utf-8').write(new)
    print('total', total)


if __name__ == '__main__':
    main(sys.argv[1:])
