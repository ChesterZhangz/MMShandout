# 课次

每课一个目录 `LessonNN/`，内含：

- `mms1-teacher.tex`、`mms1-student.tex`（MMS2 同）：入口，格式见 `../../STYLE-GUIDE.md` 第二节；
- `mms1-content.tex`：正文，以 `\maketitle` 开始；
- `mms1-figures.tex`（可选）：本课的图．

入口示例：

```tex
% !TeX program = xelatex
\documentclass[11pt,fontset=none]{ctexart}
\usepackage[teacher]{mms}
\input{book/lesson}
\MMSSetup{palette=@PALETTE@-1, class=MMS1, number=第一课, title=标题, short title=短标题}
\input{Lessons/Lesson01/mms1-figures.tex}
\begin{document}
\input{Lessons/Lesson01/mms1-content.tex}
\end{document}
```
