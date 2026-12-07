# MMS 排版规范

本规范适用于 MMSHandout 中的全部文档：各学期的课堂讲义与讲义合订本、课后作业单、作业册（ExerciseVI、VII、VIII）及以后新建的一切文档，没有例外。样式只有一套，在根目录 `styles/`；版式范本在 `styles/specimen/`（`bash styles/specimen/build.sh` 编译）。语言、术语与数学书写的细则见 `Template/排版、数学书写与作图规范.md` 第 3～5 节，与本规范冲突时以本规范为准。

## 一、样式文件

| 文件 | 内容 |
|---|---|
| `styles/mms.sty` | 主样式：字体、颜色与配色、设置、页面、标题块、内联语义、列表、标签栏与教学块、题目与留白、知识框、图与表、思维图 |
| `styles/mms-article.sty` | 单篇文档（`ctexart`）：一课讲义或一份作业单的页眉页脚、`\maketitle`、`preface` |
| `styles/mms-book.sty` | 成册（`ctexbook`）：封面、目录、章、单元、讲义插入、定理类环境、提示与证明的书末汇编、限时卷、答案速查 |
| `styles/mms-cover.sty` | 全部合订本与作业册共用的封面 |

文档只写 `\usepackage[teacher]{mms}` 或 `\usepackage[student]{mms}`；`ctexart` 自动得到单篇版式，`ctexbook` 自动得到成册版式。项目中不得再有自己的 `.sty`、不得重定义样式命令、不得在正文中写 `\color`、`\textbf`、字号或手工间距（`\vspace`、`\newpage`）。项目特有的东西只有：题目内容、TikZ 图的定义（`figures.tex` 中的 `\newcommand{\FigXxx}{…}`）、封面图案、书的结构与配色名。

编译时 `styles/` 须在 `TEXINPUTS` 中：各构建脚本已设定；在编辑器中编译时，项目根目录的 `.latexmkrc` 设定它。

## 二、项目结构

### 学期（2026Fall、2027Winter、2027Spring …）

```text
<学期>/
├── build.sh                      bash ../Template/build.sh "<学期>" …
├── .latexmkrc
├── MMS1-Teacher.tex …            四册合订本入口
├── book/
│   ├── lesson.tex                本学期各课共用的设置：\MMSSetup{term=…, series=…}
│   ├── config.tex                合订本：配色、封面文字、题词、封面图案
│   ├── structure.tex             模块：\declarechapter{n}{标题}{ENGLISH}{简介}；末尾读入 module-pages
│   ├── module-pages.tex          各模块首页的图、图注与短文（chapterpage）
│   ├── module-figures.tex        这些图的 TikZ 代码（\ModuleFig…）
│   ├── units-MMS1.tex            \beginchapter{n} 与 \lesson{…} 的序列
│   └── frontmatter.tex           \frontchapter{本册说明} 与 aside
└── Lessons/LessonNN/
    ├── mms1-teacher.tex …        四个入口
    ├── mms1-content.tex …        两个班各自唯一的内容源
    ├── figures.tex               TikZ 图
    ├── Homework/                 课后作业单（单个文件出两版）
    ├── SOURCES.md, checks/
```

讲义入口：

```tex
% !TeX program = xelatex
\documentclass[11pt,fontset=none]{ctexart}
\usepackage[teacher]{mms}
\input{book/lesson}
\MMSSetup{palette=fall-1, class=MMS1, number=第一课, title=集合结构与量词推理, short title=集合与量词}
\input{Lessons/Lesson01/figures.tex}
\begin{document}
\inputcontent{Lessons/Lesson01/mms1-content.tex}
\end{document}
```

内容源在开头的注释之后写 `\documentclass[mms1-teacher]{mmslesson}` 与 `\begin{document}`，末行写 `\end{document}`，于是单独打开即可编译这一课（Overleaf 上点 Recompile），与入口 `mms1-teacher.tex` 编出的相同：`mmslesson.cls` 读入所指入口的导言区；入口用 `\inputcontent` 读内容源，跳过这三行。改为 `mms1-student` 即学生版。这三行由 `Template/tools/standalone.py` 写入。其后内容源以 `\maketitle` 开始，再是可选的 `preface` 与各板块。作业单入口与讲义相同，`\usepackage{mms}` 不写版别，构建脚本以 `\def\MMSTeacher{}` 编译教师版（答案版）；`series=课后作业`，`number=作业 11`。

合订本入口：

