#!/usr/bin/env python3
"""MMS2 homework: list exam problems used twice in the book or already used
elsewhere (research/USED_SOURCES.tsv, built from 2026Fall, 2027Winter,
FirstRoundReview and the MMS1 book).  Also reports per-section counts of
solution problems, short items, hint blocks and originals.
(2026-12-06: ported to the unified mms markup: \\begin{exercise}[source],
\\answerspace, \\begin{hint}.)

    python3 scripts/check_mms2_sources.py
"""
import collections, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(label):
    label = re.sub(r'（[^）]*）|\([^)]*\)', '', label)
    for w in ['年', '区', '高考', '卷', '数学', '新课标', '·', ' ', '　', '第', '题', '普通']:
        label = label.replace(w, '')
    return label.strip()


def main():
    used_elsewhere = {}
    for line in open(os.path.join(ROOT, 'research/USED_SOURCES.tsv'), encoding='utf-8'):
        if line.startswith('#'):
            continue
        cells = line.rstrip('\n').split('\t')
        if len(cells) == 2:
            used_elsewhere[cells[0]] = cells[1]
        elif len(cells) == 3:
            used_elsewhere[(os.path.basename(cells[0]), cells[1])] = cells[2]
    seen = collections.defaultdict(list)
    bad = 0
    for path in sorted(glob.glob(os.path.join(ROOT, 'Exercises-MMS2/Exercise[0-9][0-9]/content.tex'))):
        nn = os.path.basename(os.path.dirname(path))[-2:]
        text = open(path, encoding='utf-8').read()
        tasks = re.findall(r'\\begin\{exercise\}.*?\\end\{exercise\}', text, re.S)
        long_ = sum(1 for t in tasks if r'\answerspace' in t)
        hints = text.count(r'\begin{hint}')
        orig = len(re.findall(r'题源ID：[^；]*；类别：原创', text))
        print(f'Exercise {nn}: {len(tasks)} tasks, {long_} with writing space, '
              f'{len(tasks)-long_} short, {orig} original, {hints} hint')
        if hints:
            bad += 1
        for m in re.finditer(r'\\begin\{exercise\}\[([^\]]+)\]', text):
            key = norm(m.group(1))
            seen[key].append(nn)
            if key in used_elsewhere:
                print(f'  USED ELSEWHERE: {m.group(1)} -> {used_elsewhere[key]}')
                bad += 1
        for m in re.finditer(r'精确路径：([^；\n]*)；\s*题号：([^；\n]*)', text):
            base = os.path.basename(m.group(1).split('（')[0].split(' ')[0])
            t = re.sub(r'[（(].*', '', m.group(2).strip())
            if (base, t) in used_elsewhere:
                print(f'  USED ELSEWHERE (path): {base} {t} -> {used_elsewhere[(base, t)]}')
                bad += 1
    for key, where in seen.items():
        if len(where) > 1:
            print(f'DUPLICATE IN MMS2: {key} in Exercises {", ".join(where)}')
            bad += 1
    print('OK' if not bad else f'{bad} problem(s)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
