# 2027Winter 讲义编写说明（各课通用）

本文件写给编写 2027Winter 某一课某一班讲义的人。课次的内容、板块与指定题目另见 `WINTER-PLAN.md` 与分派说明。

## 一、必读

1. `../Template/HANDOUT-GUIDE.md`（全部）：文件、板块结构、例题、解答写法、语言、数学排版、图形、验收。本学期完全沿用，只有下文第三节所列的差别。
2. `/Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/FirstRoundReview/排版、数学书写与作图规范.md` 第三节（语言规定）。
3. 范本：`../2026Fall/Lessons/Lesson01/`（`mms1-content.tex`、`figures.tex`、`SOURCES.md`、`checks/verify_mms1.py`）。另可参看 `../2026Fall/Lessons/Lesson08/`、`Lesson09/`、`Lesson13/`。版式、环境、注释格式、解答的分段与写法以范本为准。
4. 样式：`../styles/mms.sty`，规范见 `../STYLE-GUIDE.md`（环境 `conclusion`、`derivation`、`explanation`、`attention`、`example`、`analysis`、`solution`、`remark`，列表 `parts`、`points`、`statements`、`steps`、`labelled`、`choices`，命令 `\importance`、`\method`、`\blank`、`\choice`、`\aux`、`\centerfigure`、`\figurepair`）。

## 二、文件（只写本班的文件）

在 `Lessons/LessonNN/` 中（`NN` 为两位课号，`c` 为班级 1 或 2）：

| 文件 | 内容 |
|---|---|
| `mmsc-content.tex` | 本班唯一的内容源 |
| `mmsc-figures.tex` | 本班全部 TikZ 图，每幅一个 `\newcommand{\FigXxx}{...}`；命令名加本班前缀以免与另一班冲突，如 `\FigAWeierstrass`（MMS1 用 `A`，MMS2 用 `B`） |
| `mmsc-teacher.tex`、`mmsc-student.tex` | 两个入口 |
| `SOURCES-mmsc.md` | 本班题源表（格式同范本 `SOURCES.md` 中一个班的表），由统筹者合并为 `SOURCES.md` |
| `checks/verify_mmsc.py` | 本班每道例题答案的独立验算 |

同一课目录中另一班的文件由别人编写，不得改动。

入口格式（学生版只把 `[teacher]` 换成 `[student]`）：

```tex
% !TeX program = xelatex
\documentclass[11pt,fontset=none]{ctexart}
\usepackage[teacher]{mms}
\input{book/lesson}
\MMSSetup{palette=winter-2, class=MMS1, number=第四课, title=课题, short title=短题名}
\input{Lessons/Lesson04/mms1-figures.tex}
\begin{document}
\input{Lessons/Lesson04/mms1-content.tex}
\end{document}
```

配色 `palette=winter-n`：第一至三课 `n=1`；第四至六课（MMS1）与第四至七课（MMS2）`n=2`；第七至十课（MMS1）与第八至十课（MMS2）`n=3`。学期名与阶段名由 `book/lesson` 设定。

## 三、本学期与 HANDOUT-GUIDE 的差别

1. 讲义中不写课时、时间分配、讲授顺序等任何教学安排；每课按两小时的容量编写。
2. 例题数：MMS1 第四至十课每课 10—12 道（必讲题 6—7 道），因本组课以证明为主；MMS2 每课 13—16 道。每个板块至少一道必讲题。教师版 8—14 页为宜。
3. MMS1 第四至十课：
   - 每课的高观点内容都要落回高中题目：板块的要点与例题围绕高中可证明、可使用的结论，并以上海高考、模考或外省高考中的对应题目为落点。
   - 定义（如 $\varepsilon$-$N$、$\varepsilon$-$\delta$、确界、压缩、切比雪夫多项式）在要点框中写准确，并给出成立条件；要用但不证明的定理（如确界原理）在要点框中写明“本课承认”。
   - 不得使用作业 ExerciseVII 的任何题目（含各节例 1、例 2 与册末提示中的题）。分派说明列出与本课相关的作业题，须避开；拿不准时查 `/Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/ExerciseVII/Exercises/ExerciseNN/content.tex`。
