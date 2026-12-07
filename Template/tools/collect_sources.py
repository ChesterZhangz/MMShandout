#!/usr/bin/env python3
"""Collect every lesson's SOURCES.md into one semester register.

    python3 Template/tools/collect_sources.py 2026Fall

Writes <semester>/registers/HANDOUT-SOURCE_REGISTER.md. Each lesson's own
SOURCES.md stays the authority; this file is regenerated from them.
"""
import glob
import os
import re
import sys


def main(semester):
    name = os.path.basename(os.path.abspath(semester))
    parts = [f'# {name} 课堂讲义题源台账\n',
             '本文件由 `Template/tools/collect_sources.py` 从各课 `Lessons/LessonNN/SOURCES.md` 汇总生成，'
             '以各课清单及紧邻例题的题源注释为准。同一考试题在同一班级的全部课次中只使用一次'
             '（`Template/tools/check_duplicates.py` 检查）。\n']
    for path in sorted(glob.glob(os.path.join(semester, 'Lessons', 'Lesson*', 'SOURCES.md'))):
        text = open(path, encoding='utf-8').read().strip()
        text = re.sub(r'(?m)^(#+)', r'#\1', text)          # demote headings by one level
        parts.append(f'\n<!-- {os.path.relpath(path, semester)} -->\n\n{text}\n')
    out = os.path.join(semester, 'registers', 'HANDOUT-SOURCE_REGISTER.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(parts))
    print(out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
