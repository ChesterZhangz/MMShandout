#!/usr/bin/env python3
"""List exam problems used more than once within the same class.

    python3 Template/tools/check_duplicates.py 2026Fall

Labels are compared without the part marker, so 2024普陀一模·T18（1） and
2024普陀一模·T18（2） count as the same problem. The same problem may appear in
both classes; it may appear only once among all lessons of one class.
"""
import collections
import glob
import os
import re
import sys


def main(semester):
    used = collections.defaultdict(list)
    for path in sorted(glob.glob(os.path.join(semester, 'Lessons', '*', 'mms[12]-content.tex'))):
        if os.path.islink(os.path.dirname(path)):
            continue
        lesson = os.path.basename(os.path.dirname(path))
        cls = os.path.basename(path)[:4].upper()
        for m in re.finditer(r'\\begin\{example\}\[([^\]]*)\]', open(path, encoding='utf-8').read()):
            label = re.sub(r'（.*?）', '', m.group(1)).strip()
            if label:
                used[(cls, label)].append(lesson)
    dup = {k: v for k, v in used.items() if len(v) > 1}
    for (cls, label), lessons in sorted(dup.items()):
        print(f'{cls} {label}: {", ".join(lessons)}')
    print(f'{len(dup)} duplicate(s)')
    return 1 if dup else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
