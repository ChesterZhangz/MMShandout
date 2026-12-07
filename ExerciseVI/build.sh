#!/usr/bin/env bash
# Builds ExerciseVI in both editions: student and teacher.
# The style is ../styles/mms.sty (STYLE-GUIDE.md); the output names are unchanged.
set -euo pipefail
cd "$(dirname "$0")"
export TEXINPUTS=".:$(cd .. && pwd)/styles:${TEXINPUTS:-}"
# write_labels <aux> <out>: the \newlabel lines of a whole book, for a unit
# compiled by itself (its teacher.tex or student.tex, \booklabels in mms-book.sty).
write_labels() {
  { printf '%s\n' '% The labels of the whole book, written by build.sh after each build: a unit' \
      '% compiled by itself takes from here the numbers of the labels outside it.'
    grep '^\\newlabel' "$1" || true; } >"$2"
}
mkdir -p output/pdf
for edition in Student Teacher; do
  mkdir -p "build/$edition"
  latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error -outdir="build/$edition" "$edition.tex"
  if [[ "$edition" == Student ]]; then name=学生版; else name=教师版; fi
  cp "build/$edition/$edition.pdf" "output/pdf/ExerciseVI-秋季专题训练-$name.pdf"
  write_labels "build/$edition/$edition.aux" "book/labels-$(printf '%s' "$edition" | tr 'A-Z' 'a-z').tex"
done