```tex
% !TeX program = xelatex
\documentclass[11pt,oneside,fontset=none]{ctexbook}
\usepackage[teacher]{mms}
\MMSSetup{class=MMS1}
\input{book/config}
\begin{document}
\makecover
\input{book/frontmatter}
\maketableofcontents
\input{book/units-MMS1}
\end{document}
```

`book/units-MMS1.tex` 中每个模块写 `\beginchapter{n}`，其下每课写 `\lesson{第一课}{标题}{Lessons/Lesson01/mms1-teacher}{Lessons/Lesson01/mms1-student}`（只有教师版的课，学生版入口留空）。各课先以成册模式（`\def\MMSBound{}`，无页脚）编译，合订本插入其 PDF 并统一印页码。

模块首页在标题与说明之下排一幅图和几段短文，写在 `book/module-pages.tex`：`\begin{chapterpage}{n}{\ModuleFig…}{图注} 段落 \end{chapterpage}`。图画与本模块有关的一个对象，居中于高 64 mm 的图带，宽不超过版心，坐标由注释中的数据算出；图注一两行；短文三四段，写这部分数学的来历、与其他学科的联系、本模块各课为什么这样编排，史实（年代、人名、引文）须可查；用平常说话的口气，按先后讲人和事，句子不要截得太短，段末不加口号式的总结，不用比喻与拟人，措辞规则与正文相同（`check_phrases.py`）。整页须一页排完，超出时编译给出警告。两班不同的模块用 `\ifclass` 分写。

### 作业册（ExerciseVI、VII、VIII …）

```text
<作业册>/
├── build.sh, .latexmkrc
├── MMS1-Teacher.tex …（或 Teacher.tex、Student.tex）
├── book/
│   ├── config.tex                配色、设置、封面
│   ├── structure.tex             \declarechapter、\declareunit、\theoryrole、\declareexam
│   ├── main.tex                  \makecover \maketableofcontents \frontchapter … \includeunit …
│   └── proofs.tex …              K 类定理的证明（\registerproofs）
└── Exercises/ExerciseNN/content.tex    单独编译的三行之间，以 \unit{NN} 开始
```

作业册入口与合订本相同，正文为 `\input{book/main}`。`book/main.tex` 用 `\includeunit{NN}{Exercises/ExerciseNN/content}` 逐个收入单元，所属章在首次出现时自动开章页。

每个单元文件在开头的注释之后写 `\documentclass[teacher]{mmsunit}`（两班的书加 `MMS1` 或 `MMS2`）与 `\begin{document}`，末行写 `\end{document}`，于是单独打开即可编译这一单元（Overleaf 上点 Recompile），连同其章与本册的编号；成册时 `\includeunit`、`\inputcontent` 跳过这三行。这三行由 `Template/tools/standalone.py` 写入，不要手改，只有 `teacher`/`student` 可换。

## 三、设计语言

**一个网格。** 版心 170 mm × 255 mm，行距 1.32。题号靠左，站在恰好容纳它的栏中；题干、小问、行间公式、图与其下各块的每一行都从栏右的同一条竖线起排。栏有两种：例题与标题、知识框后的块用宽栏（宽度等于“【例 00】”，【分析】【解析】等标签悬挂在栏内）；习题用题号栏（两位数字加半个字，标签放不下，就写在块首行的开头，仍从竖线起排）。标签与题干首行同一基线；标签或来源开头的“【”“（”取半宽，笔画正对竖线。块中再出现的列表（小问、分类、步骤）在这条竖线内悬挂对齐。目录中单元与课次的标签栏按最宽的标签加一个字宽排。

**四种字体，各司其职。**

| 角色 | 字体 | 用于 |
|---|---|---|
| 正文 | 宋体（Songti SC）＋ TeX Gyre Pagella；数学 Pagella Math | 题干、解答、要点 |
| 无衬线 | 冬青黑体 W3／W6：中文 Hiragino Sans GB，西文 Hiragino Sans（同一设计，含 Ö、é 等字母） | 标题、标签、题号、页眉页脚、图题编号、数字标记 |
| 评注 | 霞鹜文楷 | 教师的声音：【点评】【思路】【注意】【提示】 |
| 题名 | 宋体粗体 | 封面书名 |

