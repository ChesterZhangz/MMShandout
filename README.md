# MMSHandout

MMS 的课堂讲义（按学期成册）与课后作业册。所有文件共用 `styles/` 中的一套样式，规范见 [`STYLE-GUIDE.md`](STYLE-GUIDE.md)：讲义、作业单、作业册与限时卷同一套设计语言，只换配色。

```text
MMSHandout/
├── STYLE-GUIDE.md                排版规范（唯一标准）
├── styles/
│   ├── mms.sty                   主样式：字体、配色、版心、标题块、题目、块、列表、图、思维图
│   ├── mms-article.sty           单篇（讲义、作业单）：页眉页脚、\maketitle
│   ├── mms-book.sty              成册（学期讲义、作业册）：章与单元、目录、定理、提示与证明、限时卷
│   ├── mms-cover.sty             封面
│   └── specimen/                 样张：讲义、作业单、作业册、限时卷（bash styles/specimen/build.sh）
├── 2026Fall/ 2027Winter/ 2027Spring/    学期讲义（每学期一个文件夹）
├── ExerciseVI/ ExerciseVII/ ExerciseVIII/  作业册
├── Template/
│   ├── build.sh                  学期讲义的构建脚本（各学期的 build.sh 调用它）
│   ├── new-semester.sh           新建学期文件夹
│   ├── semester-skeleton/        新学期的骨架
│   ├── tools/                    检查脚本（措辞、括号、重复、来源、页尾）
│   ├── HANDOUT-GUIDE.md          讲义的内容与写法（版式以 STYLE-GUIDE.md 为准）
│   └── 排版、数学书写与作图规范.md   语言与数学书写细则（第 3—5 节）
├── reports/                      历次修订的简报与记录
└── _backup/                      备份与退役文件（不参与构建）
```

`ctexart`、`ctexbook` 文档只写 `\usepackage[teacher|student]{mms}`；`mms.sty` 按文档类自动载入单篇或成册部分。各项目的 `.latexmkrc` 把 `../styles` 加入 `TEXINPUTS`，构建脚本同样如此。

## 学期讲义

每课单独编译（`Lessons/LessonNN/mms1-teacher.tex` 等）；成册时 `build.sh` 先在成册模式下编译各课（去掉课次页脚），再由 `MMS1-Teacher.tex` 等入口加上封面、本册说明、目录与模块页，按模块插入各课，并统一印上本册页码。

```bash
bash 2026Fall/build.sh
```

- 不带参数或 `all`：并行编译全部课次，再生成四册；
- `lessons`：只编译课次（成册模式）；`books`：只用已编译的课次装订四册；
- `singles`：编译单课发放稿，输出到 `output/pdf/lessons/`；
- 也可只编一册（`MMS1-Teacher`）或一课（`Lessons/Lesson08/mms1-teacher`）。

四册输出到 `<学期>/output/pdf/`，例如 `2026Fall-MMS1-一轮复习讲义-教师版.pdf`。

## 作业册

各作业册有自己的 `build.sh`，入口为 `MMS1-Teacher.tex` 等（或 `Teacher.tex`、`Student.tex`），正文为 `book/main.tex`，结构见 `STYLE-GUIDE.md` 第二节。

每一单元的 `content.tex` 可以单独编译：开头在注释之后有 `\documentclass[teacher]{mmsunit}`（ExerciseVII 另写 `MMS1` 或 `MMS2`）与 `\begin{document}`，结尾是 `\end{document}`；成册时这三行被跳过（`styles/mmsunit.cls`，`mms.sty` 的 `\inputcontent`）。把 `teacher` 改为 `student` 即编学生版，不影响成册。文件夹里另有 `teacher.tex` 与 `student.tex`，分别编译这一单元的两版。单元外的定义、定理编号取自 `book/labels-*.tex`，由 `build.sh` 每次成册后写出。新增单元后运行 `python3 Template/tools/standalone.py`，补上这三行与两个入口；本地预览一单元用 `bash ExerciseVII/build.sh unit MMS1 06 student` 或 `bash ExerciseVIII/build.sh unit 05 teacher`，PDF 在 `build/unit-…/`。

## 新建学期

```bash
bash Template/new-semester.sh 2027Fall 2027年秋季 一轮复习 一轮复习讲义 "FIRST ROUND REVIEW HANDOUTS" "FALL 2027" 2027 fall
```

参数依次为文件夹、学期、系列、书名、英文书名、封面标记、年份、配色族。然后在新文件夹中：

1. 在 `book/structure.tex` 声明模块，在 `book/cover-emblem.tex` 画封面图案，在 `book/config.tex` 换题词；
2. 在 `Lessons/LessonNN/` 写各课（入口格式见 `Lessons/README.md`）；
3. 在 `book/units-MMS1.tex`、`book/units-MMS2.tex` 按模块列出课次；
4. 运行 `bash <学期>/build.sh`。

## Overleaf

每个项目（2026Fall、2027Winter、ExerciseVI、ExerciseVII、ExerciseVIII）各作一个 Overleaf 项目：`python3 Template/tools/overleaf_zips.py` 从最近一次提交写出 `output/overleaf/<项目>.zip`，只含编译所需的 TeX 文件、`styles/` 与 `latexmkrc`。整个 MMSHandout 的可编辑文本超过 Overleaf 每个项目 7 MB 的上限（报 Project too large），所以要分开。在 Overleaf 上 New Project → Upload Project 上传，Menu → Compiler 选 XeLaTeX。

打开要改的那一个文件，点 Recompile（或 Cmd+S），右边只显示这一个文件编出的 PDF，不必更改主文档：

- 讲义一课：直接打开它的内容源，例如 `2026Fall/Lessons/Lesson08/mms1-content.tex`，边改边编译；
- 作业一单元：直接打开它的 `content.tex`，例如 `ExerciseVII/Exercises/Exercise06/content.tex`。

两者默认教师版，开头 `\documentclass` 那一行的 `teacher` 改为 `student` 即学生版，不影响成册。也可以打开入口 `mms1-teacher.tex`、`student.tex` 等编译。

在 PDF 上双击，左边跳到对应的源码行。

根目录的 `latexmkrc` 让 Overleaf 像 `build.sh` 一样，找到所在项目（向上最近的含 `build.sh` 的文件夹）与 `styles/`。Overleaf 上没有 macOS 字体，宋体、黑体改用 Fandol，楷体仍用霞鹜文楷，但 Overleaf 只有常规字重，粗体由 xeCJK 加粗（没有文楷时用 TeX Live 的文楷 GB 轻便版）；Fandol 缺的字（如“臑”“瞭”）由 TeX Live 的霞鹜新致宋、新晰黑补上；印刷版仍在本机用 `build.sh` 编译。整册编译时间长，可能超过 Overleaf 免费版的编译时限。

## 环境

TeX Live（XeLaTeX、latexmk、pdfpages、tcolorbox、tasks）；字体 Songti SC、Hiragino Sans GB 与 Hiragino Sans、LXGW WenKai、TeX Gyre Pagella（含 Math）、STIX Two Math。缺失时回退到 Heiti SC、Fandol 与 TeX Gyre Heros。
