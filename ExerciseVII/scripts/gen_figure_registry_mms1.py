#!/usr/bin/env python3
"""Regenerate the MMS1 unit figure registry (book/definition-figures.json:
unit_groups and Exercise assets) from the figure macros the twenty Exercises
actually call, and refresh each certificate's source path and SHA-256.
Chapter 0 entries are kept. citing_theories are kept per macro when the
labels still exist; a new macro starts with an empty list (2026-11-11).
(2026-12-06: ported to the unified mms markup: the figure files are those input by book/figures.tex;
a call inside \\begin{example} is placement "examples", one inside an exercise or its \\sidefigure
is placement "task"; the column count is that of the figurerow, or 1 for a lone \\centerfigure.)"""
import glob, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def main():
    reg_path = ROOT / 'book/definition-figures.json'
    d = json.loads(reg_path.read_text(encoding='utf-8'))
    old = {g['macro']: g for g in d['unit_groups']}
    sty = (ROOT / 'book/figures.tex').read_text(encoding='utf-8')
    sty = '\n'.join(l for l in sty.splitlines() if not l.lstrip().startswith('%'))
    files = re.findall(r'\\input\{(Exercises/Exercise\d\d/(?:example-)?figures[^}]*)\}', sty)
    files = [f[:-4] if f.endswith('.tex') else f for f in files]
    assets = [a for a in d['assets'] if a['source'].startswith('Chapters')]
    for a in assets:  # Chapter 0 assets: refresh the source hash (2026-12-06: recoloured / renamed by the migration)
        text = (ROOT / a['source']).read_text(encoding='utf-8')
        cp = ROOT / a['geometry_certificate']
        c = json.loads(cp.read_text(encoding='utf-8'))
        c['source_sha256'] = hashlib.sha256(text.encode('utf-8')).hexdigest()
        cp.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding='utf-8')
    defs = {}
    for f in files:
        src = f + '.tex'
        text = (ROOT / src).read_text(encoding='utf-8')
        for m in re.finditer(r'\\NewDocumentCommand\{\\(EVFig\w+)\}', text):
            defs[m.group(1)] = src
        cert = src.replace('figures', 'figures-geometry').replace('.tex', '.json')
        if (ROOT / cert).is_file():
            c = json.loads((ROOT / cert).read_text(encoding='utf-8'))
            c['source'] = src
            c['source_sha256'] = hashlib.sha256(text.encode('utf-8')).hexdigest()
            (ROOT / cert).write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding='utf-8')
            assets.append({'geometry_certificate': cert, 'source': src})
    labels = set()
    for f in glob.glob(str(ROOT / 'Exercises/Exercise*/*.tex')):
        labels |= set(re.findall(r'\\label\{([^}]*)\}', open(f, encoding='utf-8').read()))
    groups = []
    for n in range(1, 21):
        src = f'Exercises/Exercise{n:02d}/content.tex'
        raw = (ROOT / src).read_text(encoding='utf-8')
        code = '\n'.join('' if l.lstrip().startswith('%') else l.split('%')[0] for l in raw.splitlines())
        spans = lambda env: [(m.start(), code.index('\\end{%s}' % env, m.end())) for m in re.finditer(r'\\begin\{%s\}' % env, code)]
        examples, exercises = spans('example'), spans('exercise')
        theory = [x for env in ('definition', 'axiom', 'theorem', 'corollary') for x in spans(env)]
        for m in re.finditer(r'\\(EVFig\w+)(?![A-Za-z])', code):
            mac = m.group(1)
            block = (ROOT / defs[mac]).read_text(encoding='utf-8').split('\\NewDocumentCommand{\\' + mac + '}', 1)[1].split('\\NewDocumentCommand', 1)[0]
            in_ex = any(a <= m.start() < b for a, b in examples + theory)
            task = not in_ex and (any(a <= m.start() < b for a, b in exercises) or bool(re.search(r'\\sidefigure(?:\[[^]]*\])?\{[^{}]*\\' + mac + r'(?![A-Za-z])', code)))
            rows = re.findall(r'\\begin\{figurerow\}\{(\d+)\}', block)
            cols = 1 if task else (int(rows[0]) if rows else len(re.findall(r'\\(?:rowfigure|centerfigure)\b', block)))
            g = {'asset': defs[mac], 'macro': mac, 'source': src,
                 'placement': 'task' if task else 'examples', 'columns': cols}
            if task:
                g['task'] = len(re.findall(r'\\begin\{exercise\}', code[:m.start()]))
            g['citing_theories'] = [l for l in old.get(mac, {}).get('citing_theories', []) if l in labels]
            groups.append(g)
    d['unit_groups'], d['assets'] = groups, assets
    reg_path.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
    for g in groups:
        print(g['source'][10:20], g['macro'], g['placement'], g['columns'], g.get('task', ''), g['citing_theories'])

if __name__ == '__main__':
    main()
