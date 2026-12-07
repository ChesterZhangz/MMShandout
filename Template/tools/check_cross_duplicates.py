#!/usr/bin/env python3
"""Cross-semester duplicate check, per class (MMS1 / MMS2).

    python3 Template/tools/check_cross_duplicates.py [--sim 0.6]

1. Same exam problem (source label without part marker) used twice in one class
   across all semesters.
2. Near-identical stems in one class (character 3-gram Jaccard >= --sim after
   removing TeX commands and digits), including original problems.
Exit status 1 when anything is found.
"""
import glob, os, re, sys, collections, itertools

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EX = re.compile(r'\\begin\{example\}(?:\[([^\]]*)\])?(?:\[[^\]]*\])?(?:\[[^\]]*\])?\s*(.*?)\\end\{example\}', re.S)

def norm(t):
    t = re.sub(r'\\begin\{choices\}.*?\\end\{choices\}', '', t, flags=re.S)
    t = re.sub(r'\\[a-zA-Z]+', ' ', t)
    t = re.sub(r'[0-9{}$\\\s_^()（）,，.．、;；:：\[\]]', '', t)
    return t

def grams(t, n=3):
    return {t[i:i+n] for i in range(len(t) - n + 1)}

def main():
    sim = 0.6
    if '--sim' in sys.argv:
        sim = float(sys.argv[sys.argv.index('--sim') + 1])
    items = collections.defaultdict(list)
    for sem in ('2026Fall', '2027Winter'):
        for p in sorted(glob.glob(os.path.join(ROOT, sem, 'Lessons', 'Lesson*', 'mms[12]-content.tex'))):
            cls = os.path.basename(p)[:4].upper()
            les = os.path.basename(os.path.dirname(p))
            for k, m in enumerate(EX.finditer(open(p, encoding='utf-8').read()), 1):
                label = re.sub(r'（.*?）', '', m.group(1) or '').strip()
                items[cls].append((f'{sem}/{les}/E{k:02d}', label, grams(norm(m.group(2)))))
    bad = 0
    for cls, lst in sorted(items.items()):
        by = collections.defaultdict(list)
        for loc, label, _ in lst:
            if label:
                by[label].append(loc)
        for label, locs in sorted(by.items()):
            if len(locs) > 1:
                bad += 1
                print(f'SAME-SOURCE {cls} {label}: {", ".join(locs)}')
        for (a, la, ga), (b, lb, gb) in itertools.combinations(lst, 2):
            if not ga or not gb:
                continue
            j = len(ga & gb) / len(ga | gb)
            if j >= sim:
                bad += 1
                print(f'SIMILAR {cls} {j:.2f} {a} [{la or "原创"}] ~ {b} [{lb or "原创"}]')
    print(f'{bad} issue(s)')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