**八种颜色。** 四种固定：墨色 `mmsInk`（正文）、灰色 `mmsMuted`（次要文字、坐标轴、参考线）、细线 `mmsRule`、警示 `mmsCaution`（只用于【注意】与“受阻”）。四种随配色变化：主色 `mmsMain`（标题、标签、答案）、浅色 `mmsSoft`（唯一的底色：知识框）、强调色 `mmsAccent`（星号、【点评】【提示】、线端）、纸色 `mmsPaper`（封面）。配色在 `mms.sty` 第 3 节声明（`\MMSDeclarePalette`），用 `\MMSSetup{palette=…}` 选用：讲义每个模块一种（`fall-1`…、`winter-1`…、`spring-1`…），合订本与作业册每册一种（`fall`、`winter`、`exercise-vii` …）。颜色只有这八个名字，图中也只用它们。

**一种标题。** 实心色块中写编号（第一课、作业 11、Exercise 03、第 01 套），其右为标题，下一行为灰色的说明（班级 · 版别 · 学期），再下为主色细线以强调色收尾。讲义、作业单与作业册的每个单元都用它。

## 四、命令

### 设置

`\MMSSetup{…}` 的键：`palette`、`class`、`term`、`series`、`number`、`title`、`short title`（页眉与 PDF 标题用，不含数学）、`examples=taught|worked`、`hints=inline|end|none`、`exam=true`；成册另有 `chapter name=章|模块`、`unit tab=Exercise~#1`、`unit break=page|none`；封面键见 `mms-cover.sty` 开头，题词写 `\coverepigraph{译文}{原文}{作者}{出处}`，从页脚线向上排，行数不限。

### 讲义与作业单的结构

```tex
\maketitle
\begin{preface}[图宽]{TikZ 图}{图注} 两三段文字 \end{preface}
\section{板块名称}      一、二、…；其下 \subsection 为 1．2．…
\sectionnote{…}         标题下的一行灰字（如每题分值）
\begin{conclusion}[标题] … \end{conclusion}     结论 n（知识框，两版可见）
```

### 题目

```tex
\importance{3}                         % 讲义例题：教师版 ★★★（必讲／重点／选讲）
\begin{example}[来源][学生版留白][题图] 题干 \end{example}

\difficulty{2}                         % 习题：两版 ★★☆
\begin{exercise}[来源][留白][题图] 题干 \end{exercise}
```

- 来源只写已核实的考试来源，如 `2024虹口一模·T11`、`2023春考·T19（1）`。自编、原创的题目不写来源（留空），不写“自编”“原创”；题源只记在题源注释与 `SOURCES.md` 中。
- 小问一律 `parts`，编号（1）（2），不用字母；正文引用小问写“第（2）问”，紧跟“由”“与”“同”等字或在点评中逐问分述时可简写“（2）”。
- 填空题的空：`\blank[宽度]{答案}`；选择题：题干末尾写 `\choice{$\mathrm A$}`（右端括号，前有引导点），其后接 `choices`。两者的答案都只在教师版显示，作业册自动收入“答案速查”。
- 学生版留白：例题用第二个可选参数（高度）；习题在每问之后写 `\answerspace{n}`（约 n 行的 4/5，至少 4 行）。同一页上的留白按高度比例分配页尾余量，页面不留空尾。`\needlines{n}` 使其后 n 行（按 3/4 计）不跨页。
- 题图放在第三个可选参数，题干在左、图在右；会泄露答案的图或辅助线写在 `\aux{…}` 中。图比题干高、题后又不留白时（教师版，学生版的示范题），其后各块的文字接着排在图的左侧，行尾与题干行尾对齐，到图底再回到全宽；下一题、标题、居中的图、表、知识框都从图底以下开始。
- 解答题的分值：题干开头 `\partmarks{6,8}`；解答中每步分值 `\score{2}`，排在行末。
- 限时卷（`exam=true`）：学生版每道带留白的题独占一页，其前的标题随它换页。
- 保留原卷题号的试卷（如删去第 12 题），在下一题前写 `\setexercisenumber{13}`，不直接改计数器。

### 题目之下的块

所有块都是标签栏中的标签加悬挂对齐的正文，块与块并列，不嵌套：

| 环境 | 标签 | 字体与颜色 | 谁能看到 |
|---|---|---|---|
| `analysis` | 【分析】 | 正文，主色标签 | 教师版 |
| `approach` | 【方法】 | 正文，主色标签 | 教师版 |
| `thinkmap` | 【思路】 | 评注，强调色标签 | 教师版 |
| `solution` | 【解析】 | 正文，主色标签 | 教师版 |
| `proof` | 【证明】 | 正文，主色标签 | 教师版 |
| `remark` | 【点评】 | 评注，强调色标签 | 教师版 |
| `derivation` | 【推导】 | 正文，主色标签 | 教师版 |
| `explanation` | 【说明】 | 正文，主色标签 | 教师版 |
| `attention` | 【注意】 | 评注，警示色标签 | 教师版 |
| `hint` | 【提示】 | 评注，强调色标签 | 两版（学生版按 `hints` 设定） |
| `aside{标签}` | 【标签】 | 正文，主色标签 | 两版 |

