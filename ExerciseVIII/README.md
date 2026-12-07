# ExerciseVIII 2027年春季课后作业：上海卷限时训练

ExerciseVIII 是 2027Spring 春季课程的课后作业，MMS1、MMS2 两班共用一册，出学生版与教师版。全册二十套，每套按上海高考数学卷的题位编排（填空第 1—11 题、选择第 13—15 题、解答第 17—20 题，满分 122 分），分三个阶段限时完成：第 1—7 套 80 分钟，第 8—14 套 75 分钟，第 15—20 套 70 分钟。

设计见 `编写计划.md`（2026-11-11 用户确认）。进度：全册二十套已完成（2026-11-12）。第 1—14 套于 2026-11-11 按上海卷的真题格式复查、改写解答题；2026-11-12 按用户要求复查全书覆盖，改掉第 1—14 套中 8 道同型重复题，第三阶段第 15—20 套按 `planning/stage3-plan.md` 逐题分配的题型编写，补齐前十四套未考的知识点与题型。改用统一样式后，学生版 124 页，教师版 166 页（教师版的解答直接排在各题之后）。

编写各套时依次读 `planning/item-style.md`（选择题、填空题的写法；第三节为第 17—20 题按上海卷的格式）、`planning/items-index.md`（已完成各套的题目索引，`python3 scripts/gen_items_index.py` 生成）、`planning/agent-brief.md`（单套编写说明）、`planning/methods-index.md`（教师版“方法”行的出处）；第一套 `Exercises/Set01/` 是样板。题源台账 `SOURCE_REGISTER.md` 由 `python3 scripts/gen_register.py` 汇总生成。

### 检查

```bash
python3 scripts/check_sets.py        # 结构、分值、题源标签、与以前用过的题的重复（长格式标签只作提示，核对题面后记入 scripts/verified-distinct.json）
python3 scripts/check_stems.py       # 题干全文与秋季、寒假讲义和作业、一轮复习册比对
python3 Exercises/SetNN/checks/verify.py
```

以前的讲义与作业若有文件被 iCloud 移出本机（“优化 Mac 存储空间”），两个检查脚本会跳过这些占位文件并打印 WARN 与文件数；此时查重不完整，文件下载回本机后应重跑。磁盘将满时，下载回来的文件几分钟内又会被移出；可先用 `python3 scripts/icloud_cache.py 路径清单 缓存文件夹` 在文件下载到本机的瞬间把它们复制进缓存（文件名为原绝对路径的 sha1），再设环境变量 `EVIII_ICLOUD_CACHE=<缓存文件夹>` 运行两个脚本，脚本遇到占位文件时改读缓存副本。2026-11-11 用这一方法读全了 711 个早期源文件，第一至十四套查重完整。

## 使用

排版采用仓库统一样式（`../styles/`，规范见 `../STYLE-GUIDE.md`），项目内没有自己的 `.sty`。需要 TeX Live（XeLaTeX 与 latexmk）。

```bash
bash build.sh all          # 学生版与教师版，PDF 复制到 output/pdf/
bash build.sh student      # build/student/
bash build.sh teacher      # build/teacher/
bash build.sh unit 08 teacher   # 单套预览（build/unit-08-teacher/）
```

输出 `output/pdf/ExerciseVIII-课后作业-学生版.pdf` 与 `ExerciseVIII-课后作业-教师版.pdf`。在编辑器中编译 `Student.tex`、`Teacher.tex` 时，项目根目录的 `.latexmkrc` 把 `../styles` 加入 `TEXINPUTS`。

### 结构

```text
Student.tex, Teacher.tex     入口（\usepackage[student|teacher]{mms}，\input{book/config}，\input{book/main}）
book/config.tex              配色 exercise-viii、封面文字、题词与封面图案（最速降线）
book/structure.tex           三个阶段（\declarechapter）、二十套（\declareunit）、各套的限时与交回日期（\declareexam）
book/main.tex                封面、目录、前言、\includeunit
book/frontmatter.tex         本册说明与记录表
Exercises/SetNN/content.tex  以 \unit{NN} 开始；\section 为填空题、选择题、解答题
```

各套的写法：每题 `\begin{exercise}[来源]`（原创题不写来源；题图为第三个可选参数；解答题以 `\partmarks{6,8}` 开头，小问用 `parts`，每问之后写 `\answerspace{n}`），其后依次为 `approach`（方法，教师版）与 `solution`（解析，教师版，步骤分用 `\score{n}`）；末尾 `\answertable` 收入答案速查。学生版 `exam=true`：每道解答题独占一页，留白按分值分配。第 12、16 题不设，故选择题与解答题的第一题之前写 `\setexercisenumber{13}`、`\setexercisenumber{17}`。

### 常见修改

- 书名、题词、封面图案：`book/config.tex`。
- 阶段的限时与时间节点、各套的交回日期：`book/structure.tex`（各套对应课次与专题题位记在其中的注释里）。
- 本册说明与记录表：`book/frontmatter.tex`。
- 编入的套：`book/main.tex`；各套源码在 `Exercises/SetNN/content.tex`。
