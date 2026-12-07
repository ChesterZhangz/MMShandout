#!/usr/bin/env python3
"""Claim an exam problem for one class before using it (avoids two editors
picking the same new problem at the same time).

    python3 Template/tools/claim_problem.py MMS2 2024闵行二模·T17 2026Fall/Lesson05
Exit 0 and record the claim if the problem (part marker ignored) is unused in
that class in every lesson file of both semesters and unclaimed; exit 1 otherwise.
"""
import fcntl, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLAIMS = os.path.join(ROOT, 'reports', 'dedup', 'CLAIMS.txt')

def base(label):
    return re.sub(r'（.*?）', '', label).strip()

def main(cls, label, where):
    cls = cls.upper(); b = base(label)
    os.makedirs(os.path.dirname(CLAIMS), exist_ok=True)
    with open(CLAIMS, 'a+', encoding='utf-8') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) >= 2 and p[0] == cls and base(p[1]) == b:
                print(f'TAKEN (claimed): {line.strip()}'); return 1
        for p in glob.glob(os.path.join(ROOT, '20*', 'Lessons', 'Lesson*', f'{cls.lower()}-content.tex')):
            for m in re.finditer(r'\\begin\{example\}\[([^\]]*)\]', open(p, encoding='utf-8').read()):
                if base(m.group(1)) == b:
                    print(f'TAKEN (used): {p}'); return 1
        f.write(f'{cls}\t{label}\t{where}\n')
    print('CLAIMED'); return 0

if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:4]))