- 顺序：题目 → 【提示】 → 【方法】 → 【思路】 → 【分析】 → 【解析】或【证明】 → 【点评】。
- 作业册（`examples=worked`）中的例题是讲过的例题，其块两版都显示；讲义（`examples=taught`）中的例题之块只在教师版。
- 【提示】：`hints=inline` 时学生版在原处显示；`hints=end` 时学生版收到书末“问题提示”，按单元分组；`hints=none` 时学生版不出现。教师版总在原处显示。
- 学生版除可见的块外不得出现任何答案、方法名或解答。

### 内联语义

`\term{术语}`、`\result{所以……．}`（一题、一问或一种解法的结论句）、`\method{解法一（名称）}`、`\aux{…}`、`\teacheronly{…}`、`\studentonly{…}`、`\score{n}`。加粗与着色只通过这些命令实现。

### 列表

| 环境 | 编号 | 用途 |
|---|---|---|
| `parts` | （1）（2） | 小问，及解答中逐问对应 |
| `points` | （1）（2） | 知识框、推导、说明中的分条 |
| `statements` | ①② | 待判断的命题，及逐条判断 |
| `steps` | 第一步 | 较长的推导 |
| `branches` | `\item[$a>0$ 时：]` | 分类讨论 |
| `labelled` | `\item[A：]`、`\item[（i）]` | 短标签，宽度统一 |
| `choices` | A．B．C．D． | 选项，每行至多四个（`\begin{choices}(2)` 至多两个）；最长的选项放不下时自动减为两个、一个，各列等宽，折行与选项文字对齐 |
| `drills` | 1 2 3 | 成组的短计算练习，`\begin{drills}(3)` 为三列；编号用习题的题号栏 |

凡编号的条目都用列表，不在段首手写编号。

### 图

`\centerfigure[label]{图}{图题}`、`\figurepair{图}{图题}{图}{图题}`、`figurerow{n}` 与 `\rowfigure[label]{图}{图题}`、`\sidefigure[宽]{图}{文字}`。图题“图 n”自动编号，写数学用途；图题留空（`\centerfigure{图}{}`）时不编号、不印图题，只用于解答中的辅助图。TikZ 只用 `mms/` 样式：`axis guide curve curve2 line aux hidden face vector segment segment2 point closed point open point closed point2 open point2 mark tick set set2 universe box box2`；颜色只用八个颜色名。

### 表

```tex
\begin{datatable}{cccc}            % 数据表、频数表、分布列、列联表
 & 未患病 & 患病 & 合计\\
\midrule
服用 & $40$ & $10$ & $50$\\
\midrule
合计 & $68$ & $32$ & $100$\\
\end{datatable}

\begin{stemleaf}{r|c|l}            % 茎叶图
甲 & 茎 & 乙\\
\hline
$7$ & $2$ & $1\enspace5$\\
\end{stemleaf}
```

表只有这两种。数据表上下各一条粗线，表头行下与“合计”行上各一条细线（`\midrule`），不画竖线，各列居中，每行以 `\\` 结束；可选参数为列距（如 `[4pt]`）。茎叶图只有茎两侧的竖线与表头下的一条线，叶之间用 `\enspace`。两者在正文中居中且不跨页，放在题目第三个可选参数（题图位置）中时只排表本身。

### 思维图

`\map{\goal{…}\from\need{…\\…}}`、`\paths{\ok{…}\\\no{…}{原因}}`、`\so`、`\cue{特征}{方法}`、`\casesplit{依据}{\when{条件}{结论}\\…}`；难题的探索过程用 `explore` 与 `\xobs \xtry \xstuck \xturn \xpath \xcheck`。写法见第六节。

### 作业册

