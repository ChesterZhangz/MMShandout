# ExerciseVII 2027年冬季课后作业

ExerciseVII 是 2027Winter 寒假课程的课后作业，两个班各一册，各出学生版与教师版：

| 班级 | 书名 | 内容 |
|---|---|---|
| MMS1 | 高中数学之证明（PROOF IN HIGH SCHOOL MATHEMATICS） | 第0章参考定义；四章共20个Exercise：计数、概率与统计（01—04）、命题与证明方法（05—09）、极限、连续与导数（10—15）、向量、解析几何与空间（16—20）；各节为两个示范与四道习题（高考题、引导式证明题、一道挑战题），习题前有“习题安排”；第19节为无穷远点、调和点列与极点极线 |
| MMS2 | 高中数学之思想方法（IDEAS AND METHODS IN HIGH SCHOOL MATHEMATICS） | 对应寒假讲义MMS2的十课，三章共20个Exercise，基础选填题与解答题按各节题序编排 |

封面与 2026Fall、2027Winter 讲义共用一套设计（`../styles/mms-cover.sty` 的版式）：作业以毫米网格、“课后作业”与册号 VII 区别于讲义，MMS1 的封面图为仿射压缩下的三角形与椭圆，MMS2 为笛卡儿叶形线。

## 目录

```text
ExerciseVII/
├── MMS1-Student.tex  MMS1-Teacher.tex  MMS2-Student.tex  MMS2-Teacher.tex   四册入口
├── build.sh                 本地构建脚本（latexmk；字体与版式取自 ../styles/）
├── .latexmkrc               把 ../styles 加入 TEXINPUTS
├── book/
│   ├── main.tex             四册共用的主文档（封面、目录、各节）
│   ├── config.tex           两册的书名、题词、版别与调色
│   ├── cover-emblem.tex     两册的封面图
│   ├── figures.tex          图宏的统一载入
│   ├── structure.tex        章名格式，并按班级载入下面两个文件
│   ├── structure-MMS1.tex   MMS1：第0章与四章20节的章节结构、定理角色与作者证明的登记
│   ├── structure-MMS2.tex   MMS2：三章20节的章节结构
│   ├── units-MMS1.tex       MMS1实际编入的单元
│   ├── units-MMS2.tex       MMS2实际编入的单元
│   ├── mms2-task-order.json MMS2各节可见题序与稳定题源ID
│   ├── theory-roles.tex     MMS1定理的角色登记（各节的登记在 Exercises/ExerciseNN/roles.tex）
│   └── *.json               配图登记与检查用的元数据
├── Chapters/Chapter00/      MMS1第0章：参考定义、公理、基础定理及其配图
├── Exercises/ExerciseNN/    MMS1第NN节（01—20）
├── Exercises-MMS2/ExerciseNN/  MMS2第NN节（01—20）
└── scripts/                 源码与PDF检查脚本

版式来自上一级目录的统一样式 `../styles/mms.sty`、`mms-book.sty`、`mms-cover.sty`（规范见 `../STYLE-GUIDE.md`），本项目不含 `.sty`。
```

`build/`与`output/`为构建生成的目录，不入库。

## 使用

需要TeX Live（XeLaTeX与latexmk）。系统装有Songti SC、Hiragino Sans GB、Avenir Next时使用这些字体，否则自动改用Fandol与TeX Gyre字体。

```bash
bash build.sh all
```

生成四册，输出到`output/pdf/`：

- `ExerciseVII-MMS1-课后作业-学生版.pdf`、`ExerciseVII-MMS1-课后作业-教师版.pdf`
- `ExerciseVII-MMS2-课后作业-学生版.pdf`、`ExerciseVII-MMS2-课后作业-教师版.pdf`

也可以只编一班或一册：

```bash
bash build.sh MMS2
```

```bash
bash build.sh MMS1-teacher
```

单个Exercise的预览（含本节答案，结果在`build/unit-…/`）：

```bash
bash build.sh unit MMS2 07 teacher
```

### Overleaf

编译器选XeLaTeX，主文档设为四个入口之一（如`MMS2-Student.tex`）。版式在上一级目录的`styles/`，须把该目录与本项目一同上传（项目里的`.latexmkrc`已把`../styles`加入搜索路径）。

### 常见修改

- 书名、题词：改`book/config.tex`。
- 增减编入的节：改`book/units-MMS1.tex`或`book/units-MMS2.tex`。
- 某一节的题目与解答：改`Exercises/ExerciseNN/content.tex`或`Exercises-MMS2/ExerciseNN/content.tex`。

### 两班合览

完成四册构建后，使用装有 `pypdf` 的 Python 运行：

```bash
python3 tools/merge_editions.py
```

生成 `output/pdf/ExerciseVII-两班合览-学生版.pdf` 与 `ExerciseVII-两班合览-教师版.pdf`。每份合览按 MMS1、MMS2 顺序排列，保留各班封面、目录、书签与内部链接。

旧名称的历史 PDF 保存在 `output/archive/`。日常发放使用上述四个按班级、版别命名的文件。

### 本地检查

```bash
python3 scripts/check_workbook.py
python3 scripts/check_mms2_contract.py
python3 scripts/check_mms2_sources.py
python3 scripts/inspect_pdf.py output/pdf/ExerciseVII-MMS?-课后作业-*.pdf
```

`scripts/inspect_pdf.py` 与 `scripts/inspect_mms2_short_pages.py` 依赖旧版式的 PDF 锚点，尚未移植（运行即提示）；`check_workbook.py` 另有8项既有的正文风格提示（引号、`\frac`）。其余检查工具需要 `pypdf` 的见脚本说明；各节数学验算脚本位于 `Exercises/ExerciseNN/checks/` 与 `Exercises-MMS2/ExerciseNN/checks/`，按脚本所列依赖运行。
