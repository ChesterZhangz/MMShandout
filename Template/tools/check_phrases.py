#!/usr/bin/env python3
"""Flag colloquial or filler wording in handout content files.

Forbidden patterns follow STYLE-GUIDE.md (七), HANDOUT-GUIDE.md and 排版、数学书写与作图规范 3.2;
"limited" lines list words of 3.3 whose use must be checked by hand.

    python3 Template/tools/check_phrases.py 2026Fall/Lessons/LessonNN/mms1-content.tex ...

Comment lines are ignored. Every hit is printed with its context; the exit
status is 1 when a forbidden pattern occurs.
"""
import re
import sys

FORBIDDEN = [
    '把(?!握)', r'\\tip\{', '不是[^．；]*?而是', '突破口', '巧合', '顺带', '别忘', '正好', '就只剩', '最快',
    '马上', '立刻', '(?<!联)立即', '一眼', '秒杀', '套路', '秘诀', '技巧性', '我们', '你', '轻松', '(?<!高)一下',
    '东西', '事情', '剩下的', '搞', '弄', '拿来', '换成', '变成', '翻译', '看出', '看成', '记住',
    '熟悉的', '套用', '万能', '的话', '肯定', '绝对不', '送分', '陷阱', '坑', '捷径', '很', '非常(?!数)',
    '这道题', '本题的设计', '(?<!国学)经典', '常考', '注意到', '其实', '就是', '竖直的直线', '水平的直线',
    '课程定位', '教学重点', '授课定位', '本节', '本课将', '下面我们', '大家', '同学们',
    # FirstRoundReview 排版、数学书写与作图规范 3.2
    '核验', '端点归属', '接触点归属', '结论落点', '知识链路', '显然', '易知', '不难', '容易得到',
    '直接可得', '显而易见', '来看', '看一下', '想一想', '千万', '当然', '也就是说', '本题考查',
    '这里重点', '后面会用到', '为了完整起见', '本质上', '核心在于', '最不利', '更充分', '更必要',
    '先给出', '先收住', '先看', '再说', '卡住', '锁定', '抓住', '难道', '务必', '请', '尝试',
    '观察后', '基础题', '标准题', '中档题', '难题',
]
# 规范 3.3：限定使用的词语，逐条人工判断是否满足使用条件
LIMITED = ['直接', '只需', '同理', '不妨', '观察', '注意', '上述', '前者', '后者', '充分大', '充分小']


def main(paths):
    bad = False
    for path in paths:
        text = re.sub(r'(?m)^\s*%.*$', '', open(path, encoding='utf-8').read())
        hits = []
        for pattern in FORBIDDEN:
            for m in re.finditer(pattern, text):
                s = m.start()
                hits.append((pattern, text[max(0, s - 24):s + 24].replace('\n', ' ')))
        print(f'== {path}: {len(hits)} hit(s)')
        for pattern, ctx in hits:
            print(f'  [{pattern}] {ctx}')
        bad = bad or bool(hits)
        for pattern in LIMITED:
            for m in re.finditer(pattern, text):
                s = m.start()
                print(f'  limited [{pattern}] {text[max(0, s - 24):s + 24]}'.replace('\n', ' '))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
