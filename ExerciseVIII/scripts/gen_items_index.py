#!/usr/bin/env python3
"""Write planning/items-index.md, the index of every item of the finished
sets (source label and the head of the stem, with the parts of 17-20), which
the writers of later sets compare against.

    python3 scripts/gen_items_index.py
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'planning', 'items-index.md')
HEAD = """# 已完成各套的题目索引（编写新套时对照，避免情境、算式或题型过近）

由 `scripts/gen_items_index.py` 生成，格式：套-题号　来源　题干开头（第 17—20 题另列各问）。编写新套时逐条对照：同一情境、同一算式、同一题型的选择题都不得再用；同一周的两套（第六、七套，第十二、十三套，第十七、十八套）尤其要避开。第 17—20 题的各问须符合 `planning/item-style.md` 第三节，并与已有各套的设问类型错开。
"""
CN = '一二三四五六七八九十'


def cn(n):
    if n <= 10:
        return CN[n - 1]
    return ('二十' if n >= 20 else '十') + (CN[n % 10 - 1] if n % 10 else '')


def clean(t):
    t = re.sub(r'(?m)%.*$', '', t)
    t = re.sub(r'\\begin\{(tikzpicture|choices|center)\}.*?\\end\{\1\}', ' ', t, flags=re.S)
    t = re.sub(r'\[0pt\]\[\{\s*\}\]', ' ', t)
    t = re.sub(r'\\(partmarks|answerspace)\{[^}]*\}', '', t)
    t = re.sub(r'\\blank\*?(\[[^]]*\])?\{[^}]*\}', '＿', t)
    t = re.sub(r'\\choice\{[^}]*\}', '（　）', t)
    t = re.sub(r'\\(begin|end)\{(parts|statements)\}', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def main():
    out = [HEAD]
    for d in sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, 'Exercises', 'Set[0-9][0-9]', 'content.tex'))):
        nn = os.path.basename(d)[3:]
        src = open(os.path.join(d, 'content.tex'), encoding='utf-8').read()
        out.append(f'\n## 第{cn(int(nn))}套\n')
        numbers = list(range(1, 12)) + [13, 14, 15] + list(range(17, 21))
        for k, m in enumerate(re.finditer(r'\\begin\{exercise\}(?:\[([^\]]*)\])?(.*?)\\end\{exercise\}', src, re.S)):
            lab = m.group(1) or '原创'
            body = m.group(2)
            if '\\begin{parts}' in body:
                stem, _, rest = body.partition('\\begin{parts}')
                parts = re.split(r'\\item\b', rest.split('\\end{parts}')[0])[1:]
                text = clean(stem)[:110] + ' ' + ' '.join(f'（{i}）{clean(p)[:70]}' for i, p in enumerate(parts, 1))
            else:
                text = clean(body)[:120]
            out.append(f'- {nn}-{numbers[k]}　{lab}　{text}')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'wrote {os.path.relpath(OUT, ROOT)}')


if __name__ == '__main__':
    main()
