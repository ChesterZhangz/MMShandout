#!/usr/bin/env python3
"""Write SOURCE_REGISTER.md, the single source ledger of ExerciseVIII, from
the SOURCES.md of every set (python3 scripts/gen_register.py)."""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = ['# ExerciseVIII 题源台账', '',
       '本文件由 `scripts/gen_register.py` 汇总各套 `Exercises/SetNN/SOURCES.md` 生成，不要手工修改；修改各套的 SOURCES.md 后重新生成。',
       '', '统计：']
rows, stats = [], {}
for d in sorted(glob.glob(os.path.join(ROOT, 'Exercises', 'Set[0-9][0-9]'))):
    p = os.path.join(d, 'SOURCES.md')
    if not os.path.exists(p):
        continue
    text = open(p, encoding='utf-8').read()
    nn = os.path.basename(d)[3:]
    rows.append(f'\n## 第{int(nn)}套（Set{nn}）\n')
    body = re.sub(r'^# .*\n', '', text, count=1)
    rows.append(body.strip() + '\n')
    for cat in ('原题', '规范化整理', '改编', '原创'):
        stats[cat] = stats.get(cat, 0) + len(re.findall(rf'\| EVIII-S{nn}-T\d+ \| {cat} \|', text))
out.append('；'.join(f'{k} {v} 题' for k, v in stats.items()) + '．')
open(os.path.join(ROOT, 'SOURCE_REGISTER.md'), 'w', encoding='utf-8').write('\n'.join(out + rows))
print(stats)
