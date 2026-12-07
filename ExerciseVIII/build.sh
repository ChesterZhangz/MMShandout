#!/usr/bin/env bash
# Builds the ExerciseVIII homework book (both classes): the student and the
# teacher edition, each in its own build/<edition> folder, and single sets.
#   bash build.sh [all|student|teacher|unit <NN> [student|teacher]]
# The style is ../styles/mms.sty (STYLE-GUIDE.md).
set -euo pipefail
project_root="$(cd "$(dirname "$0")" && pwd)"
styles_dir="$(cd "$project_root/../styles" && pwd)"
cd "$project_root"
export TEXINPUTS=".:$project_root:$styles_dir:${TEXINPUTS:-}"

# build_one <work dir> <entry .tex> <job name> <copy to output: yes|no>
build_one() {
  local work_dir="$project_root/build/$1" source_doc="$2" output_name="$3" publish="$4"
  mkdir -p "$work_dir" "$project_root/output/pdf"
  TEXMFOUTPUT="$work_dir" \
    latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error \
      -file-line-error -outdir="$work_dir" -jobname="$output_name" \
      "$source_doc" >"$work_dir/build.txt" 2>&1 || {
        tail -n 60 "$work_dir/build.txt"
        return 1
      }
  if [[ "$publish" == yes ]]; then
    cp "$work_dir/$output_name.pdf" "$project_root/output/pdf/$output_name.pdf"
  fi
  printf '%s\n' "$work_dir/$output_name.pdf"
}

book() { # book <student|teacher>
  if [[ "$1" == teacher ]]; then
    build_one teacher Teacher.tex "ExerciseVIII-课后作业-教师版" yes
  else
    build_one student Student.tex "ExerciseVIII-课后作业-学生版" yes
  fi
}

# unit <NN> <student|teacher>: one set, in an entry file of build/unit-NN-<edition>.
unit() {
  local dir="$project_root/build/unit-$1-$2"
  mkdir -p "$dir"
  printf '%s\n' '\documentclass[11pt,oneside,fontset=none]{ctexbook}' \
    "\\usepackage[$2]{mms}" '\input{book/config}' '\begin{document}' \
    "\\includeunit{$1}{Exercises/Set$1/content}" '\end{document}' >"$dir/entry.tex"
  build_one "unit-$1-$2" "$dir/entry.tex" "Set$1-$2" no
}

case "${1:-all}" in
  all) book student; book teacher ;;
  student|teacher) book "$1" ;;
  unit) unit "${2:?set number NN required}" "${3:-teacher}" ;;
  *) printf '%s\n' 'Usage: bash build.sh [all|student|teacher|unit <NN> [student|teacher]]' >&2; exit 2 ;;
esac