4. MMS2 第四至十课按思想方法或题型组织，每课的题目须来自至少四个不同的知识模块，并与秋季按模块复习的讲义在组织方式与题目上都不同。
5. 题源：
   - 优先新题：2026 年上海高考与春考、2025 年上海高考、2025 与 2026 年全国卷与北京、天津卷，2025 届上海区一模与二模；其次 2021—2024 届。本地素材：`/Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/FirstRoundReview/素材/`；上海高考 2017—2024：`/Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/上海高考数学合集/`。下载的新卷在统筹者的临时目录中，分派说明给出路径。
   - 回忆版或非官方排版的试卷（2026 年上海高考与春考、网上取得的 2025 年上海卷）：题面须自行核对、必要时规范化表述，类别记为“规范化整理”或“改编”，在题源注释与 `SOURCES-mmsc.md` 中注明“回忆版”及网址。
   - 可以自编题，但须质量很高：条件完整、结论有价值、有明确的教学功能，答案经脚本独立验算；类别记为“原创”。
   - 同一考试题在同一班的本学期各课中只用一次；也不得与该班 2026Fall 讲义已用的题重复（查 `../2026Fall/Lessons/*/SOURCES.md` 与 `../2026Fall/Lessons/*/mmsc-content.tex` 中 `\begin{example}[...]` 的来源标签）。
   - 题面中的公式须回原卷渲染页面核对（`pdftotext` 常丢失不等号等符号）：`pdftoppm -r 110 -png -f 页 -l 页 原卷.pdf 输出前缀`，再读取图片。
6. 题源注释、来源标签、`SOURCES-mmsc.md` 的格式与范本一致；来源标签写法同秋季，如 `2024上海高考·T15`、`2025闵行二模·T10`；2026 年上海高考与春考取自回忆版，标签写作 `2026上海高考（回忆版）·T9`、`2026上海春考（回忆版）·T16`；网上取得的试卷注明 `2027Winter/references/` 中的固定路径；题源ID 为 `L{课号两位}-MMS{班}-E{序号两位}`。原创题不写来源标签（`example` 的第一个可选参数留空），类别只记在题源注释与 `SOURCES-mmsc.md` 中。
7. 教师版讲解结论时分行书写（用户 2026-11-06 要求）：`derivation`（【推导】）、`explanation`（【说明】）、`attention`（【注意】）中，一段只写一个要点，段与段之间在源码中空一行；适用特征、数学依据、执行步骤、边界核验、举例各自成段；三条以上并列的内容用 `points` 列出。不写一整段连续的长文字。
8. 每道例题在题干之后、【分析】与【解析】之前，用教师版块 `approach`（显示为【方法】，定义在 `../styles/mms.sty`，学生版不显示）直接写明本题所用的结论与方法，一两行即可，例如：

   ```tex
   \begin{approach}
   结论~\ref{c4:negation}（多重量词命题的否定）；反证法．
   \end{approach}
   ```

   方法名使用 HANDOUT-GUIDE 第五节的规范术语（分离参数、数形结合、先必要后充分、构造函数、夹逼准则、介值定理、拉格朗日中值定理、不动点法等）；一题多解时依次写出各解法的方法，如“解法一：……；解法二：……”。

## 四、验收（全部完成后才算交付）

在 `2027Winter/` 目录下：

1. 数学：`python3 Lessons/LessonNN/checks/verify_mmsc.py` 全部 PASS；每道题的答案由题目条件独立算出（枚举、稠密采样、精确符号计算），含端点、取等与存在性。
2. 语言：`python3 ../Template/tools/check_phrases.py Lessons/LessonNN/mmsc-content.tex` 无命中；逐条判断限定用词。
3. 编译：`bash build.sh Lessons/LessonNN/mmsc-teacher single` 与 `... mmsc-student single`；日志 `build/single/Lessons/LessonNN/mmsc-teacher/mmsc-teacher.log` 中不得有 `Overfull`、`Missing character`、`undefined`、`Error`。输出在 `output/pdf/lessons/LessonNN/`，文件名为 `2025MMSc-L{课号}-教师版.pdf`（教师版）与 `2025MMSc-L{课号}.pdf`（学生版），课号不带前导零，如 `2025MMS1-L6-教师版.pdf`（2026-11-06 起由 `../Template/build.sh` 统一命名；同目录中旧名 `mmsc-teacher.pdf`、`mmsc-student.pdf` 为过时文件，不得用于验收）。
4. 版面：`python3 ../Template/tools/check_orphans.py output/pdf/lessons/LessonNN/2025MMSc-L*.pdf` 全部 OK；`python3 ../Template/tools/check_page_tails.py` 检查页尾留白；学生版的 `pdftotext` 结果中不得出现“分析】”“解析】”“点评】”“解法一”或答案。
5. 逐页检查：`pdftoppm -r 70 -png` 渲染两个版本的每一页并逐页查看，处理孤立标题、孤立题号、图题分离、异常页尾留白、跨页阅读中断、图形与文字重叠。

交付时报告：例题清单（例号、来源标签、类别、答案）、四项验收结果、两个版本的页数、仍有疑问的地方。
