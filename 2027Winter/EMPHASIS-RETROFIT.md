# 2027Winter 正文补写说明：术语、结论句、解法名称与分类讨论

用户 2026-11-06 要求寒假讲义补上模板新规范的写法，与 2026Fall 讲义（已全部改完）一致。本说明写给修改某一课的人；每次只改该课的 `mms1-content.tex` 与 `mms2-content.tex`。

## 一、必读

1. `../Template/HANDOUT-GUIDE.md`：第二节“编号与对齐”“字体、颜色与强调”，第三节（解法名称、`\result`），第四节。
2. `../Template/specimen/specimen.tex`：版式范本。
3. 秋季已改好的范本：`../2026Fall/Lessons/Lesson05/mms1-content.tex`（`\term`、`\result`、`\method{解法一（名称）}`、`branches` 的实际用法），另可参看其他秋季课次。
4. 样式：`../styles/mms.sty`（2026-12-06 前为 `Template/styles/mms-handout.sty`）中 `\term`、`\result`、`\method`、`branches`、`labelled` 的定义。

## 二、四项修改

1. **术语 `\term{术语}`**：在学生可见的知识部分（板块开头的定义句、要点框 `conclusion`）中，把核心术语在本课首次定义或关键使用处写成 `\term{…}`，每个板块一般 1—4 个。只包术语本身（如 `\term{上确界}`、`\term{压缩函数}`、`\term{分离参数}`），不包整句；不用于解答、【方法】、【分析】、【点评】、【推导】、【说明】、【注意】。
2. **结论句 `\result{…}`**：教师版解析中，每道题（无小问时）、每一小问、每一种解法的最终结论句，整句包住，包括句号，例如 `\result{所以 $a$ 的取值范围为 $(0,2)$．}`、`\result{故选 $\mathrm B$．}`。
   - 结论句只含行内数学；最终结果写在行间公式里、或没有收尾句时，在其后补一句简短的收尾句（如“所以 $\lim a_n=2$．”），只复述已得结果，不加新内容。
   - 证明题的收尾句写成“所以……．”，不用“证毕”。
   - 选择题逐项判断后以 `\result{故选 $\mathrm X$．}` 收尾；填空题以“所以……为……．”收尾。
3. **解法名称 `\method{解法一（名称）}`**：每种解法加 2—8 字的方法名，使用规范术语（如“分离参数”“分类讨论”“数形结合”“构造函数”“韦达定理”“夹逼准则”“介值定理”“拉格朗日中值定理”“不动点法”“交错点论证”“极化恒等式”“等体积法”“坐标法”“几何法”“特殊值排除”），同一题的各解法名称不同；【方法】块中对各解法的称呼随之统一为同一名称。只有一种解法的题不写 `\method`（删去孤立的“解法一”）。
4. **分类讨论 `branches`**：解答中的分类讨论，每种情形以其条件为标签写成
   ```tex
   \begin{branches}
   \item[$a>0$ 时：]……
   \item[$a\leq0$ 时：]……
   \end{branches}
   ```
   情形没有条件名时用 `labelled` 与 `\item[（i）]`；选择题逐项判断用 `labelled` 与 `\item[A：]`。（1）（2）只用于小问（`parts`）与要点分条（`points`），不用作情形编号；把手写的“当……时，”分段改为 `branches` 时，正文措辞不变，只去掉条件已移入标签的重复部分。

不改动：题干、答案、数学推导的内容、图形、题源注释、例题的来源标签与留白、【方法】块的结论引用。正文中不得出现 `\textbf`、`\color`、字号命令、`\vspace`、`\newpage`。

## 三、验收

在 `2027Winter/` 下，修改前先把两个 content 文件备份到自己的临时目录。

1. 文本核对：写脚本把修改后的文件去掉 `\term{}`、`\result{}` 包装、解法名称与列表环境标记后，与备份逐段比较；差异只允许是上述包装、解法名称、补写的收尾句与分类讨论的标签化。报告每一处补写的收尾句。
2. `python3 Lessons/LessonNN/checks/verify_mms1.py`、`verify_mms2.py` 仍全部 PASS（答案不应改变）。
3. `python3 ../Template/tools/check_phrases.py` 两个文件无命中。
4. 编译四个入口：`bash build.sh Lessons/LessonNN/mms1-teacher single`（及 `mms1-student`、`mms2-teacher`、`mms2-student`），日志无 `Overfull`、`Missing character`、`undefined`、`Error`；输出为 `output/pdf/lessons/LessonNN/2025MMSc-L{N}-教师版.pdf` 与 `2025MMSc-L{N}.pdf`。
5. `check_orphans.py` 四个 PDF 全部 OK；`check_page_tails.py` 两个教师版 OK（若出现新的超限，查看并说明原因）；学生版 `pdftotext` 不含“分析】”“解析】”“点评】”“方法】”“解法一”或答案。
6. 渲染两个教师版的每一页，查看加粗是否只出现在术语、结论句与解法序号上，分类标签是否对齐，有无孤立标题、图题分离与异常留白。

交付报告：两个班各自的 `\term`、`\result`、带名称的解法、`branches`/`labelled` 的数量；补写的收尾句清单；四项检查结果；两个教师版修改前后的页数；仍有疑问的地方。
