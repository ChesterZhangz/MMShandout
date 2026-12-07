% mmslesson.cls -- a lesson's content file compiled by itself. The content of
% a lesson (Lessons/LessonNN/mms1-content.tex) begins, after its comments,
%   \documentclass[mms1-teacher]{mmslesson}
%   \begin{document}
% and ends with \end{document}: on Overleaf, Recompile in that file shows the
% lesson as its entry mms1-teacher.tex does (mms1-student for the student
% edition). The class reads the preamble of that entry, in the folder of the
% content file, up to its \begin{document}; the entries read the content with
% \inputcontent (mms.sty), which passes over these lines.
% Template/tools/standalone.py writes the lines into every content file.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{mmslesson}[2026/12/07 MMS a lesson's content by itself]
\newcommand{\mmslesson@entry}{}
\DeclareOption*{\edef\mmslesson@entry{\CurrentOption}}
\ProcessOptions\relax
% The option names the entry: the class and the packages see none.
\let\@classoptionslist\@empty
\ifx\mmslesson@entry\@empty
  \ClassError{mmslesson}{No entry named}%
    {Write \string\documentclass[mms1-teacher]{mmslesson}.}%
\fi
% In the entry, \documentclass loads its class here, and \begin{document} ends
% the reading of the entry, before it inputs this content file.
\let\documentclass\LoadClass
\let\mmslesson@begin\begin
\def\mmslesson@document{document}
\protected\def\begin#1{%
  \def\mmslesson@env{#1}%
  \ifx\mmslesson@env\mmslesson@document
    \expandafter\@firstoftwo
  \else
    \expandafter\@secondoftwo
  \fi
  {\let\begin\mmslesson@begin\endinput}%
  {\mmslesson@begin{#1}}}
\InputIfFileExists{\mmslesson@entry.tex}{}{%
  \let\begin\mmslesson@begin
  \ClassError{mmslesson}{No entry \mmslesson@entry.tex beside this file}%
    {The option names an entry in the folder of the content file.}}
