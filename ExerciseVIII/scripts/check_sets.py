#!/usr/bin/env python3
r"""Source checks for the ExerciseVIII timed sets.

    python3 scripts/check_sets.py            # every Exercises/SetNN
    python3 scripts/check_sets.py 03 04      # some sets

Per set: \unit and \answertable; items 1-11, 13-15 (short) and 17-20 (long,
with \partmarks) in order, numbered by position (\setcounter before 13 and 17);
the mark lists (17-19 sum 14, 20 is 4,6,8); a source comment before every item; exam label present exactly for 原题/改编; at most four 原创;
one recorded blank per short item, choices for 13-15; a solution for every
item; writing space and solution marks equal to the marks of each part;
SOURCES.md lists every ID; blueprint.json has the 18 items and 122 marks.
Across sets: no exam problem twice, none in the fall/winter used list.
Prints the module totals against the targets of 编写计划.md (section 五.4).
Exit 1 on any error.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USED = os.path.join(ROOT, '..', 'ExerciseVII', 'research', 'USED_SOURCES.tsv')
SHORT = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15]
LONG = [17, 18, 19, 20]
MARKS = {i: (4 if i <= 6 else 5) for i in range(1, 12)}
MARKS.update({13: 4, 14: 4, 15: 5, 17: 14, 18: 14, 19: 14, 20: 18})
TARGET = {'集合与逻辑': 4, '不等式': 5, '函数（不含导数）': 5, '导数': 14, '三角与解三角形': 10,
          '平面向量、复数': 9, '数列': 6, '计数与二项式定理': 8, '概率与统计': 22,
          '立体几何': 19, '圆锥曲线': 20}
# Source files whose names are garbled or irregular, mapped to exam labels
# by their cover titles (scripts/garbled-names.json).
# Labels whose possible earlier use was checked by comparing the texts and
# found to be a different problem (scripts/verified-distinct.json).
DISTINCT = json.load(open(os.path.join(ROOT, 'scripts', 'verified-distinct.json'), encoding='utf-8'))
GARBLED = json.load(open(os.path.join(ROOT, 'scripts', 'garbled-names.json'), encoding='utf-8'))


def used_exam_problems():
    used = set()
    if not os.path.exists(USED):
        return used
    for line in open(USED, encoding='utf-8'):
        if line.startswith('#'):
            continue
        p = line.rstrip('\n').split('\t')
        m = re.match(r'\d+-(\d{4})(.+?)(一模|二模)\.pdf', p[0]) if len(p) > 1 else None
        if m and p[0] not in GARBLED:
            used.add(f'{m.group(1)}{m.group(2)}{m.group(3)}·{p[1]}')
        elif len(p) > 1 and p[0] in GARBLED:
            used.add(f'{GARBLED[p[0]]}·{p[1]}')
    return used


def labels_in_earlier_files():
    """Exam labels written in the handouts, ExerciseVII, the fall homework
    book and FirstRoundReview (the same files as scripts/check_stems.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('check_stems', os.path.join(ROOT, 'scripts', 'check_stems.py'))
    cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
    # Short labels "2024徐汇二模·T17" name the 届 (the convention of this book)
    # and count as certain uses.  Long labels "2025年奉贤区一模·T7" (fall
    # homework) are not consistent: some name the calendar year of the exam (a
    # 一模 of December 2025 belongs to the 2026届), some the 届.  Both readings
    # are returned as possible uses; check_set reports them as warnings, to be
    # settled by comparing the problem texts (scripts/check_stems.py).
    short = re.compile(r'(20\d\d)\s*([\u4e00-\u9fff]{2})(一模|二模)\s*[·\.．]\s*T(\d+)')
    long_ = re.compile(r'(20\d\d)\s*(年|届)\s*([\u4e00-\u9fff]{2})(?:新区|区)?\s*(一模|二模)\s*[·\.．]\s*T(\d+)')
    found, maybe = set(), set()
    for path in cs.old_sources():
        try:
            text = cs.read_source(path)
        except (UnicodeDecodeError, OSError):
            continue
        for m in short.finditer(text):
            found.add(f'{m.group(1)}{m.group(2)}{m.group(3)}·T{m.group(4)}')
        for m in long_.finditer(text):
            y = int(m.group(1))
            years = {y, y + 1} if (m.group(2) == '年' and m.group(4) == '一模') else {y}
            for year in years:
                maybe.add(f'{year}{m.group(3)}{m.group(4)}·T{m.group(5)}')
    cs.report_skipped()
    return found, maybe


def items(src):
    """(kind, number, marks, stem, solution, comment, label) for every exercise,
    numbered by position (1-11, 13-15, 17-20).  label is the source argument
    of \\begin{exercise}[source]."""
    out = []
    pat = re.compile(r'((?:^%[^\n]*\n)*)\\begin\{exercise\}(?:\[([^\]]*)\])?(.*?)\\end\{exercise\}'
                     r'(?:\s*\\begin\{approach\}.*?\\end\{approach\})?'
                     r'\s*\\begin\{solution\}(.*?)\\end\{solution\}', re.S | re.M)
    for k, m in enumerate(pat.finditer(src)):
        n = (SHORT + LONG)[k] if k < len(SHORT + LONG) else 100 + k
        marks = re.search(r'\\partmarks\{([\d,]+)\}', m.group(3))
        out.append(('long' if marks else 'short', n, marks.group(1) if marks else None,
                    m.group(3), m.group(4), m.group(1), m.group(2) or ''))
    return out


def check_set(nn, errors, seen, used, totals, maybe=frozenset()):
    d = os.path.join(ROOT, 'Exercises', f'Set{nn}')
    src = open(os.path.join(d, 'content.tex'), encoding='utf-8').read()
    # The lines with which the set compiles by itself (styles/mmsunit.cls).
    src = re.sub(r'^(?:\\documentclass\[[^\]\n]*\]\{mmsunit\}[^\n]*|\\(?:begin|end)\{document\})[ \t]*\n', '', src, flags=re.M)
    err = lambda msg: errors.append(f'Set{nn}: {msg}')
    if not src.startswith('% !FRR editorial-standard: 2026-07'):
        err('missing editorial-standard header')
    if f'\\unit{{{nn}}}' not in src:
        err('missing \\unit')
    if not src.rstrip().endswith('\\answertable'):
        err('must end with \\answertable')
    for sec in ('填空题', '选择题', '解答题'):
        if f'\\section{{{sec}}}' not in src:
            err(f'missing section {sec}')
    for first, num in (('选择题', 12), ('解答题', 16)):
        if f'\\section{{{first}}}' in src and f'\\setcounter{{exercise}}{{{num}}}' not in src:
            err(f'missing \\setcounter{{exercise}}{{{num}}} after \\section{{{first}}}')
    its = items(src)
    nums = [it[1] for it in its]
    if nums != SHORT + LONG:
        err(f'items {nums} != {SHORT + LONG}')
    ids, originals = [], 0
    for kind, n, marks, stem, sol, comment, label in its:
        body = stem + sol
        want = 'short' if n in SHORT else 'long'
        if kind != want:
            err(f'T{n} should be {want} (\\partmarks only in 17-20)')
        mid = re.search(r'题源ID：(EVIII-S(\d\d)-T(\d\d))', comment)
        cat = re.search(r'类别：(原题|规范化整理|改编|原创)', comment)
        if not mid or mid.group(2) != nn or int(mid.group(3)) != n:
            err(f'T{n}: source comment with 题源ID：EVIII-S{nn}-T{n:02d} missing')
        else:
            ids.append(mid.group(1))
        if not cat:
            err(f'T{n}: 类别 missing')
        labels = [label] if label else []
        if cat and cat.group(1) == '原创':
            originals += 1
            if labels:
                err(f'T{n}: 原创 must not carry a source label')
        elif cat:
            if len(labels) != 1:
                err(f'T{n}: needs exactly one source label \\begin{{exercise}}[source]')
            for lab in labels:
                base = re.sub(r'（.*?）', '', lab)
                if base in seen:
                    err(f'T{n}: {lab} already used in Set{seen[base]}')
                seen[base] = nn
                if base in used:
                    err(f'T{n}: {lab} was used before (USED_SOURCES.tsv or an earlier source file)')
                elif base in maybe and base not in DISTINCT:
                    print(f'WARN Set{nn}: T{n}: {lab} may match a long-form label in an earlier file; compare the texts (check_stems.py)')
        if kind == 'short':
            recorded = len(re.findall(r'\\blank(?!\*)', stem)) + len(re.findall(r'\\choice\{', stem))
            if recorded != 1 or (n >= 13) != ('\\choice{' in stem):
                err(f'T{n}: needs exactly one recorded answer (\\blank in 1-11, \\choice in 13-15)')
            if (n >= 13) != ('\\begin{choices}' in stem):
                err(f'T{n}: choices only and always in 13-15')
        else:
            parts = [int(x) for x in marks.split(',')]
            if sum(parts) != MARKS[n] or (n == 20 and parts != [4, 6, 8]):
                err(f'T{n}: marks {parts}')
            got = {}
            if '\\begin{parts}' not in stem:
                err(f'T{n}: the stem needs \\begin{{parts}}')
            else:
                plist = re.search(r'\\begin\{parts\}(.*?)\\end\{parts\}', stem, re.S).group(1)
                items_ = re.split(r'\\item\b', plist)[1:]
                if len(items_) != len(parts):
                    err(f'T{n}: parts must have one \\item per mark {parts}')
                elif any('\\answerspace{' not in x for x in items_):
                    err(f'T{n}: every part needs \\answerspace')
            if '\\begin{parts}' in sol:
                slist = re.search(r'\\begin\{parts\}(.*?)\\end\{parts\}', sol, re.S).group(1)
                for k, chunk in enumerate(re.split(r'\\item\b', slist)[1:], 1):
                    got[k] = sum(int(x) for x in re.findall(r'\\score\{(\d+)\}', chunk))
            if got != {i + 1: p for i, p in enumerate(parts)}:
                err(f'T{n}: solution marks {got} != {parts}')
    if originals > 4:
        err(f'{originals} originals (at most 4)')
    srcmd = os.path.join(d, 'SOURCES.md')
    if not os.path.exists(srcmd):
        err('SOURCES.md missing')
    else:
        text = open(srcmd, encoding='utf-8').read()
        for i in ids:
            if i not in text:
                err(f'{i} not in SOURCES.md')
    bp = os.path.join(d, 'blueprint.json')
    if not os.path.exists(bp):
        err('blueprint.json missing')
    else:
        b = json.load(open(bp, encoding='utf-8'))['items']
        if sorted(int(k) for k in b) != SHORT + LONG:
            err('blueprint items incomplete')
        for k, (mod, pts) in b.items():
            if pts != MARKS[int(k)]:
                err(f'blueprint T{k}: {pts} marks')
            if mod not in TARGET:
                err(f'blueprint T{k}: unknown module {mod}')
            totals[mod] = totals.get(mod, 0) + pts
    if not os.path.exists(os.path.join(d, 'checks', 'verify.py')):
        err('checks/verify.py missing')


def main(args):
    sets = args or sorted(os.path.basename(os.path.dirname(p))[3:]
                          for p in glob.glob(os.path.join(ROOT, 'Exercises', 'Set[0-9][0-9]', 'content.tex')))
    errors, seen, totals = [], {}, {}
    certain, maybe = labels_in_earlier_files()
    used = used_exam_problems() | certain
    for nn in sets:
        check_set(nn, errors, seen, used, totals, maybe - used)
    for e in errors:
        print('ERROR', e)
    n = len(sets)
    print(f'{n} set(s) checked, {len(errors)} error(s)')
    print('模块        合计  每套平均  目标')
    for mod, t in TARGET.items():
        got = totals.get(mod, 0)
        print(f'{mod:10s} {got:5d}  {got / max(n, 1):7.1f}  {t:4d}')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
