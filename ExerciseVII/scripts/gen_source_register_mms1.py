#!/usr/bin/env python3
"""Regenerate the MMS1 chapter tables of SOURCE_REGISTER.md from the
题源ID comments in Exercises/Exercise01-20/content.tex (2026-11-10).
The 第0章、K/T、版本边界 and MMS2 sections are kept as they are.
(2026-12-06: ported to the unified mms markup; the examination source is now the first optional
argument of the exercise or example that follows the comment, formerly \\ExamSource.)"""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = [('一', '计数、概率与统计', 1, 4, '寒假讲义第一至三课'),
            ('二', '命题与证明方法', 5, 9, '寒假讲义第四课、第十课'),
            ('三', '极限、连续与导数', 10, 15, '寒假讲义第五至九课'),
            ('四', '向量、解析几何与空间', 16, 20, '秋季讲义的上海卷考点')]
HEAD = ('| 题目 ID | 位置 | 教学功能与新增证明要求 | 类别 | 年份、考试及地区 | 精确路径 | 题号 | 计数单元 | 题面复核 | 独立复算 | 设计范围 |\n'
        '|---|---|---|---|---|---|---|---|---|---|---|\n')
cell = lambda s: s.replace('|', '\\|').strip()

def rows(n):
    text = (ROOT / f'Exercises/Exercise{n:02d}/content.tex').read_text(encoding='utf-8')
    marks = list(re.finditer(r'(?m)^\s*%\s*题源ID：([^\n]+)', text))
    out = []
    for i, m in enumerate(marks):
        f = {k.strip(): v.strip() for k, v in re.findall(r'([^；：]+)：([^；]+)', '题源ID：' + m.group(1))}
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        src = re.search(r'\\begin\{(?:exercise|example)\}\[([^\]\[]+)\]', text[m.end():end])
        kind = f.get('类别', '')
        exam = src.group(1) if (src and kind != '原创') else '不适用'
        ident = f['题源ID']
        pos = f'Exercise {n:02d} ' + (f['题号'] if f.get('题号', '').startswith('例')
                                      else '第' + str(int(re.sub(r'\D', '', ident.split('-')[-1]))) + '题')
        out.append('| ' + ' | '.join(cell(x) for x in [
            ident, pos, f.get('教学功能', f.get('范围', '')), kind, exam, f.get('精确路径', ''),
            f.get('题号', ''), '1', '渲染原页核对' if kind != '原创' else '本地复核',
            'checks/verify.py', f.get('范围', '')]) + ' |')
    return out

def main():
    path = ROOT / 'SOURCE_REGISTER.md'
    text = path.read_text(encoding='utf-8')
    start = text.index('## 第一章')
    end = text.index('## 第0章基础')
    body = []
    for num, title, a, b, lesson in CHAPTERS:
        r = [row for n in range(a, b + 1) for row in rows(n)]
        body.append(f'## 第{num}章（{a:02d}—{b:02d}，{title}）\n\n对应{lesson}。\n\n' + HEAD + '\n'.join(r) + '\n\n')
    path.write_text(text[:start] + ''.join(body) + text[end:], encoding='utf-8')
    print(sum(len(rows(n)) for n in range(1, 21)), 'rows')

if __name__ == '__main__':
    main()
