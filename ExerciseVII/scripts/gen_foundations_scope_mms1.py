#!/usr/bin/env python3
"""Rebuild the definition ledger of book/foundations-scope.json from the
definitions actually declared in Chapter 0 and the twenty Exercises, in book
order (2026-11-12; 2026-12-06 ported to the definition environment of the unified mms markup). Each entry keeps its old reason when there is one; used_by
lists the Exercises that reference the label (or, for an unreferenced Chapter 0
entry, those that use its title words)."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def main():
    path = ROOT / 'book/foundations-scope.json'
    scope = json.loads(path.read_text(encoding='utf-8'))
    old = {item['label']: item for item in scope['definitions']}
    content = (ROOT / 'Chapters/Chapter00/content.tex').read_text(encoding='utf-8')
    files = [f if f.endswith('.tex') else f + '.tex' for f in re.findall(r'\\input\{([^}]*)\}', content)]
    order = []
    pat = r'\\begin\{definition\}(?:\[([^\]]*)\])?\\label\{([^}]*)\}'
    for f in files:
        text = (ROOT / f).read_text(encoding='utf-8')
        order += [(m.group(2), m.group(1) or '', '00') for m in re.finditer(pat, text)]
    units = {n: (ROOT / f'Exercises/Exercise{n:02d}/content.tex').read_text(encoding='utf-8') for n in range(1, 21)}
    for n, text in units.items():
        order += [(m.group(2), m.group(1) or '', f'{n:02d}') for m in re.finditer(pat, text)]
    defs = []
    for label, title, owner in order:
        used = {f'{n:02d}' for n, text in units.items() if '{' + label + '}' in text}
        if owner != '00':
            used.add(owner)
        # Basic notation is used everywhere without a citation of its label.
        notation = {'def:foundation:sets': r'\\in\b|\\varnothing|\\mid',
                    'def:foundation:number-sets': r'\\N\b|\\R\b|\\Z\b|\\Q\b'}
        if not used and label in notation:
            used = {f'{n:02d}' for n, text in units.items() if re.search(notation[label], text)}
        if not used:
            keys = [k for k in re.split(r'[、与及和]', title) if k]
            used = {f'{n:02d}' for n, text in units.items() if any(k in text for k in keys)}
        if not used:  # keep a hand-registered dependency when neither the label nor the title words are found
            used = set(old.get(label, {}).get('used_by', []))
        reason = old.get(label, {}).get('reason') or (
            '本节就近定义，供本节示范与习题使用' if owner != '00' else '各节使用的基础概念')
        defs.append({'label': label, 'reason': reason, 'used_by': sorted(used)})
        if not used:
            print('NO USE:', label, title)
    scope['definitions'] = defs
    scope['completed_units'] = [f'{n:02d}' for n in range(1, 21)]
    labels = {d['label'] for d in defs}
    scope['excluded_definition_labels'] = sorted(set(scope.get('excluded_definition_labels', [])) - labels)
    path.write_text(json.dumps(scope, ensure_ascii=False, indent=2), encoding='utf-8')
    print(len(defs), 'definitions')

if __name__ == '__main__':
    main()
