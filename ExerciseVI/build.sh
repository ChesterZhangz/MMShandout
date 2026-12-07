#!/usr/bin/env bash
# Builds ExerciseVI in both editions: student and teacher.
# The style is ../styles/mms.sty (STYLE-GUIDE.md); the output names are unchanged.
set -euo pipefail
cd "$(dirname "$0")"
export TEXINPUTS=".:$(cd .. && pwd)/styles:${TEXINPUTS:-}"
mkdir -p output/pdf
for edition in Student Teacher; do
  mkdir -p "build/$edition"
  latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error -outdir="build/$edition" "$edition.tex"
  if [[ "$edition" == Student ]]; then name=学生版; else name=教师版; fi
  cp "build/$edition/$edition.pdf" "output/pdf/ExerciseVI-秋季专题训练-$name.pdf"
done
