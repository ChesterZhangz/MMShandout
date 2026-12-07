% mmsunit.cls -- one unit of an exercise book compiled by itself. A unit file
% (content.tex in the folder of the unit) begins
%   \documentclass[teacher,MMS1]{mmsunit}
%   \begin{document}
% and ends with \end{document}: on Overleaf, Recompile in that file shows the
% unit alone, with the preamble of its book and its chapter; in the book,
% \includeunit and \inputunit pass over those lines (mms-book.sty).
%
% Options: teacher or student (the edition); in a book of two classes, the
% class (MMS1 or MMS2). The numbers of the labels outside the unit come from
% book/labels-[CLASS-]EDITION.tex, which build.sh writes after each build.
% Template/tools/unit_entries.py writes the lines into every unit file.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{mmsunit}[2026/12/06 MMS one unit of a workbook by itself]
\newcommand{\mmsunit@edition}{teacher}
\newcommand{\mmsunit@class}{}
\DeclareOption{teacher}{\renewcommand{\mmsunit@edition}{teacher}}
\DeclareOption{student}{\renewcommand{\mmsunit@edition}{student}}
\DeclareOption*{\edef\mmsunit@class{\CurrentOption}}
\ProcessOptions\relax
% The options are this class's alone: ctexbook and the packages see none.
\let\@classoptionslist\@empty
\LoadClass[11pt,oneside,fontset=none]{ctexbook}
\edef\mmsunit@next{\noexpand\RequirePackage[\mmsunit@edition]{mms}}
\mmsunit@next
\ifx\mmsunit@class\@empty\else
  \edef\mmsunit@next{\noexpand\MMSSetup{class=\mmsunit@class}}\mmsunit@next
\fi
\edef\mmsunit@next{\noexpand\booklabels{book/labels-%
  \ifx\mmsunit@class\@empty\else\mmsunit@class-\fi\mmsunit@edition}}
\mmsunit@next
\mms@unitalonetrue
% The book of the unit: found in the folder of its project, which latexmkrc
% (Overleaf) or build.sh puts on TEXINPUTS.
\input{book/config}
