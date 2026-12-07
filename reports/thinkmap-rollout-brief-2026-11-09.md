# 思维图推广与教师版解答精简（2026-11-09，用户已批准）

工作目录：/Users/chesterzhang/Desktop/Viquard/MMS课程/MMSHandout。文件系统较慢，命令加长 timeout；不要一次 cat 多个大文件。

## 必读
1. Template/HANDOUT-GUIDE.md 全文，特别是第三节新增的“思维图【思路】”与第四、五节（语言禁用词）。
2. 范例：2026Fall/Lessons/Lesson10/mms2-content.tex 中已写好的 4 幅思维图（搜索 `\begin{thinkmap}`）；成品见 2026Fall/output/pdf/lessons/Lesson10/2025MMS2-L10-教师版.pdf 第 10–11 页。
3. 宏（已在 Template/styles/mms-handout.sty 中定义，不得修改样式文件）：环境 thinkmap；命令 \map{…}、\goal{…}、\from（⇐）、\so（⇒）、\need{甲\\乙}。

## 只改分配给你的 mmsN-content.tex
不改样式、figures、入口、SOURCES、checks、其他课或另一组的文件。原文件已备份在 <学期>/Archive/pre-thinkmap-20261109/。

## 任务一：思维图
- 对需要逐层化归的例题（多步证明、求参数、存在性、恒成立/有解、定点定值、范围最值、T20/T21 型）在 \end{example} 之后、\begin{solution} 之前加 thinkmap（寒假讲义：放在 approach【方法】块之后）。目标约为本课例题的一半到七成；纯计算填空、①②命题判断、读图、计数枚举、正向构造题不加。
- 结构仿照用户手稿：左边 \goal{欲证/欲求 X}，\from 指向所需条件，并列条件用 \need，逐层推到题设或前一问结论。节点只写数学条件（可带“（第（1）问）”“（性质定理）”这种极短注），层数≤4，宽度不超过版心：日志中不得出现 “thinkmap scaled below 0.8”，尽量不缩放。
- 思维图必须与【解析】的实际推理一致，数学正确。
- 若【分析】只是在文字上复述这条倒推链，删去【分析】；若有思维图表达不了的内容则保留并压短。

## 任务二：精简教师版解答（适当，不要过度）
- 删去只复述解法步骤的【点评】句子；【点评】只留方法比较、适用条件、易错点、推广。整段都是复述则删去整个 remark。
- 压缩显然步骤与重复表述：同一长结论句在两种解法末尾重复时，第二种可简写；基础事实（等腰三角形三线合一、导数运算法则、勾股定理计算）不必每步写全名；立体几何中判定定理、性质定理的使用仍写出定理名及条件（项目规范），但可合并短句。
- 删去凑数的第二解法（与另一解法实质相同者），保留真正不同的方法。
- 不改：题干、答案、来源标签与题源注释、留白、题图、\result 中的结论数值、\label 与结论框。不得引入 \textbf、\vspace、\newpage。
- 语言遵守 HANDOUT-GUIDE 第五节；不用“我们”“显然”“易知”等。

## 验收（每个文件都要做，在学期目录下运行）
1. python3 Lessons/LessonNN/checks/verify_mmsN.py（Winter 可能是 verify_mmsN.py，同名）仍全部 PASS。
2. python3 ../Template/tools/check_phrases.py Lessons/LessonNN/mmsN-content.tex 无命中；python3 ../Template/tools/splitsteps.py --check 同文件为 0（若非 0 就运行去掉 --check 自动处理后复查）。
3. bash build.sh Lessons/LessonNN/mmsN-teacher single 与 mmsN-student single 均 ok；日志 build/single/Lessons/LessonNN/mmsN-teacher/mmsN-teacher.log 中无 Overfull、Missing character、undefined、"thinkmap scaled below 0.8"、错误。
4. python3 ../Template/tools/check_orphans.py output/pdf/lessons/LessonNN/2025MMSN-L*.pdf 全 OK；学生版 pdftotext 中不得出现 “欲证”“欲求”“思路】”“解析】”。
5. 用 pdftoppm -r 80 渲染教师版含思维图的页（输出到你自己的 /private/tmp/... 临时目录，不要写进项目），逐页查看思维图是否清晰、对齐、未溢出、无孤立题号与图题分离。

## 交付报告（简短）
每个文件：思维图数/例题数、删除的【点评】/【分析】/凑数解法数、教师版页数前后、验收结果；有疑问或发现数学问题的地方单列。
