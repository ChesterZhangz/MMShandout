# 思维图多样化与难题探索（2026-11-10，用户已批准）＋ 真题偏少课的原创题替换

工作目录 /Users/chesterzhang/Desktop/Viquard/MMS课程/MMSHandout。文件系统较慢，命令加长 timeout；临时文件放你自己的子目录（scratchpad/<你的组名>/），不要与他人同名。

## 用户原话
“思维图也没有必要全是欲求开头，可以稍微变换一下！对合适的问题可以用更合适的导图！特别是一些难题，我希望都有对应的思路探索！”；“我希望的是至少所有的讲义都可以找到一些符合的题目！”

## 必读
1. Template/HANDOUT-GUIDE.md 第三节“思维图【思路】”全部规则，特别是 2026-11-10 新增的五种形式及适用场景。
2. 范例（先看 PDF 成品再看源码）：
   - 探索过程：2026Fall/Lessons/Lesson19/mms1-content.tex 例 5（2022黄浦一模·T12），成品 2026Fall/output/pdf/lessons/Lesson19/2025MMS1-L19-教师版.pdf 第 6 页；
   - 特征联想＋分类树：2026Fall/Lessons/Lesson16/mms2-content.tex 例 6，成品 …/Lesson16/2025MMS2-L16-教师版.pdf 第 7 页；
   - 逆推型：2026Fall/Lessons/Lesson10/mms2-content.tex 例 9。
3. 宏（Template/styles/mms-handout.sty，不得修改）：\goal \from \so \need \paths \ok \no；\cue{特征}{联想}（写在 thinkmap 中的普通段落，不放进 \map）；\casesplit{依据}{\when{条件}{结论}\\…}；explore 环境与 \xobs \xtry \xstuck \xturn \xpath \xcheck。\from、\so 等后紧接汉字写 \from{}。

## 任务一：改写本组所有思维图
- 逐题判断最合适的形式：难题（T16、T20（3）、T21、★★★ 中关键一步不显然者，以及你判断学生难以想到入口的题）一律写 explore 探索过程，且受阻、调整须真实（常见的第一想法为什么走不通、依据哪一题设特征转向）；含参分情形的题用分类树；方向一眼可定的题用特征联想；求参数且须验证充分性的用先必要后充分；多步证明与化归用逆推（起手语多样：欲证、要判断、目标、先看……）。可组合。
- 已有图中的 \paths 判断（✓/✗ 与原因）若仍适用可保留在新形式中。
- 起手语不得全课雷同；“欲求”“欲证”开头的图不超过全课图数的一半。
- 思维图须与【解析】一致；不改【解析】、答案与题干（任务二除外）。
- 宽度：日志不得出现 “thinkmap scaled below 0.8”，渲染后字号不得明显缩小；explore 中的长链写成普通文字或内嵌较短的 \map。
- 原来没有思维图的题：难题须补探索过程；纯计算填空、①②逐项判断可不配。

## 任务二（仅限下列“真题偏少”的文件）：把原创题尽量换成考试题
适用文件：2026Fall 第一、二、四、十二课的 mms2-content.tex；2027Winter 第四、五、六、八课的 mms1-content.tex（如分配给你）。
- 对其中每道原创题（来源标签为空）：在同一板块内找功能相同（同一方法、相近难度）的上海卷、上海区一二模、上海四校与名校校考或新高考卷考试题替换；找到且 `python3 Template/tools/claim_problem.py MMSn '<来源标签>' <学期>/<LessonNN>` 输出 CLAIMED 才可使用；新题须与本班两学期其他例题的关键方法与结构不同（对照 reports/dedup/CATALOG-MMSn.tsv 与 grep）。
- 找不到合适考试题的原创题保留，并在报告中说明检索范围。寒假 MMS1 第五、六课中纯大学内容（按定义验证 ε-N、ε-δ 的模板练习）若有可替换为体现同一概念的上海卷真题（如 2024上海·T12、2023上海·T16 一类）则替换，否则保留一道代表性的即可，其余删去（每课不少于 10 道）。
- 题源：/Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/FirstRoundReview/素材/（2021–2025 上海一模二模、函数专题补充/ 校考卷、外省模考/、高考补充/）与 /Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/上海高考数学合集/；pdftotext 丢公式时用 pdftoppm -r 90 渲染页面查看；题面与答案回原卷核对。
- 写题源注释、更新 SOURCES（两班共用时只用 Edit 工具局部修改本班行）、verify 验算；题源ID 连续编号。

## 只改分配给你的 content 文件及同课本班的 checks、SOURCES 行、本班 figures（新图加本班前缀）。不碰 2027Winter 第九、十课的 mms1-*（另行改写）。

## 验收（每个文件）
1. verify 全 PASS；check_phrases 无命中；splitsteps --check、leftright --check 为 0。
2. 教师版、学生版 single 编译 ok；教师版日志无 Overfull、Missing character、undefined、Font shape undefined、错误、“thinkmap scaled below 0.8”。
3. check_orphans OK；check_page_tails 教师版 OK；学生版 pdftotext 无“分析】”“解析】”“点评】”“思路】”“方法】”“观察”“受阻”“欲证”“欲求”“解法一”。
4. 渲染含思维图的页逐页看（探索过程的标签对齐、无溢出、无孤立题号）。
5. 运行 python3 Template/tools/check_cross_duplicates.py，与你的文件相关的行为 0。

## 交付报告（简短）
按文件：各形式图的数量（探索/分类树/特征联想/必要充分/逆推）、补图的难题、替换的原创题（新来源、类别、答案）与未能替换的原因、例题数与教师版页数前后、验收结果、存疑之处。