```tex
% book/structure.tex
\MMSSetup{chapter name=章, unit tab=Exercise~#1}
\declarechapter{1}{集合与逻辑}{SETS AND LOGIC}{本章……}
\declareunit[可选的标签]{03}{1}{随机变量：期望与方差}
\theoryrole{thm:ev03:x}{K}{03}{0}      % K：证明在书末；T：证明在该单元第 n 题
\declareexam{01}[20/填空,10/选择,50/解答]{80}{122}{3月6日}

% Exercises/Exercise03/content.tex
\documentclass[teacher]{mmsunit}  % 单独编译本单元（成册时跳过）
\begin{document}
\unit{03}
\begin{definition}[标题]\label{…} … \end{definition}     % 定义 3.1
\begin{theorem}[标题]\label{…} … \end{theorem}            % 定理 3.1（axiom、corollary 同）
\section{…}
\begin{example} … \end{example}  \begin{solution} … \end{solution}
\begin{exercise} … \end{exercise}  \begin{hint} … \end{hint}  \begin{solution} … \end{solution}
\answertable                       % 教师版：本单元的答案速查
\end{document}
```

K 类定理的证明写在 `theoremproof{label}` 中，以 `\registerproofs{book/proofs}` 收入书末“定理证明”。习题以 `\label{task:key}` 标记，引用写“第~\ref{task:key}~题”。前言与说明用 `\frontchapter{标题}` 与 `aside`。

## 五、题目与解答

- 讲义每个板块先写要点，紧接着是本板块的例题；只有同时调用两个以上板块的题目才放入最后的“综合运用”。学生可见的只有标题、少量定义、知识框、必要的图、题干与留白。
- 知识框只写知识（定义、公式、定理及条件、方法步骤）；推导写入【推导】，适用特征与依据写入【说明】，易错点写入【注意】。
- 讲义例题前写 `\importance{n}`；习题前写 `\difficulty{n}`（1 基础、2 标准、3 挑战）。
- 一题多解用 `\method{解法一（名称）}`，名称为 2～8 字的规范方法名；每种解法以 `\result{…}` 结束。只有一种解法时不写 `\method`。
- 解答写给教师看：一句一行，一步一段；使用定理、公式时写出名称；求范围、最值时写明自变量范围并检验取等；分类须完整；存在性问题须验证充分性。立体几何每一步写出定理名称并列出其条件。
- 点评只写方法的本质、适用条件、推广或易错点，每句都有数学内容。
- 图能帮助讲解时，在解答的相应步骤处画图。

## 六、思维图

多步证明、求参数、存在性、定点定值、范围最值等需要逐层化归的题，在【解析】之前写【思路】。逆推型以 `\goal` 起，每个需要选择方法的节点先用 `\paths` 列出常规路径并以 `\ok`、`\no{…}{原因}` 判断，只沿选定路径继续 `\from`；`\need` 只用于须同时具备的条件。题设特征明显时用 `\cue`；含参分情形用 `\casesplit`；难题用 `explore` 写出真实的思考过程。一个 `\map` 是一幅不可拆分的图，宽于版心时自动缩小，日志出现 `thinkmap scaled below 0.8` 须改写。`\from`、`\so` 后紧接汉字时写 `\from{}`。

## 七、语言与数学书写

- 正式教辅语体；不用口语、套话与“显然”“易知”等词（细则见 `Template/排版、数学书写与作图规范.md` 第 3 节，`python3 Template/tools/check_phrases.py` 检查）。
- 全角标点，句号用“．”；数学式内用半角。
- 数学括号一律 `\left…\right`（`python3 Template/tools/leftright.py --check` 检查）。集合中的竖线一般写 `\mid`；花括号因分式等变高时写 `\mathrel{}\middle|\mathrel{}`，竖线与括号同高。
- 行间公式写在 `$$…$$` 中；公式结束句子或分句时，末尾写半角 ` .`、` ,`，其后紧接正文时不加标点。
- 源码中不同语义段之间空一行；行间公式与引出它的句子在同一段。

## 八、验收

1. 数学：`checks/` 中的脚本独立验算每道题的答案。
2. 语言与书写：`python3 Template/tools/check_phrases.py` 无命中；`python3 Template/tools/leftright.py --check` 的 converted 与 unmatched 均为 0。
3. 编译两版，日志中不得出现 `Overfull`、`Missing character`、`undefined`、`Token not allowed`、`Error`（小于 0.5 pt 的溢出看不出，样式不报告）。
4. 学生版 `pdftotext` 结果中不得出现“解析】”“分析】”“点评】”“证明】”“解法一”（作业册中讲过的例题除外）。
5. 渲染逐页检查：孤立标题、孤立题号、图题分离、页尾空白、跨页阅读中断、标签栏对齐。
